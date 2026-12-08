#!/usr/bin/env python3
"""Lost Shadows direct audio generation via Eleven Music. No MIDI or synthesis."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
from urllib.request import Request, urlopen
from urllib.error import HTTPError

ROOT = Path(__file__).resolve().parents[1]
PLAN = json.loads((ROOT / "docs/soundtrack-v4.0.1.json").read_text())
WORK = ROOT / ".art_production" / "soundtrack-cinematic"
DEST = ROOT / "private_assets" / "music" / "generated"
MODEL = "music_v2_5"
API = "https://api.elevenlabs.io/v1/music?output_format=mp3_48000_192"

def path(kind, key, suffix=".mp3"):
    return WORK / kind / (key + suffix)

def atomic_write(target, data):
    target.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=target.parent, delete=False) as f:
        tmp=Path(f.name)
        try:
            f.write(data)
            f.flush()
            os.fsync(f.fileno())
        except BaseException:
            tmp.unlink(missing_ok=True)
            raise
    try:
        os.replace(tmp, target)
    finally:
        tmp.unlink(missing_ok=True)

def duration_ms(key):
    s=PLAN[key]
    return round(s["bars"] * 240000 / s["bpm"])

def prompt(key):
    s=PLAN[key]
    specific = {
        "crossing": "Moonlit crossroads, mountain silhouettes, distant castle, gentle wonder and the promise of an adventure. Spacious, memorable, understated.",
        "town": "A welcoming medieval mountain village, flowers, bustling market and warm sunlight. Lyrical wooden flute and acoustic lute; joyful but not comic.",
        "battle": "Urgent heroic fantasy combat, agile string ostinatos, powerful orchestral brass and deep acoustic drums. Strong rhythmic drive without a long introduction.",
        "boss-heartwood": "Ancient living forest guardian, dramatic and majestic but bittersweet, weighty strings and brass, organic percussion.",
    }.get(key, "")
    ending = ("Short triumphant one-shot fanfare with a natural ending and ringing orchestral release."
              if key=="victory" else
              "Continuous background cue, no intro build or final cadence, recurring musical phrases and stable ambience. Make opening and closing harmonies, tempo and texture compatible for looping.")
    return (f"Original cinematic fantasy adventure game score: {s['title']}. "
            f"{s['brief']}. {specific} Approximate tempo {s['bpm']} BPM. "
            "Modern high-fidelity orchestral recording aesthetic, realistic acoustic instrument timbres, "
            "expressive human-like timing, natural bowing and breathing, concert-hall depth, balanced stereo mix. "
            "No vocals, spoken words, chiptune, retro console sounds, General MIDI, electronic bleeps, "
            "trailer risers or excessive percussion. Original melody, no imitation of existing works or artists. "
            + ending)

def audio_duration(file):
    result=subprocess.run(["ffprobe","-v","error","-select_streams","a:0",
        "-show_entries","stream=codec_type:format=duration","-of","json",str(file)],
        check=True,capture_output=True,text=True)
    data=json.loads(result.stdout)
    if not any(s.get("codec_type")=="audio" for s in data.get("streams",[])):
        raise ValueError("No audio stream")
    d=float(data["format"]["duration"])
    if not 2.5 <= d <= 650:
        raise ValueError("Unexpected duration")
    subprocess.run(["ffmpeg","-v","error","-xerror","-i",str(file),
                    "-map","0:a:0","-f","null","-"],check=True,capture_output=True)
    return d

def ready(file):
    if not file.is_file():
        return False
    try:
        audio_duration(file)
        return True
    except (ValueError, KeyError, OSError, subprocess.SubprocessError):
        return False

def generate(key, api_key, model, retry):
    raw=path("raw",key)
    if raw.exists():
        if ready(raw):
            print(f"{key}: original audio already saved")
            return
        raise ValueError("Existing raw audio is invalid; inspect and move it before retry")
    pending=path("attempts",key,".pending")
    pending.parent.mkdir(parents=True,exist_ok=True)
    if pending.exists() and not retry:
        raise ValueError("Previous request uncertain; check billing before --retry-uncertain")
    try:
        pending.touch(exist_ok=retry)
    except FileExistsError:
        raise ValueError("Another process has reserved this request")
    body={"prompt":prompt(key),"music_length_ms":duration_ms(key),
          "model_id":model,"force_instrumental":True}
    stamp=datetime.now(timezone.utc).isoformat()
    record={"key":key,"time":stamp,"model":model,"request":body}
    log=path("attempts",key+"-"+datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%f"),".json")
    atomic_write(log,json.dumps({**record,"status":"started"},indent=2).encode())
    req=Request(API,data=json.dumps(body).encode(),headers={"xi-api-key":api_key,
                "Content-Type":"application/json","Accept":"audio/mpeg"},method="POST")
    try:
        print(f"{key}: requesting {duration_ms(key)/1000:.1f}s of direct audio",flush=True)
        with urlopen(req,timeout=600) as response:
            data=response.read(40_000_001)
            song=response.headers.get("song-id")
        if not data or len(data)>40_000_000:
            raise ValueError("Unexpected audio response size")
        atomic_write(raw,data)
        actual=audio_duration(raw)
        atomic_write(log,json.dumps({**record,"status":"saved","song_id":song,
                                    "duration_seconds":actual},indent=2).encode())
        pending.unlink(missing_ok=True)
        print(f"{key}: audio saved ({actual:.1f}s)",flush=True)
    except Exception as e:
        atomic_write(log,json.dumps({**record,"status":"uncertain","error":type(e).__name__,
                         "http_status":getattr(e,"code",None)},indent=2).encode())
        raise

def prepare(key):
    raw=path("raw",key)
    out=path("candidates",key)
    if out.exists():
        if ready(out):
            print(f"{key}: candidate already prepared")
            return
        raise ValueError("Existing candidate is invalid; inspect and move it")
    d=audio_duration(raw)
    with tempfile.TemporaryDirectory() as td:
        tmp=Path(td)/"candidate.mp3"
        cmd=["ffmpeg","-v","error","-y","-i",str(raw)]
        # Reorder the middle and a short tail/head crossfade so the loop seam
        # is at adjacent samples from the original recording.
        if key!="victory" and d>6:
            x=min(0.7,d/10)
            filt=(f"[0:a]asplit=3[mid][tail][head];"
                  f"[mid]atrim=start={x}:end={d-x},asetpts=PTS-STARTPTS[m];"
                  f"[tail]atrim=start={d-x},asetpts=PTS-STARTPTS[t];"
                  f"[head]atrim=end={x},asetpts=PTS-STARTPTS[h];"
                  f"[t][h]acrossfade=d={x}:c1=tri:c2=tri[j];"
                  "[m][j]concat=n=2:v=0:a=1[a]")
            cmd+=["-filter_complex",filt,"-map","[a]"]
        else:
            cmd+=["-map","0:a:0"]
        cmd+=["-c:a","libmp3lame","-b:a","192k","-ar","48000","-ac","2",str(tmp)]
        subprocess.run(cmd,check=True)
        audio_duration(tmp)
        atomic_write(out,tmp.read_bytes())
    print(f"{key}: candidate prepared")

def import_track(key,replace):
    src=path("candidates",key)
    if not ready(src):
        raise ValueError("No valid candidate; generate and prepare first")
    dest=DEST/(key+".mp3")
    data=src.read_bytes()
    if dest.exists():
        old=dest.read_bytes()
        if old==data:
            print(f"{key}: already installed")
            return
        if not replace:
            raise ValueError("Existing installed audio; use --replace-generated after listening")
        stamp=datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%f")
        backup=WORK/"backups"/stamp/dest.name
        atomic_write(backup,old)
        print(f"{key}: previous generated audio backed up to {backup}")
    atomic_write(dest,data)
    print(f"{key}: installed")

def show(keys):
    for k in keys:
        installed=DEST/(k+".mp3")
        candidate=path("candidates",k)
        match=installed.is_file() and candidate.is_file() and installed.read_bytes()==candidate.read_bytes()
        print(f"{k:20} {duration_ms(k)/1000:5.1f}s | "
              f"raw={'yes' if path('raw',k).is_file() else 'no'} "
              f"candidate={'yes' if candidate.is_file() else 'no'} "
              f"installed={'cinematic' if match else 'other' if installed.is_file() else 'no'} | {PLAN[k]['title']}")

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("command",choices=["plan","generate","prepare","status","import"])
    p.add_argument("--keys",nargs="+",choices=list(PLAN))
    p.add_argument("--limit",type=int,default=3)
    p.add_argument("--workers",type=int,default=1,choices=range(1,5))
    p.add_argument("--model",default=MODEL,choices=["music_v1","music_v2","music_v2_5"])
    p.add_argument("--execute",action="store_true")
    p.add_argument("--retry-uncertain",action="store_true")
    p.add_argument("--replace-generated",action="store_true")
    p.add_argument("--all-approved",action="store_true")
    args=p.parse_args()
    if args.limit<1: p.error("--limit must be positive")
    keys=list(dict.fromkeys(args.keys or PLAN))
    if args.command in ("plan","status"):
        show(keys)
        return
    if args.command=="generate":
        keys=[k for k in keys if not path("raw",k).exists()][:args.limit]
        show(keys)
        print(f"{len(keys)} planned request(s); {sum(duration_ms(k) for k in keys)/60000:.2f} requested minutes")
        if not args.execute:
            print("DRY RUN — no API calls. Add --execute.")
            return
    if args.command=="import" and not args.keys and not args.all_approved:
        p.error("Approve with --keys or --all-approved after listening")
    if not all(shutil.which(x) for x in ("ffmpeg","ffprobe")):
        p.error("ffmpeg and ffprobe are required")
    api_key=None
    if args.command=="generate" and keys:
        from dotenv import load_dotenv
        load_dotenv(ROOT/".env")
        api_key=os.environ.get("ELEVENLABS_API_KEY")
        if not api_key: p.error("Set ELEVENLABS_API_KEY in .env")
    failures=[]
    def run(k):
        try:
            if args.command=="generate": generate(k,api_key,args.model,args.retry_uncertain)
            elif args.command=="prepare":
                if not path("raw",k).exists():
                    print(f"{k}: no raw audio; skipped")
                    return True
                prepare(k)
            else: import_track(k,args.replace_generated)
            return True
        except Exception as e:
            # Never log headers, keys or provider response bodies.
            detail=f": {e}" if isinstance(e,ValueError) else ""
            print(f"{k}: {type(e).__name__} (HTTP {getattr(e,'code','n/a')}){detail}",flush=True)
            return False
    if args.command=="generate":
        # Prevent overlapping CLI batches, including explicit uncertain retries.
        WORK.mkdir(parents=True,exist_ok=True)
        import fcntl
        with (WORK/"generation.lock").open("a") as lock:
            try: fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
            except BlockingIOError: p.error("Another generation batch is running")
            with ThreadPoolExecutor(max_workers=args.workers) as pool:
                failures=[k for k,ok in zip(keys,pool.map(run,keys)) if not ok]
    else:
        failures=[k for k in keys if not run(k)]
    if failures:
        print("Incomplete:",", ".join(failures))
        raise SystemExit(1)

if __name__=="__main__":
    main()
