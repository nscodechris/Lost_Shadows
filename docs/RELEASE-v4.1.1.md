# Lost Shadows v4.1.1 — Touch & Mobile Polish

This source-only overlay targets v4.1.0. No new artwork, music, dependencies,
database migrations, deployment changes, story changes or combat formulas.

## Changes
- Floating content-sized clue tray; one/empty item max 270 CSS px; swipe
  item names or tray space, or use arrows. The artwork itself is a drag handle.
- Touch and pen pointer drag: illustrated ghost, highlighted legal target,
  retract tray when dragging upward/out of it, combine by dragging onto
  another item, return to the pouch dock to reopen; invalid drops make no
  gameplay request. Tap selection/use and desktop HTML drag/drop stay.
- Hint list uses the existing legal buttons; markers have 44 CSS px hit
  areas, collision-aware positioning, and small guide lines for moved points.
- Mobile map: full image within a compact modal; story and clues scroll
  independently in landscape. The existing map actions and locks remain.
- Mobile framing defaults to fill for broad landscapes and complete painting
  for object/detail rooms; preference is separate from desktop. Change it in
  Menu. No guarantee that every crop contains every object; use Full painting.
- Compact vector dock icons. Existing battle fit, dialogue, reward,
  inventory, privacy, and account deletion are retained.

## Research
- Broken Sword 5 mobile slide-and-tap and item-to-item / scene interaction:
  https://apps.apple.com/us/app/broken-sword-5/id720656825
  https://toucharcade.com/?p=148749
- Revolution interview on platform-specific input:
  https://www.pocketgamer.com/broken-sword-5-the-serpents-curse/chat-with-charles-we-talk-to-mr-broken-sword-about-adventures-place-in-2016/
- Apple touch-control and game layout guidance:
  https://developer.apple.com/design/human-interface-guidelines/game-controls
  https://developer.apple.com/design/human-interface-guidelines/designing-for-games

## Verify
Run `python scripts/test_touch411.py` after installing Playwright/Chromium.
This test sends real Chromium touch events (CDP) to representative fixtures.
It is not a real Safari or live Django test. Run `python manage.py test game engine`,
`python manage.py test scripts.test_live_viewport402 scripts.test_live_mobile410`,
and `python scripts/test_mobile410.py` before deployment. Physical iPhone
testing remains required. Follow the established Azure preflight/deploy
workflow using the same commit, no server reconfiguration.
