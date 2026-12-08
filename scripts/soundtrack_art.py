#!/usr/bin/env python3
"""Compose original MIDI scores via OpenAI, render privately with FluidSynth."""
import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]
PLAN = json.loads((ROOT / "docs/soundtrack-v4.0.1.json").read_text())
WORK = ROOT / ".art_production" / "soundtrack-v4.0.1"
DEST = ROOT / "private_assets" / "music" / "generated"
SCHEMA = {
    "type": "object", "additionalProperties": False, "required": ["parts"],
    "properties": {"parts": {"type": "array", "items": {
        "type": "object", "additionalProperties": False,
        "required": ["program", "notes"], "properties": {
            "program": {"type": "integer"},
            "notes": {"type": "array", "items": {"type": "object",
                "additionalProperties": False, "required": ["start", "length", "pitch", "velocity"],
                "properties": {k: {"type": "integer"} for k in ("start", "length", "pitch", "velocity")}}}
        }
    }}}
}

def validate(score, spec):
    parts = score["parts"]
    if not 1 <= len(parts) <= 8:
        raise ValueError("Expected 1–8 instrumental parts")
    end = spec["bars"] * 16
    count = 0
    for part in parts:
        program = part["program"]
        if type(program) is not int or not 0 <= program <= 127:
            raise ValueError("Invalid General MIDI program")
        used = {}
        for n in sorted(part["notes"], key=lambda n: n["start"]):
            a, d, p, v = (n[k] for k in ("start", "length", "pitch", "velocity"))
            if not all(type(x) is int for x in (a, d, p, v)) or not (0 <= a < end and 1 <= d <= end-a and 24 <= p <= 96 and 1 <= v <= 110):
                raise ValueError(f"Note outside musical bounds: {n}")
            if used.get(p, -1) > a:
                raise ValueError("Overlapping identical pitch in one part")
            used[p] = a + d
            count += 1
    if not 8 <= count <= 1500:
        raise ValueError("Invalid note count")
    return score

