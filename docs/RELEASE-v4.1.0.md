# Lost Shadows Reborn v4.1.0 — Mobile Experience & Account Privacy

Source-only upgrade for the v4.0.5 mobile playtest deployment. No new artwork,
music, API keys, migrations or changes to combat mathematics, saves, Compose,
Tailscale, or the Azure deployment script. The installer does not overwrite
the deployment fixes made after v4.0.5.

## Changes

- Device-adaptive game shell: short landscape windows, small portrait
  windows, and phone-size coarse-pointer devices use the mobile interface.
  Desktop and larger tablet layouts keep the previous controls.
- Exploration: collapse the old toolbar and HUD; bottom dock exposes Pouch,
  Hints, Party, Journal, Map and Menu. Menu contains inventory, save slots,
  settings, full painting toggle, actual persistent audio controls, and account
  management. No duplicate game action submitters or audio elements.
- Clues: open the original adventure pouch as a horizontally scrollable
  bottom drawer. Item artwork is 80px in landscape and 92px in portrait;
  swipe or use previous/next. Examine, select, combine, put away, or close
  the drawer with "Use on scene" and tap a room object. Existing drag/drop
  and server-side validation are preserved. No new clue shortcuts.
- Hotspots: compact markers, larger touch targets, labels on demand via
  Hints. Cropped scene objects retain edge markers and Full painting remains
  available in Menu. Direct tap actions are deliberately preserved; there is
  no extra mandatory confirmation tap before moving or solving a puzzle.
- Battle: bottom Attack, Magic, Items, Defend, Steal, Escape and Menu.
  Magic and Items show the original enabled/disabled submitters with MP
  costs and item quantities; opening a menu consumes no turn. Enemy targets
  and active hero status are compact. Short landscape uses a narrow right
  status rail, not a command sidebar, allowing a full-height composition-safe
  painting. Portrait uses status strips and a two-row action bar. Battle art
  always uses contain, so it is never stretched or cropped; some aspect
  ratios still leave margins.
- Dialogue, rewards, chest, tic-tac-toe, journal and map retain their existing
  logic and gain touch-oriented sizing/overflow adjustments. Prologue gets
  compact landscape presentation. Motion preferences remain respected.
- Account: login-required /accounts/delete/ with CSRF, current password and
  explicit confirmation. Removes only the authenticated ordinary player's
  account, related Adventure rows and database-backed sessions. Staff and
  superusers are protected. /accounts/export/ downloads own saves as JSON
  (no import feature). /privacy/ explains private playtest data handling.
  Older database backups are not erased by account deletion; the server
  operator must set retention and avoid resurrecting deleted accounts.
  A public commercial release needs public privacy/support and deletion
  URLs and a documented backup retention process.

## Research basis

- Broken Sword: Reforged mobile store listing (touch-specific play support):
  https://apps.apple.com/us/app/broken-sword-reforged/id6743181287
  The horizontal clue drawer is inspired by the player's requested Broken
  Sword inventory pattern, not a copy of the game's UI.
- Apple Designing for games and Game controls: safe areas, readable menus,
  appropriate touch targets and contextual controls:
  https://developer.apple.com/design/human-interface-guidelines/designing-for-games/
  https://developer.apple.com/design/human-interface-guidelines/game-controls
- Android accessibility and bottom-sheet guidance:
  https://developer.android.com/guide/topics/ui/accessibility/apps
  https://developer.android.com/develop/ui/compose/quick-guides/content/create-bottom-sheet
- Apple account deletion:
  https://developer.apple.com/help/app-review/guideline-reference/5-1-1-account-deletion/
- Google Play account deletion:
  https://support.google.com/googleplay/android-developer/answer/13327111

## Verified in package development

- 40 mobile Chromium fixture cases (5 phone sizes, 3 artwork/target
  combinations per phone, drawer, item use/combine, hints, menu routing,
  framing, rewards, rotation, desktop fallback, safe area and prologue).
- 64 older Chromium fixture cases: 24 viewport, 14 dialogue, 8 artwork,
  18 battle composition.
- JavaScript combat presentation and audio routing regression scripts.
- Landscape 844x390: 597x336 CSS px complete painting for 16:9 art.
  Simulated 46px left/right and 21px bottom safe areas: 564x317.
  667x375: 549x309; 390x844: 384x216. These are measurements from
  representative HTML fixtures and do not represent physical Safari tests.
- New Django account privacy and rendered-markup tests and opt-in
  live-browser test provided. They must be executed in the user's venv
  or Azure; Django is unavailable in package-development environment.

## Local validation

    python manage.py check
    python manage.py test game engine
    node scripts/test_presentation.js
    node scripts/test_audio402.js
    python scripts/test_mobile410.py
    python scripts/test_viewport402.py
    python scripts/test_dialogue403.py
    python scripts/test_artwork404.py
    python scripts/test_battle_art405.py
    python manage.py test scripts.test_live_viewport402 scripts.test_live_mobile410
    python manage.py collectstatic --noinput

Run the existing Azure preflight and approved deploy, using the same commit.
No one-time server setup or music transfer is necessary. Test account deletion
with a disposable account, not your actual adventure account.
