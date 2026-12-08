# Lost Shadows Reborn v3.1.0 — Adventure Edition

Upgrade baseline: v3.0.0 Experience Edition. No new or replaced artwork.

- Visual adventure pouch, drag onto a scene hotspot or another item; select/tap for touch and keyboard use.
- Inspect an item using its info control; reveal/hide hotspots. Existing object inspection actions remain keyboard-accessible.
- The Travellers’ Seal: optional linked discovery through the inn bedroom, library, Crossing, alley and Round Room. Existing main puzzle path is unchanged, so old saves are not forced to find new objects. The cache reward is one-time.
- Battle stage fills its 16:9 canvas by default; original composition and desktop immersive options. Persistent browser preferences per account, including manual event advance and feedback visibility.
- Recent combat history is persisted in adventure JSON, capped at 250 events.
- Existing battle calculations unchanged; no database migrations.
- Puzzle objects use typographic symbols, not newly generated illustrations. Hotspot coordinates were estimated from the supplied paintings; inspect in your actual browser.
- Tests: 92 engine regression and adventure tests, JS presentation contract including manual advance and visibility, and JavaScript syntax checks. Django/browser execution must be verified on the development machine.

## Installation
From your active checkout, stop the running development server, then run:
`unzip -p ~/Downloads/Lost_Shadows_Reborn_v3.1.0_Adventure_Edition.zip scripts/run-v3.1.0.sh > /tmp/lost-shadows-v310.sh`
`bash /tmp/lost-shadows-v310.sh ~/Downloads/Lost_Shadows_Reborn_v3.1.0_Adventure_Edition.zip --prepare-only`

The installer validates all file hashes, backs up local source and SQLite, refuses unexpected edits, and does not touch .env, private music, or .venv. Omit --prepare-only to run full checks and launch the development server.