def atomic_write(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as f:
        f.write(data)
        tmp = Path(f.name)
    try:
        os.replace(tmp, path)
    finally:
        tmp.unlink(missing_ok=True)

def compose(key, model, retry):
    spec = PLAN[key]
    score = WORK / "scores" / f"{key}.json"
    uncertain = WORK / "attempts" / f"{key}.pending"
    if score.exists():
        validate(json.loads(score.read_text()), spec)
        print(f"{key}: score already available")
        return
    if uncertain.exists() and not retry:
        raise ValueError("Previous request uncertain; check API usage before --retry-uncertain")
    from dotenv import load_dotenv
    from openai import OpenAI
    load_dotenv(ROOT / ".env")
    client = OpenAI(max_retries=0, timeout=300)
    # Mark before the paid call; never silently repeat a failed or interrupted request.
    uncertain.parent.mkdir(parents=True, exist_ok=True)
    if retry:
        uncertain.unlink(missing_ok=True)
    with uncertain.open("x") as f:
        f.write(model)
    prompt = f"""Compose an original instrumental soundtrack cue for a fantasy adventure game.
Title: {spec['title']}. Mood and instruments: {spec['brief']}.
Exactly {spec['bars']} bars, 4/4 at {spec['bpm']} BPM. Return a complete note-level General MIDI score.
Time units are sixteenth notes: start 0 through {spec['bars']*16-1}; lengths positive, no notes beyond the loop.
Use 0-based GM program numbers, pitches 24–96, velocities 25–100; 1–6 parts.
Do not duplicate overlapping pitches within a part. Use space, dynamics, melodic development,
a memorable original motif and complementary bass/harmony. Aim for 100–280 total notes.
For long cues, harmonically return naturally to the opening, without a final ending gesture.
For victory use a short celebratory phrase. Do not copy or imitate any existing composition or composer.
No text, lyrics, samples or executable code."""
    response = client.responses.create(
        model=model, input=prompt, max_output_tokens=14000,
        text={"format": {"type": "json_schema", "name": "original_score", "strict": True, "schema": SCHEMA}}
    )
    raw = response.output_text
    # Keep returned text even if validation fails; do not pay for another call merely to inspect it.
    atomic_write(WORK / "raw" / f"{key}.json", raw.encode("utf-8"))
    data = validate(json.loads(raw), spec)
    atomic_write(score, json.dumps(data, indent=2).encode())
    uncertain.unlink(missing_ok=True)
    print(f"{key}: score saved")

def make_midi(score, spec, path):
    import mido
    midi = mido.MidiFile(type=1, ticks_per_beat=480)
    length = spec["bars"] * 4 * 480
    conductor = midi.add_track("Tempo")
    conductor.append(mido.MetaMessage("set_tempo", tempo=mido.bpm2tempo(spec["bpm"])))
    conductor.append(mido.MetaMessage("end_of_track", time=length))
    for channel, part in enumerate(score["parts"]):
        track = midi.add_track(f"Instrument {channel+1}")
        track.append(mido.Message("program_change", channel=channel, program=part["program"]))
        events = []
        for n in part["notes"]:
            events.extend([(n["start"]*120, 1, n), ((n["start"]+n["length"])*120, 0, n)])
        prev = 0
        for tick, on, n in sorted(events, key=lambda x:(x[0],x[1])):
            track.append(mido.Message("note_on" if on else "note_off", channel=channel,
                         note=n["pitch"], velocity=n["velocity"] if on else 0, time=tick-prev))
            prev = tick
        track.append(mido.MetaMessage("end_of_track", time=length-prev))
    midi.save(path)

def render(key, soundfont):
    spec = PLAN[key]
    score = validate(json.loads((WORK/"scores"/f"{key}.json").read_text()), spec)
    if not soundfont.is_file():
        raise FileNotFoundError(f"SoundFont not found: {soundfont}")
    for tool in ("fluidsynth", "ffmpeg"):
        if not shutil.which(tool):
            raise FileNotFoundError(f"Install {tool} first")
    candidate = WORK/"candidates"/f"{key}.mp3"
    if candidate.is_file():
        print(f"{key}: candidate already available")
        return
    candidate.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as d:
        midi, wav, mp3 = (Path(d)/n for n in ("score.mid","render.wav","loop.mp3"))
        make_midi(score, spec, midi)
        atomic_write(WORK/"midi"/f"{key}.mid", midi.read_bytes())
        subprocess.run(["fluidsynth","-ni","-R","0","-C","0","-F",str(wav),"-r","44100",str(soundfont),str(midi)],check=True)
        seconds = spec["bars"]*4*60/spec["bpm"]
        # Exact musical duration with short anti-click fades, not a guarantee of
        # perceptually gapless browser MP3 playback.
        filt = f"apad,atrim=duration={seconds:.6f},afade=t=in:d=0.025,afade=t=out:st={seconds-.045:.6f}:d=0.045"
        subprocess.run(["ffmpeg","-v","error","-y","-i",str(wav),"-af",filt,"-codec:a","libmp3lame","-b:a","160k",str(mp3)],check=True)
        atomic_write(candidate, mp3.read_bytes())
    print(f"{key}: candidate ready")

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command",choices=["plan","generate","render","status","import"])
    parser.add_argument("--keys",nargs="+",choices=list(PLAN))
    parser.add_argument("--limit",type=int,default=3)
    parser.add_argument("--execute",action="store_true",help="Authorize paid composition requests")
    parser.add_argument("--retry-uncertain",action="store_true")
    parser.add_argument("--model",default="gpt-6.2-astra")
    parser.add_argument("--soundfont",type=Path,default=Path("/usr/share/sounds/sf2/FluidR3_GM.sf2"))
    parser.add_argument("--all-approved",action="store_true",help="Explicit approval of all existing candidates")
    args=parser.parse_args()
    if args.limit < 1:
        parser.error("--limit must be positive")
    keys=args.keys or list(PLAN)
    if args.command=="generate":
        keys=[k for k in keys if not (WORK/"scores"/f"{k}.json").exists()][:args.limit]
    if args.command in ("plan","status","generate"):
        for k in keys:
            spec=PLAN[k]
            print(f"{k:20} {spec['bpm']:3} BPM | {spec['bars']*240/spec['bpm']:5.1f}s | "
                  f"score={'yes' if (WORK/'scores'/f'{k}.json').exists() else 'no'} "
                  f"candidate={'yes' if (WORK/'candidates'/f'{k}.mp3').exists() else 'no'} "
                  f"installed={'yes' if (DEST/f'{k}.mp3').exists() else 'no'} | {spec['title']}")
        if args.command!="generate" or not args.execute:
            if args.command=="generate":print("DRY RUN — no API calls. Add --execute.")
            return
    if args.command=="import" and not args.keys and not args.all_approved:
        parser.error("Use --keys after listening, or --all-approved")
    failures=[]
    for k in keys:
        try:
            if args.command=="generate":
                compose(k,args.model,args.retry_uncertain)
            elif args.command=="render":
                if not (WORK/"scores"/f"{k}.json").is_file():
                    print(f"{k}: no score; skipped")
                    continue
                render(k,args.soundfont)
            elif args.command=="import":
                candidate=WORK/"candidates"/f"{k}.mp3"
                if not candidate.is_file():
                    print(f"{k}: no candidate; skipped")
                    continue
                dest=DEST/f"{k}.mp3"
                if dest.exists():
                    print(f"{k}: already installed; not overwritten")
                    continue
                atomic_write(dest,candidate.read_bytes())
                print(f"{k}: imported")
        except Exception as e:
            # Do not expose request headers or credentials in logs.
            print(f"{k}: {type(e).__name__} (status={getattr(e,'status_code',None)})"
                  + (f": {e}" if isinstance(e,(ValueError,FileNotFoundError)) else ""))
            failures.append(k)
    if failures:
        print("Incomplete:",", ".join(failures))
        raise SystemExit(1)

if __name__=="__main__":
    main()
