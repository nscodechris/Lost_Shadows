# Lost Shadows v4.2.0 — Chapter I Director's Cut
Source upgrade for v4.1.3. No database schema change. All current progress, artwork,
music, account data, runtime configuration and deployment scripts are preserved.

## Findings and changes
- Library visitor now reliably available after rest. Progress-sensitive objectives.
- Round Room has registered 55 encounter paintings; optional repeatable shadows
  restore an encounter choice without forcing combat on puzzle actions. Revisit
  after earning gloves. Dark alley has an optional historical inscription.
- Cliff and ledge previously reused the mountain panorama; cave entrance reused
  chamber. Corrected battle resume at cave entrance. Optional new art has distinct
  coordinates; before import, text choices remain reachable.
- Independent rune controls and current status; no stale success message at zero.
- Optional snow satchel and moonwell pendant link, one-time 150 gil reward.
- Restocked supplies at inn rest; lower prices for expensive recovery and gear.
  Overrides match only legacy values, not other customized prices. Existing
  inventory and gil preserved. No new spell ranks or combat maths in this release.
- Party conversations, visible mobile wallet, illustrated opening and three-shot
  chapter ending with explicit acknowledgement. Continue training afterward.
- Independent music, ambience, FX volumes; Web Audio music gain for mobile
  browser compatibility; no independent duplicate music player. Safari test needed.
- Touch-first tic-tac-toe layout, winning cells, reachable next and leave controls.
- No required new assets: optional art checked before display; fallback scene and
  text controls keep the adventure playable.

## Asset production
Use your existing WSL environment and local `.env`, never copy provider keys to
the server. All generators default to dry-run. No external API requests made
as part of this package. Review all candidates before importing.
```
python scripts/chapter_one_art420.py generate --limit 20
python scripts/chapter_one_art420.py generate --limit 20 --workers 2 --image-rpm 12 --model gpt-image-2.5-sunburst --execute
python scripts/chapter_one_art420.py review
python scripts/chapter_one_art420.py import --all-approved

python scripts/chapter_sfx420.py generate --limit 15
python scripts/chapter_sfx420.py generate --limit 15 --execute
python scripts/chapter_sfx420.py status
python scripts/chapter_sfx420.py import --all-approved

python scripts/build_chapter_movies420.py
python scripts/build_chapter_movies420.py --execute
```
20 image jobs, 15 sound jobs (104 seconds requested); generation charges depend
on your providers/plans. Do not retry uncertain calls without reconciling usage.
Artwork candidates are in `.art_production/chapter-one-v4.2.0/candidates`;
sound WAV candidates in `.art_production/chapter-sfx-v4.2.0/`.
Use --keys to import selected reviewed assets; --all-approved asserts that you
have personally reviewed every valid candidate. Movies use FFmpeg on approved
stills (pan, zoom, fade), not generated motion video, silent to leave music
independent. They are optional and have existing-art fallback inputs; build
after the new art is approved for best quality. Check all scene object placement
against generated paintings on mobile before committing.
Existing procedural WAVs remain functional until approved replacements imported.
Retain existing soundtrack; no need to regenerate its 31 tracks.
Movie files are optional public assets, and no new private music should enter Git.

## Verification
137 engine tests passed (including 3 new). End-to-end quest test uses legitimate
actions from a new prologue but level-6 hero combat fixtures, not a balance
simulation. 9 new Chromium chapter fixtures passed; 15 experience and 18 touch
fixtures passed during development. Existing presentation and soundtrack JS tests
passed. New Django tests not run here. Verify on local and Azure before deploying.
Physical iPhone Safari listening, controls, timing and full progression need
manual playtesting. New asset jobs have not been generated. No native video
generation included.
