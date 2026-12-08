#!/usr/bin/env python3
"""Distinct cinematic soundtrack edition; original candidates stay untouched."""
import json
import soundtrack_cinematic as base
base.PLAN=json.loads((base.ROOT/"docs/soundtrack-v4.0.2.json").read_text())
base.WORK=base.ROOT/".art_production"/"soundtrack-cinematic-v2"
def duration_ms(key):
    return int(base.PLAN[key]["seconds"]*1000)
def prompt(key):
    s=base.PLAN[key]
    ending=("One-shot cue with natural resolved ending." if key=="victory" else
            "Write a continuous game background cue: compatible opening and closing harmony and texture, no long intro or outro, no abrupt finale.")
    return (f"Original instrumental composition, {s['title']}. {s['brief']} "
            f"Target pulse {s['bpm']} BPM (where metrical). "
            "Realistic performed acoustic instrument timbres, clean high-fidelity stereo. "
            "Follow ONLY the specified ensemble and rhythm; do not add generic cinematic orchestra, pads or drums unless requested. "
            "No vocals, spoken words, MIDI rendering, retro console sounds or imitation of existing works. "+ending)
base.duration_ms=duration_ms
base.prompt=prompt
if __name__=="__main__":
    base.main()
