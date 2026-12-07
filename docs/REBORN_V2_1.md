# Lost Shadows — Reborn v2.1.0

Cumulative upgrade of v2.0.0. Stop the running server (Ctrl+C), download the ZIP, and run in the existing `~/projects/Lost_Shadows` development checkout:

```bash
ZIP=/mnt/c/Users/chris/Downloads/Lost_Shadows_Reborn_v2.1.0.zip
bash <(unzip -p "$ZIP" scripts/run-v2.1.sh) "$ZIP"
```

The upgrade compares each existing release file to its exact v2.0 or v2.1 hash, rejects unknown local modifications before installing, and backs up replaced files plus the current SQLite database in `.local_backups/before-v2.1-*`. It leaves the original legacy files and account/save records in place. No schema migration is required. All 20 private MP3s remain excluded from Git. Existing save slots continue exactly where they were; only newly created adventures see the opening. The installer will run the Django checks and tests before launch. Do not publicly deploy this development configuration or soundtrack.

## New features

- Original three prologue passages (including original spelling), extracted from `intro()` in `new_hero_classes.py`; original Mind/Heart choice probabilities from `intro_2()`, and Chapter One text from `story1()`.
- New generated Portal of Time illustration; the three passages share this cinematic background. Browser typewriter animation, reveal text, Continue and Skip (skip jumps to destiny selection). Reduced-motion preferences show full text. Start button enables intro music; `prologue.mp3` is used for Chapter One as a new presentation choice. Audio continues within the three passages; transitions between server-rendered pages still depend on browser autoplay policies.
- Mind awards 200 or 500 gil to each hero (400 or 1000 pooled gil, equal probabilities); Heart gives each hero a serpent ring (40%) or poisons both (60%). The reward is persisted before showing Chapter One; revision and phase validation prevent re-rolling. Refresh before choosing restarts the cinematic, after choosing resumes the chapter screen. Existing v2.0 starter loadout is retained (200 gil, 3 potions, 1 ether).
- The ring is automatically equipped in this release; poison deals legacy-formula damage `ceil(enemy_max_hp * enemy_strength / 60)` for two completed enemy rounds, with antidote action or inn rest available to clear it. This is a simplified adaptation of the legacy timing and ring handling, not a full port of the status system.
- Click either hero card to inspect portrait, HP, MP, level, XP target, AP, attributes, equipped weapon, armour/ring, available Fire spell, and shared party inventory. Close with button, Escape, or outside click. Opening a sheet never spends a turn or writes state. Individual inventory bags and equipment changes are not implemented yet; do not confuse shared items with personal gear.
- Favicon added, navy/gold styling preserved.

## Verification

Build environment: 19 pure Python tests passed (including 6 prologue/status tests and prior 50-seed combat simulation); Python compilation, JavaScript syntax, installer upgrade and repeat-run checks, and Chromium tests of prologue navigation and hero dialog dismissal using isolated HTML fixtures (not Django-rendered pages). The build environment does not have Django installed. The cumulative release includes 12 Django integration tests (31 tests total with engine suite), to be run on ASUS by the installer. Browser acceptance and actual soundtrack transitions still need local confirmation. No changes were made to the user's home server or Git remotes.

## Manual acceptance

1. Resume your existing saved adventure: no forced prologue or reset. Click either hero, inspect stats and items, close, confirm turn unchanged.
2. Create a new adventure (separate slot). Begin prologue; listen to music, reveal or read each of the three passages, continue to Mind/Heart. Verify the reward. Reload and verify reward does not change. Enter Chapter One and the Crossing.
3. Create another new slot to test Skip, Heart, and account/save independence. If poisoned, test two full enemy rounds or use an antidote. If awarded rings, inspect them on both hero sheets.
4. Fight and win as before, check inventory, exit and resume. Verify soundtrack and graphics; no battle audio seamless-reload guarantee yet.

Suggested commit: `feat(game): restore cinematic prologue and hero character sheets`. Review git status and keep SQLite, soundtrack and local backups out of Git.
