# Lost Shadows Reborn v3.1.2 — Scene continuity & adventure art

Install over the v3.1.1 Scene Refinement checkout. Stop Django before upgrading.
No database migration or combat math changes. Existing source and SQLite are backed up.
All original artwork files remain untouched; new scene variants are optional.

## Changes
- All conversation answers including Back/Decline are rendered in a single scene overlay.
- Snow escape and wake up are visible hotspots. Other available actions without scene
  coordinates appear in an on-image action panel. The collapsed fallback stays for accessibility.
- Green-hat woman's completed rumour prevents re-entry into her dialogue, including old saves.
- Optional approved town and departed-alley paintings replace display variants, not original files.
- Battle mapping uses the original roster (including dead monsters) to choose one environment
  and only resolves living groups in that environment. If matching art is unavailable, the
  generic background and enemy controls are used rather than another encounter painting.
  Different painted compositions can still reposition monsters inside the same environment.
- Map uses the castle-inclusive art when imported; castle stays an uncharted landmark.
- Scene changes reset scroll; same-scene interactions preserve scroll. Duplicate encounter
  hero-turn announcements are filtered. Victory results remain unchanged.

## Local generation
The manifest contains the 11 actual clue items defined in v3.1.1 plus 3 scene/map variants.
It uses existing art as references. No new image is bundled or API request made at install.
In the repo root, with the existing virtualenv active:

    python -m pip install --upgrade openai python-dotenv Pillow
    python scripts/adventure_art.py generate --limit 14
    python scripts/adventure_art.py generate --limit 14 --execute --model gpt-image-2.5-sunburst

The first command is a dry run. The second may spend API credits; 14 is a request-count
limit, not a financial cap. The script loads .env without printing it. Existing valid
candidates are skipped. No automatic SDK retries; uncertain attempts require explicit
--retry-uncertain after inspecting the ledger. The model and quality are configurable.
It saves candidates and hashes to .art_production/adventure-v3.1.2, separate from the
existing 555-image workspace. Use --group clues or --group scenes to restrict generation.

Review `.art_production/adventure-v3.1.2/review.html` locally. Compare the paintings
with existing game images: map positions, Lisa's likeness, alley layout, matching serpent
halves. Select only approved candidates:
    python scripts/adventure_art.py import --keys cloth note brass_disc
or after reviewing all:
    python scripts/adventure_art.py import --all-approved

Restart Django after import and collectstatic. For a failed/incorrect candidate, move the
candidate and receipt to a backup directory before regeneration, preserving the ledger.
An interruption may require --retry-uncertain; never delete the ledger.

## Verification
95 non-full-art-dependent Python tests passed (including 5 new tests); six full-art checks
not rerun because the mounted baseline archive was truncated. JS presentation tests and
syntax checks passed. Dry-run generation tested without API. No Django installation or
live browser/API visual acceptance in build environment. Run full suite on your checkout.
