#!/usr/bin/env python3
"""Compare installed tracks and HTTP response bytes, without making paid calls."""
import argparse,hashlib
from pathlib import Path
from urllib.request import urlopen
from collections import defaultdict
ROOT=Path(__file__).resolve().parents[1]
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--url",help="Running local game base URL, e.g. http://127.0.0.1:8008")
    a=p.parse_args()
    folder=ROOT/"private_assets/music/generated"
    seen=defaultdict(list);bad=0
    import json
    ids=json.loads((ROOT/"docs/soundtrack-v4.0.2.json").read_text())
    for k in ids:
        f=folder/(k+".mp3")
        if not f.is_file(): print(k,"MISSING");bad+=1;continue
        digest=hashlib.sha256(f.read_bytes()).hexdigest();seen[digest].append(k)
        msg="local OK"
        if a.url:
            try:
                with urlopen(a.url.rstrip("/")+"/music/"+k+"/?audit="+digest[:16],timeout=20) as r:
                    served=hashlib.sha256(r.read()).hexdigest()
                    msg="HTTP MATCH" if served==digest else "HTTP MISMATCH"
                    bad+=served!=digest
            except Exception as e:
                msg="HTTP ERROR "+type(e).__name__;bad+=1
        print(f"{k:20} {digest[:12]} {msg}")
    for ks in seen.values():
        if len(ks)>1: print("DUPLICATE:",", ".join(ks));bad+=1
    print(f"{len(seen)} unique installed files; {bad} issue(s)")
    raise SystemExit(bool(bad))
if __name__=="__main__":main()
