# Lost Shadows Reborn v4.0.0 — Chapter I Complete
## Install
Apply the ZIP to the existing v3.1.3 repository, not a new project.
Stop the server; extract install-v4.0.0.py and execute with the ZIP path. Run
`python manage.py check`, `python manage.py test game engine`,
`node scripts/test_presentation.js`, and `python manage.py collectstatic --noinput`.
The installer checks hashes, backs up source and SQLite, and never writes artwork,
.env, private music, or .art_production. No DB schema migration.

## Story (spoilers)
- Existing canon: the dying planet, Portal of Time, Abreheim, library/alley clues,
  the Round Room, its serpent key and hatch, and the mysterious woman's challenge.
- The Travellers' Seal still opens the optional 150 gil cache. Once used it becomes
  a valuable normal-inventory relic, worth 450 gil at Lisa's or Ophelia's catalogue.
  Existing saves that claimed the cache get the relic, not a duplicate cache reward.
- Win the existing first-to-three tic-tac-toe match to earn Iron Gloves.
  The board, score, outcome and round controls are on the scene; draws are not losses.
- Climb north, inspect the skeleton, open the Tree door with its key.
  The Root shrine has a three-symbol sequence: root, rain, leaf.
- Return to the chamber; obtain the utility knife at the weapon shop if necessary.
  Cut the rope and open the Lion door with the Iron Rod of Lions.
  Defeat the Lion Sentinel. Both trials give Snow Boots, automatically equipped for travel.
- Southern Snow: the boots open the frozen pass. Optional chest puzzle:
  lantern, bridge, chest. Gain two ethers once. Defeat the Frost Wyrm.
- Eastern Forest: the winter-tree rumour (umbrella girl → green-hat woman) and the
  Frost Wyrm victory unlock the winter gate. Read the stones and select snow, tree, star.
- Moonwell clearing: optional one-use healing ritual (moon, water, star).
  Defeat the Heartwood Guardian, then follow the road to the castle.
- Arriving at the castle marks Chapter I complete. Existing regions remain explorable.
  The save stays in Chapter I; Chapter II is deliberately not yet playable.
- Chapter II proposal: castle story, its inhabitants and a new mystery linked to
  the portal; after completion reveal a larger world map with additional towns,
  deserts and locked routes. This is future development, not implemented in v4.

## Artwork
`python scripts/chapter_one_art.py generate --limit 15 --workers 4 --image-rpm 20`
is a dry run. Add `--execute --quality high --model gpt-image-2.5-sunburst` to
authorize up to 15 paid requests. Same local .env, separate workspace
`.art_production/adventure-v4.0.0`. Review candidates using `review.html`.
`python scripts/chapter_one_art.py import --all-approved` imports only ready
reviewed candidates. Review hotspot positions before accepting. Existing art is
never replaced by this release. New art jobs depend on prior candidates for
open/closed box continuity and boss/environment continuity. The game has
functional text/old-art fallbacks before the new artwork is approved.

## Testing
Seven new engine tests cover real combat progression, locked routes, repeat
rewards, escape, sale, save JSON round-trips, and hotspot coverage. 109 of 115
engine tests pass in the recovered source environment; six existing tests
require artwork/coverage data not available from the truncated baseline.
JavaScript syntax and existing presentation tests pass. Django and real browser
acceptance, actual artwork generation/approval, and encounter difficulty tuning
are not verified in this environment.
