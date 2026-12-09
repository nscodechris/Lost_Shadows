# Lost Shadows v4.1.2 — Mobile screen design

Base: v4.1.1 touch release. Presentation-only upgrade; no engine, database, deployment, account, art or soundtrack replacement.

## Changes
- Exploration artwork uses the height previously occupied by the scene header. Location title and protected exit controls float above it. The direct framing icon switches between Fill and Full painting. Shops and inn/reception default to fill; detailed puzzle rooms retain full composition by default. Touch hotspot placement avoids header controls when possible.
- Northern Mountains displays the existing equipment restriction and the legal climbing route when Iron Gloves are owned. Location information is also available on demand. No routes unlocked and no puzzle solutions added.
- Map opens as a dedicated view. In landscape the heading and close/Journey controls float over the full composition, with compact legend. Journey switches to the objective and milestones. Existing legal travel submits remain unchanged.
- Round Room lockbox screen displays one box at a time; four number wheels and direct numeric input share the existing rectangle_code/triangle_code POST fields. Nonselected inputs are disabled on mobile to avoid interfering with form validation. Clues are a separate tab. Existing actions, penalties, and rewards remain server-validated.
- Menu, settings, inventory, catalogue, party, character sheets, journal and saved-game dialogs share a safe-area mobile shell. Inventory has Supplies and Adventure clues tabs. Audio control is moved, not duplicated, when opening Settings.
- Pouch is anchored near its control, with separate info button so labels stay readable. Touch drag is cancelled when leaving the app or losing focus. Existing drag/drop, combination and tap-to-use are retained.
- Browser cache revision and displayed version updated to 412.

## Design references
Broken Sword 5 App Store (slide/tap and inventory interaction): https://apps.apple.com/us/app/broken-sword-5/id720656825
Broken Sword 5 Android screenshots: https://www.eurogamer.es/broken-sword-5-episode-one-android
GameSpot review: https://www.gamespot.com/reviews/broken-sword-5-the-serpents-curse-review/1900-6415597/
The Room review: https://www.gamereactor.eu/the-room-review/
Final Fantasy IX mobile review: https://toucharcade.com/2016/02/15/final-fantasy-9-review/
Developer interview: https://gamesbeat.com/the-challenges-of-porting-final-fantasy-ix-to-android-and-ios/
Thimbleweed Park community feedback about inventory/verbs: https://steamcommunity.com/app/569860/discussions/0/1318836262666895392/
Open-source engine design references (no external code copied): https://github.com/wanoo/web-scumm and https://github.com/scummvm/scummvm

## Verification
15 new Chromium fixture cases (844x390, 667x375, 390x844), including map travel, journey toggle, location info, framing, inventory tabs, moving the audio control, lock wheels, active POST field and hidden input handling. At 844x390 map artwork measured 676x380 CSS px (vs 471x265 for the old split map fixture); safe areas can reduce this. Earlier existing tests passed during development: 40 mobile, 18 touch, 24 viewport, 14 dialogue, 8 artwork, 18 battle fixture cases. JS combat and audio regression scripts passed, JS syntax and template block structure checked. Four new Django integration tests are included, but not executed here: Django unavailable. Fixture checks do not replace physical Safari testing.

## Deployment
Use install-v4.1.2.py from the project root. Run all local tests; then commit release files, push to origin and azure, run existing preflight and approved deploy. No changes to the deployment scripts, secrets, database or Tailscale. No new generation. Verify phone in both orientations; report any blocked hotspot, lock or exit.
