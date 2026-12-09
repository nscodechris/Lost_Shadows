"""Fail closed on missing approved artwork, LFS pointers or coverage metadata."""
from pathlib import Path
import json
import sys
import csv

root = Path(__file__).resolve().parents[1]
assets = root / "game/static/game"
registry = json.loads((assets / "battle-art-registry.json").read_text())
required = {entry["file"] for entry in registry.values()}
for manifest in ("artwork-v3.1.2.json", "artwork-v4.0.0.json"):
    required.update(job["filename"] for job in json.loads((root / "docs" / manifest).read_text()).values())
required.update({"scene-crossing.webp", "scene-round-room.webp", "item-potion.webp"})
missing = []
for name in sorted(required):
    f = assets / name
    if not f.is_file():
        missing.append(name)
        continue
    with f.open("rb") as stream:
        header = stream.read(12)
    if len(header) != 12 or header[:4] != b"RIFF" or header[8:12] != b"WEBP":
        missing.append(name + " (invalid WebP / LFS pointer)")
coverage = root / "docs/battle-art-coverage.csv"
if not coverage.is_file():
    missing.append("docs/battle-art-coverage.csv")
# Only these deliberately bundled local effects are allowed in the image.
# Private music remains external; do not broaden the Docker exclusions.
sound_names = ("select", "wheel", "pickup", "mechanism", "no-change", "door",
               "footsteps", "attack", "magic", "chest", "ambient-wind",
               "ambient-forest", "ambient-room", "ambient-fire", "ambient-cave")
for name in sound_names:
    path = assets / "sfx" / (name + ".wav")
    if not path.is_file():
        missing.append(str(path.relative_to(assets)))
        continue
    with path.open("rb") as stream:
        header = stream.read(12)
    if len(header) != 12 or header[:4] != b"RIFF" or header[8:12] != b"WAVE":
        missing.append(str(path.relative_to(assets)) + " (invalid WAV / LFS pointer)")
for name in ("manifest.webmanifest", "app-icon-192.png", "app-icon-512.png"):
    if not (assets / name).is_file():
        missing.append(name)
if missing:
    print("Missing or invalid production assets:", *missing, sep="\n", file=sys.stderr)
    sys.exit(1)
print(f"PASS: {len(required)} required WebP assets, coverage CSV, {len(sound_names)} WAV effects and web-app assets present")
