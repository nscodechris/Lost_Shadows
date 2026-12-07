# Lost Shadows — Reborn v2.0.0

First playable vertical slice, based on the original Lost Shadows commit `6ba1a7d` and the provided soundtrack archive. The legacy files remain untouched at the root of your Git repository. This release adds a new, independent Django app rather than running or importing the legacy Windows code.

## Local installation (Ubuntu 24.04 / Python 3.12)

Download the release ZIP into Windows Downloads. Open Ubuntu, `cd ~/projects/Lost_Shadows`, and switch to `feature/lost-shadows-reborn` (create it if necessary). Run:

```bash
ZIP=/mnt/c/Users/chris/Downloads/Lost_Shadows_Reborn_v2.0.0.zip
bash <(unzip -p "$ZIP" scripts/run-v2.0.sh) "$ZIP"
```

Adjust the Windows path only if necessary. Installer checks the archive and collisions, preserves legacy files, installs dependencies into `.venv`, backs up an existing SQLite DB, migrates, seeds, checks, tests, collects static files and starts on port 8008. If it stops due to a conflicting file, preserve local edits; do not reset your repo. Install is for local development only. On later launches:

```bash
cd ~/projects/Lost_Shadows
source .venv/bin/activate
python manage.py runserver 127.0.0.1:8008
```

## Play

1. Visit http://localhost:8008/ and create a local account.
2. Start an adventure, optionally name the heroes (Cloud and Elena defaults).
3. Face the Scary Spider at the Crossing. Choose attack, Fire, potion, ether, defend, steal or escape. Play proceeds hero-by-hero, then enemy response. Every successful action auto-saves in SQLite.
4. Return to Abreheim to buy supplies or rest. Each save has separate inventory and stock. You can sign out and return to the same save, or start a separate adventure. Click Enable music to allow browser audio; the selected track changes with the scene, subject to browser autoplay rules.
5. Create a second account and confirm that it cannot see the first account's save.

## Original data provenance

`game/catalogue.json` was extracted with Python AST literal parsing from `new_hero_classes.py`, without executing the legacy script. It holds 113 records (12 tables): item shop stock for Abreheim and North Cave, spell power/MP/gil/type and sale data, five enemy types, 20 enemy-level rows, eight equipment records and their buy/sell tables, initial shop visit and purchase-history records. Original column labels and values, including duplicate/blank column labels and misspellings, are retained. The seed command stores these in the `Definition` Django ORM table with structured JSON column/value arrays, unique category/key and idempotent insertion. Catalogue entries can be viewed in admin (`python manage.py createsuperuser` if desired). The active slice reads its Fire, weapon, spider and shop values from the seeded DB. Editing definitions does not retroactively alter saved state.

`engine/rules.py` ports the original strength, magic, spirit, HP, MP, physical/magic attack, XP threshold, enemy HP, enemy reward and hit formulas; potion/ether use 30% restoration. The initial stat formulas, weapon/magic calculations and progression are covered by pure Python tests. The original workbook level table is preserved as data; calculation functions are the source of the runtime formulas. Level cap 20 reflects the original arrays. Guarded enemy damage uses the original /40 divisor, normal damage /25. The first release intentionally adapts some mechanics: two heroes vs. one spider, a starter loadout (200 gil, two weapons, Fire, three potions and one ether), shared inventory and gil, one steal per battle, simplified escape/defend, one AP on victory, 25-gil rest, free recovery when defeated and short of funds, finite stock, repeatable encounters. Those are new vertical-slice design decisions, not claims of complete mechanical parity. The original prologue reward choice, status effects, white magic, other spells, equipment selection, full shop economics, multiple enemies, bosses, complete chapters, puzzles, travel map and legacy saved-game importer are not yet implemented. Some catalogue entries are therefore reference data only.

## Persistence and authentication

`Adventure` stores owner, name, timestamps, revision and versioned JSON state in SQLite. This first version uses a single transactional save snapshot, rather than fully normalized individual character/equipment/quest tables; definitions are separate ORM records. No Excel or shelve dependency. Each action is a CSRF-protected POST and verifies ownership; atomic revision checking rejects duplicate submissions. Django's built-in account/password handling provides independent accounts and saves. No real-time multiplayer, public hosting, password-reset email or production hardening yet. Do not expose the dev server to the Internet. Static secret is for local development only; set deployment-specific credentials/security before hosting.

## Visuals and music

The release includes AI-created cinematic spider scenery, hero portraits cropped from the generated concept art and an Abreheim scene, rendered as WebP files. The browser uses real HTML/CSS and server-backed controls, not a screenshot UI. The style follows the dark navy and gold mockup, not a pixel-identical clone of that concept. Twenty original user-supplied MP3 files are preserved under `private_assets/music/`, excluded from Git. Four scene tracks (Crossing, battle, victory and town) are wired to game state; intro is available in the server allowlist but not yet used, and remaining tracks are reserved for later scenes. Audio is served through authenticated fixed-name endpoints rather than public static paths. Keep the release and MP3s private unless distribution rights are established.

## Testing

Run `python -m unittest engine.test_rules` for the standalone suite and `python manage.py test game engine` for full integration tests. The default Django runner also excludes legacy experimental scripts from discovery. The release builder verified all 13 standalone tests, 50 deterministic simulation seeds within those tests, Python compilation, JavaScript syntax, archive integrity and installer prepare-only behavior. Django could not be installed in the build environment (network unavailable), so migrations, template rendering, integration tests, browser playback and actual UI appearance must be verified on your machine. The installer will stop on any failed check/test, before starting the development server.

Suggested commit after acceptance: `feat(game): introduce Lost Shadows Reborn Django vertical slice`. Inspect `git status --short` and ensure private assets, SQLite and venv are ignored before staging. Do not stage the legacy installer archives or soundtrack. Do not push or deploy until the local acceptance checks pass.
