# Lost Shadows Reborn v2.9.8 — artwork production tooling

Baseline: v2.9.7, with user's successful 115 Django tests and 9 gameplay checks. No change to combat rules, saves, music, inventory, inn, story progression, or CSS. Added one previously generated, inspected standalone single-spider artwork for Crossing ruins, cropped to 1536×864 without enlargement. 11/550 registered; 539 battle paintings remain missing. This is not a complete cinematic edition. The full remaining art was NOT generated here.

## Production tool

`python scripts/produce_art.py` provides a resumable, explicit paid generation workflow for all 550 exact battle groups and 36 optional scene/item refresh jobs. The default model is `gpt-image-2.5-flare`, high quality, 2048×1152 scenes and 1024×1024 item art, based on the official Image API's supported model and size options. No API calls are made by installing, playing, planning, reviewing or packaging. The only paid action is `generate --execute` with an explicit request limit. No automatic retries after network failure, so an ambiguous timeout does not silently incur repeated charges. No API keys are packaged or stored; use a shell environment variable. Actual costs and rate limits depend on your API account; separate from ChatGPT Plus. Consult https://developers.openai.com/api/docs/pricing before running. API generation itself has not been tested against a live paid account in this environment.

Install and activate `.venv`, then install optional art dependencies:

```bash
python -m pip install -r requirements-art.in
python scripts/produce_art.py plan
python scripts/produce_art.py quality
python scripts/produce_art.py generate --limit 3
```

To explicitly authorize paid requests, enter a private key only in your own shell (do not paste it into ChatGPT):

```bash
read -rsp 'OpenAI API key: ' OPENAI_API_KEY; export OPENAI_API_KEY; echo
python scripts/produce_art.py generate --limit 3 --execute
```

Inspect three images before generating more. To generate every remaining candidate, first check pricing and configure your API spend controls. `--limit 550` caps new requests for missing battles, skipping approved artwork and already generated candidates. `--low-resolution-only` selects the currently low-resolution scene/item files; `--include-refresh` additionally queues optional replacements including otherwise usable images. Use `--key crossing-bridge/snake --replace --limit 1 --execute` to regenerate a rejected specific candidate. Multiple `--key` flags work. Existing candidates are saved in `.art_production/`, ignored by Git. Each output is validated for actual native dimensions, decodability and opacity; generation does not automatically approve images or guarantee visual quality. For review:

```bash
python scripts/produce_art.py review
explorer.exe "$(wslpath -w "$PWD/.art_production")"
```

Open review.html. Inspect each image at full size, check monster count, species, position, scene, lighting, sharpness and no embedded UI. Mark Approve/Reject, correcting the species order (space-separated) when needed. Download `review.csv` and import it by passing its actual path, or manually edit `.art_production/review.csv`.

```bash
python scripts/produce_art.py import-approved --approval-file /mnt/c/Users/chris/Downloads/review.csv
python scripts/audit_battle_art.py
python scripts/produce_art.py quality
```

Stop Django before importing. Restart to reload artwork registry. Existing assets/registry/matrix are backed up in `.art_production/backups/`. Only explicitly approved, unchanged, structurally valid candidates are copied into runtime assets. Registered scenes use original engine targeting indices, no gameplay edits. This workflow does not use compositing or resize an output to pretend it is higher resolution.

## Complete release gate

Once all 550 battle slots have genuine approved paintings and all identified low-resolution assets are replaced, generate the final ZIP. The builder checks coverage, low-resolution scene/item assets (minimum 1500×840 landscapes and 256px on both item dimensions), Django check/migration status, full game/engine tests and offline production tests before creating any final archive. It packages only the baseline release's explicit file list plus approved new artwork (no database, secrets or review staging); uses checksum-protected installer with backup. It does not claim subjective visual approval independently of the reviewer. Baseline ZIP must be this v2.9.8 package, kept unchanged.

```bash
python scripts/produce_art.py package --baseline /mnt/c/Users/chris/Downloads/Lost_Shadows_Reborn_v2.9.8_art_production.zip --output /mnt/c/Users/chris/Downloads/Lost_Shadows_Reborn_v3.0.0.zip
```

This intentionally fails until the required artwork is present. The complete archive, when created, has `scripts/run-v3.0.0.sh`.

## Verification

Standalone engine tests 76/76; five offline tool tests pass with mock API responses and a temporary isolated workspace. No paid API request was performed. Full Django suite awaits local installation because Django is unavailable in this container. One CSS file, unchanged. Existing fallback remains for unfinished battles; no transparent monster sprites. Historical test assertions were adjusted so they validate the correct dynamic registry/slot mapping even after the art matrix is complete, rather than expecting artwork to be permanently missing.
