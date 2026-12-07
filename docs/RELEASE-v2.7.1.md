# Lost Shadows v2.7.1 — navigation hotfix and regional atlas

Stop Django, install using `bash <(unzip -p "$ZIP" scripts/run-v2.7.1.sh) "$ZIP"`. Upgrade from v2.7.0 (or known v2.0–v2.2 predecessors); live database and legacy source are not in the archive. Existing music and saves are preserved. No migrations added. Static URL version updated to avoid old JS/CSS cache.

## Root cause and changes
The original asynchronous handler used `fetch(form.action, ...)`. HTML form controls named `action` shadow the reflected property; multiple controls produce a RadioNodeList, causing a POST to `/adventures/1/[object%20RadioNodeList]`. Use the literal action attribute and real submitter, same-origin URL, FormData and revision/CSRF fields. Applies to regular, map and dialog-associated buttons. Preserve soundtrack node, reopen an active hero sheet after action, and focus the heading on map travel. Failed responses no longer silently reload; require fresh state before further enhanced actions. Do not retry POST automatically. Existing server-side revision check remains.

New 1672×941 dedicated Abreheim scene includes umbrella girl, small village, villagers, shops, inn, cobbles and misty alley. The narrative and navigation are beside the artwork at desktop widths, stacked on narrow screens. The regional map is a newly authored scalable illustrated SVG atlas with mountain ranges, forest, snow, village, rivers and winding paths. Markers are real HTML submit buttons, not pixels; available routes come from engine options and current region is indicated. The atlas is still stylized 2D art, not a finished painted or 3D world map. Corrected the missing basement art selector to use interim cave illustration instead of the default battle image.

## Artwork continuity audit (remaining)
- Town/umbrella: updated scene matches the main narrative; close-up umbrella encounter artwork is not separate yet.
- Shops: existing distinct merchant thumbnails/backgrounds remain interim, not all dedicated full-size scenes.
- Inn bedroom/sleep: still shares lobby illustration; bedroom needs two beds, drawer, closet and window.
- Library: existing library image; NPC presence should vary with story flags; dedicated portraits needed.
- Round Room: still library fallback; dedicated circular green-walled chamber, dystopian paintings, iron statue with axe and chandelier needed.
- Basement and cave: interim shared cave illustration; separate two-tunnel basement, challenge chamber, torches, centaur skeleton and Tree/Lion doors needed.
- Forest, mountains, snow and non-spider combat: still interim vector art, not cinematic final assets. Spider scene is original generated battle art. No claim that every scene now matches its text.
- Existing story and combat code unchanged; all prior v2.7 limitations remain.

## Tests
60 engine tests pass in build environment. `scripts/test_browser_navigation.py` uses real Chromium DOM buttons, mocked fetch/location and production navigation code. Reproduces original RadioNodeList collision and validates shop, inn, attack, spell, target, puzzle input, tic-tac-toe, external map button and dialog action; preserved audio node; duplicate submission suppression; visible failed action; mobile horizontal overflow. Actual network navigation is blocked in the build environment; Django isn't installed there. Two Django map/template regressions added; full suite expected 83 tests on ASUS. Optional isolated browser fixture: install `playwright`, run `python -m playwright install chromium`, then `python scripts/test_browser_navigation.py`; no game database access. Real application browser acceptance still required.

## First acceptance pass
1. Load same saved adventure in Abreheim. Click Lisa, leave shop, enter inn, leave inn, talk to umbrella girl, return to town. Check server POST `/adventures/<id>/action/` returns 302 then GET 200, no RadioNodeList 404.
2. Click the Crossing map marker from town. Check current marker, available routes, forest travel and return. A locked path must not bypass story rules.
3. Explore until a battle; target, attack, Fire, defend, use an available item. Check music continuity and correct rewards. Click Cloud/Elena and use a valid out-of-battle item.
4. Check the umbrella girl is visible, the menu doesn't hide her, and map is readable on desktop/mobile. Note any art/text mismatch and exact scene.
5. Reload and verify saves. Test admin in fresh tab if needed. No changes to CSRF security in this patch.
