# Lost Shadows Reborn v2.8.0 — presentation and browser UX

Cumulative upgrade of v2.7.1 (user confirmed manual acceptance). No engine, save schema, database migration, catalogue values, soundtrack or legacy source changes. The installer preserves SQLite and private media, backs up modified files, and rejects unexpected local edits.

## Implemented

- Compact persistent game toolbar: Party, Inventory, Materia & equipment, Journal, Map, Save status; gil, victory count, music and volume controls.
- Desktop scene, menu, party, journal and mini-map fit much closer to a single screen; responsive mobile stacking. Long scene menus may scroll internally. Save remains automatic; the Save menu explains this and links to save slots.
- Shop catalogue opens in a native accessible dialog from the scene. Real Django form-associated purchase controls retain CSRF and revision protection. Catalogue reopens after a purchase; map closes after travel. The character sheet works from both toolbar and HUD. Dialogue and puzzle actions use the existing engine.
- Full-size generated regional map, current location and legal routes driven by game state. No travel bypass.
- Independent battle artwork per enemy species, individual health labels, selected-target glow and ring. Battle terrain is determined by the current scene, not by the first monster. Existing music persists during asynchronous actions.
- NPC images in town menu, merchant portraits and catalogue item illustrations. Actual HTML/CSS/JS, not full UI mockups embedded as gameplay.

## Art audit and limitations

This is a UX and art-improvement release, not completion of every cinematic illustration. Some previous image generations returned entire interface mockups rather than clean production assets. Those full mockups are not embedded as game backgrounds. Small clean illustration crops are used at limited display sizes, not upscaled into full-screen scenes. The following list is a production art audit:

| Scene | Asset | Status / missing details |
|---|---|---|
| Abreheim and umbrella girl | scene-town.webp, 1672x941 | Dedicated illustration from v2.7.1: umbrella girl, small village, shop, inn, alley. |
| Regional map | region-map.webp, 1672x941 | Newly generated clean illustration, paths and distinct regions; HTML labels. |
| Crossing and chest | scene-crossing.webp | Interim detail of the new map, aerial perspective; chest visual still needs dedicated variant. |
| Eastern forest | scene-forest.webp | Interim enchanted forest detail of map; separate ground-level art needed. |
| Northern mountains / climbing | scene-mountains.webp | Interim mountain detail of map; dedicated cliff, ledge and climbing variants needed. |
| Southern Snow | scene-snow.webp | Interim snow detail of map; no buried-monster scene yet. |
| Lisa | scene-item-shop.webp | Reuses a clean illustrated shop scene with matching merchant portrait; dedicated higher-resolution art still needed. |
| Ophelia | scene-weapon-shop.webp | Clean merchant portion from approved concept; matched portrait, displayed at limited size; full-width standalone weapon shop still needed. |
| Mystica | scene-materia-shop.webp | Small clean portrait/scene crop from approved concept, displayed without full-screen enlargement; dedicated shop artwork still needed. |
| Inn / reception | scene-inn.webp | Existing illustrated inn with matching portrait; dedicated high-resolution art pending. |
| Library | scene-library.webp | Existing clean library art; conditional visitors are not yet visually varied. |
| Sleeping / bedroom | scene-bedroom.webp | New interim vector art with two beds, window, closet, drawer; cinematic bedroom and sleep variants needed. |
| Alley / green hat / wall / wall offer | scene-alley.webp | Existing illustration includes mist and townspeople; individual conversation art still needed. |
| Dark alley | scene-dark-alley.webp | Darkened alley illustration; dedicated branch art pending. |
| Round Room | scene-round-room.webp | Small clean illustration crop with statue and paintings. Exact green walls, boxes, axe and table still need a dedicated image. |
| Basement / tunnels / challenge | scene-basement.webp | New interim illustration with two passages; challenge-woman and cinematic dungeon art pending. |
| Cave entrance / chamber / doors | scene-cave.webp | New interim diagram-like illustration with torches, skeleton, rod and two doors. Dedicated cinematic variants needed. |
| Spider / snake | monster-spider.webp, monster-snake.webp | Isolated painted sprites from existing artwork, no baked health bars. |
| Dragon / lizard | monster-dragon.webp, monster-lizard.webp | Small painted creature crops, interim, need high-resolution standalone sprites. |
| Giant | monster-giant.webp | Interim vector creature illustration; dedicated painted giant needed. |
| Items | item-*.webp | Individual weapon/gear thumbnails from approved concept; generic consumable and materia symbols. |

Some images are therefore not yet at the quality of the approved concept. The full UI concepts are not screenshots of this installed version. No new story text or rules were invented to fit the artwork.

## Test commands

Installer runs existing and new Django/engine tests before launching the server. In build environment Django package install was unavailable; 60 standalone engine tests, the existing 12 Chromium DOM regression checks and 12 new panel checks passed. DOM fixture tests mock HTTP and do not test live Django/audio playback.

For live Chromium test (separate temporary Django test database, no changes to your saved games):

```bash
cd ~/projects/Lost_Shadows && source .venv/bin/activate
python -m pip install playwright
python -m playwright install chromium
python manage.py test scripts.test_live_browser
```

If Chromium browser dependencies are missing in Ubuntu, `python -m playwright install --with-deps chromium` installs required system packages; do this only if needed. The live test is opt-in and not executed in the build environment.

Manual acceptance: resume a save, check visible toolbar and compact layout, open Lisa/Ophelia/Mystica catalogues, buy an affordable item and verify stock/gil updates while the popup stays open, close it, travel through map, target distinct enemies and attack/cast, inspect heroes, verify music continuity, check mobile width, restart and verify save. Report artwork/text mismatches separately from functional bugs.
