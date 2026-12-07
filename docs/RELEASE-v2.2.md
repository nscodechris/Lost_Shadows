# Lost Shadows Reborn v2.2.0 — Chapter One exploration

Stop the local Django server, then install into the existing feature branch using
`bash <(unzip -p "$ZIP" scripts/run-v2.2.sh) "$ZIP"`. The cumulative ZIP includes
v2.0/v2.1 code, graphics and all 20 private MP3s. The installer accepts exact
v2.0/v2.1 file hashes, protects unexpected edits, and backs up the database and
replaced sources. No database schema change or reset. Existing JSON saves gain
scene/story flags only when making new actions. A legacy town save opens the town
square; a legacy battle can finish and then resume at the Crossing.

## Source fidelity
- Legacy `story1_first_crossing`: chest cycle (gil, battle, potion, battle,
  battle, empty). Counter now advances per exploration, not per terminal menu
  redraw. Shared gil/items receive the sum of both original heroes' rewards.
- `story1_abrehiem_town`, `story1_inn_at_abreheim_town`: separate item, weapon,
  materia shop, inn reception, library, sleeping and waking, room searches,
  umbrella girl and alley. Original 100/300 gil room and 20/40 gil meal prices.
  Lady in white is present on a 6/9 roll per library entry, and her dialogue
  changes after sleeping. Room loot is limited per adventure rather than per stay.
- `story1_ally_in_abreheim`, `story1_forest_in_east`: rumour, wall woman's
  challenge, and forest reward/loss. Rumour attempts persist and are capped at six.
- `story1_round_room`: initial paintings, four-digit boxes, key halves and statue
  hatch, with battles on wrong codes. Puzzles are persisted per save. Unlike the
  original, no 25-action deadline or recursive reset. Return links prevent trapping
  the player. The basement lady's tic-tac-toe challenge is not yet ported.
- `story1_snow_in_south`: escape roll and surprise battle. Northern climbing is
  not yet implemented; no Iron Gloves can be earned in this version.
- Enemy generator independently picks adjective and species from the five legacy
  catalogue rows; species supplies loot and poison/fire immunity metadata. Same
  level/HP and damage formulas as v2.1. One enemy per encounter remains. Dragon
  fire immunity is enabled from the catalogue; other unported status effects such
  as giant paralysis are not implemented. New generic landscape art for non-spider
  encounters until distinct monster illustrations are added.
- Character sheets allow using potion/ether/antidote outside battle. Shared party
  economy is retained. Inn restores both heroes and cures poison as in prior slice;
  emergency recovery is available only if both heroes are fallen. Item shop buy
  works; weapon/materia shops are browse-only until equipment mechanics are ported.
- Four new AI location images, and location-specific original soundtrack routes.
  Some locations reuse art (room/reception, weapon/materia/item shop, round room,
  basement and regions). Existing audio reload behaviour is unchanged.

## Verification
31 standalone unit tests run in build environment. 16 Django tests included
(total 47), pending execution on ASUS because Django is not available here.
Python and JavaScript syntax checked. Test actual browser interactions locally.
