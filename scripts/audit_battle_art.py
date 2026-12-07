#!/usr/bin/env python3
"""Check production coverage. Human review of species, composition and style is still required."""
import argparse
import csv
import itertools
import hashlib
import json
from pathlib import Path
from collections import Counter

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / 'game/static/game'
ENVIRONMENTS = ('crossing-bridge','crossing-waterfall','crossing-ruins','crossing-woodland','snow','round-room','basement','cave','forest','mountains')
SPECIES = ('dragon','giant','lizard','snake','spider')

def audit(require_complete=False, active_only=False, show_missing=False):
    with (ROOT/'docs/battle-art-coverage.csv').open(encoding='utf-8',newline='') as f:
        rows = list(csv.DictReader(f))
    registry = json.loads((ASSETS/'battle-art-registry.json').read_text(encoding='utf-8'))
    expected = {env+'/'+ '-'.join(group) for env in ENVIRONMENTS for n in (1,2,3) for group in itertools.combinations_with_replacement(SPECIES,n)}
    observed = {}
    for row in rows:
        key = row['environment']+'/'+row['monster_group'].replace(' + ','-')
        if key in observed: raise ValueError(f'Duplicate coverage key: {key}')
        observed[key] = row
        if row['status'] not in ('READY','MISSING'): raise ValueError(f'Invalid coverage status: {key}')
        if (row['existing_battle_trigger']=='True') != (row['environment'] not in ('forest','mountains')): raise ValueError(f'Incorrect trigger classification: {key}')
    if set(observed)!=expected: raise ValueError('Coverage does not enumerate every required environment and monster group.')
    ready = {k:r for k,r in observed.items() if r['status']=='READY'}
    if set(ready)!=set(registry): raise ValueError('Registry and approved coverage rows differ.')
    files = set(); digests = set()
    for key, entry in registry.items():
        if key.split('/')[1] != '-'.join(sorted(entry['slots'])): raise ValueError(f'Wrong species slots: {key}')
        filename = entry['file']
        if Path(filename).name != filename or filename != ready[key]['asset'] or filename in files: raise ValueError(f'Wrong or repeated file: {key}')
        path = ASSETS/filename
        if not path.is_file(): raise ValueError(f'Missing file: {filename}')
        with path.open('rb') as f: header = f.read(12)
        if header[:4] != b'RIFF' or header[8:12] != b'WEBP': raise ValueError(f'Invalid WebP signature: {filename}')
        digest=hashlib.sha256(path.read_bytes()).hexdigest()
        if entry.get('sha256') and entry['sha256']!=digest: raise ValueError(f'Artwork differs from approved content: {filename}')
        if digest in digests: raise ValueError(f'Duplicate image content: {filename}')
        digests.add(digest);files.add(filename)
    selected = [r for r in rows if not active_only or r['existing_battle_trigger']=='True']
    missing = [r for r in selected if r['status']=='MISSING']
    counts = Counter(r['environment'] for r in selected if r['status']=='READY')
    for env in ENVIRONMENTS:
        if not active_only or env not in ('forest','mountains'): print(f'{env:22} {counts[env]:2}/55')
    print(f'{len(selected)-len(missing)}/{len(selected)} registered; {len(missing)} missing. Registry and file checks PASS.')
    if show_missing:
        for row in missing: print(f"{row['asset']} :: {row['art_direction']}")
    if require_complete and missing: return 1
    return 0

if __name__ == '__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--require-complete',action='store_true',help='Fail release gate if any selected artwork is missing')
    p.add_argument('--active-only',action='store_true',help='Check currently reachable encounter locations only')
    p.add_argument('--show-missing',action='store_true',help='Print exact asset filenames and art directions for production')
    args=p.parse_args()
    raise SystemExit(audit(args.require_complete,args.active_only,args.show_missing))
