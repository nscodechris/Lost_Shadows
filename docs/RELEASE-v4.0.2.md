# Lost Shadows v4.0.2 — Immersive Experience

Base: the supplied `Lost_Shadows_v4.0.1_Source.zip`, including the cinematic soundtrack add-on.
This is a source-only upgrade. No database migration or artwork/music replacement.

## UX
- Protected exit rail above the art, using the existing legal actions and revision-checked form.
- Conversation/trial controls in a dedicated dock, separate from the painting and exit rail.
- Artwork uses an explicit aspect-ratio coordinate plane, preserving hotspot alignment.
- Viewport-fit desktop and landscape layout; side pouch on short landscape displays and laptops.
- Victory cards keep their confirmation visible, with two-column heroes and existing XP/gil animations.
- Responsive chest and discovery art; long content scrolls inside the relevant panel.
- Touch markers, persistent modal heading and compact map/lock pictures.
- Portrait remains a normal scrollable layout.

## Music
- `scripts/soundtrack_cinematic_v2.py` reuses the working direct-audio API workflow, with
  31 new briefs in `docs/soundtrack-v4.0.2.json` and a separate candidate workspace.
- No API requests during installation or gameplay.
- Generate six diverse samples first, listen, then explicitly import only approved audio.
- Music URLs version generated files, same-track transitions keep playback, victory is one-shot,
  and the settings show the selected track. Synthetic oscillator sound effects are disabled.
- `scripts/audit_soundtracks.py --url http://127.0.0.1:8008` compares installed and served MP3 bytes.

## Checks
- `python manage.py check`
- `python manage.py test game engine`
- `node scripts/test_presentation.js`
- `node scripts/test_audio402.js`
- `python scripts/test_viewport402.py` (Playwright + Chromium; fixture only)
- `python manage.py test scripts.test_live_viewport402` (live Django/Chromium, temporary DB)
- `python scripts/soundtrack_cinematic_v2.py generate --keys town library weapon-shop round-room snow battle --limit 6` (dry run)

The supplied archive intentionally omits the artwork, music and CSV coverage assets. Six old
artwork-dependent engine assertions cannot pass in the isolated source-only test tree.
Django was not installed in the build environment. The full integration suite and live
browser test must be run against the installed game. The responsive browser fixture and
mocked media controller checks were executed; no new music was generated or listened to.

Do not remove the old soundtrack workspace. New candidates are stored in
`.art_production/soundtrack-cinematic-v2`; replacing approved generated MP3s preserves
backups through the existing cinematic import workflow.
