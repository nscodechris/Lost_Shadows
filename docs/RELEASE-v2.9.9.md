# Lost Shadows v2.9.9 — Artwork Production Engine

Upgrade from v2.9.8. The game rules, runtime artwork and CSS are unchanged. Existing `.art_production/` candidates, approvals and metadata are not overwritten or packaged. Existing database, user accounts and music are preserved. No new artwork was generated in this release. The 550-scene completion gate remains unchanged.

## Install and resume
Stop the old producer with Ctrl+C and allow it to exit, and stop Django before installation. Download the ZIP, then use:

```bash
cd ~/projects/Lost_Shadows
ZIP=/mnt/c/Users/chris/Downloads/Lost_Shadows_Reborn_v2.9.9_production_engine.zip
bash <(unzip -p "$ZIP" scripts/run-v2.9.9.sh) "$ZIP"
```

Stop the development server (Ctrl+C), then `source .venv/bin/activate` if needed. No paid calls during installation. Status and dry-run planning are free. The producer uses the existing Flare model and high quality, native 2048x1152 for scenes; items are 1024x1024. The default pool is eight concurrent HTTP requests, adjustable 1–8. Cloud service rate limits, not local CPU cores, determine actual throughput. Existing valid candidates are skipped, not regenerated. Active battle environments are prioritized; single/double groups precede triples, then unused forest/mountain locations. Explicit --key or --low-resolution-only overrides that ordering.

```bash
python scripts/produce_art.py status
python scripts/produce_art.py generate --workers 8 --limit 550
read -rsp 'OpenAI API key: ' OPENAI_API_KEY; export OPENAI_API_KEY; echo
python scripts/produce_art.py inspect --workers 8 --limit 8 --budget-usd 2 --execute
python scripts/produce_art.py generate --workers 8 --limit 8 --budget-usd 2 --execute
```

After verifying the pilot, inspect the rest of the old candidates, replace the identified low-resolution art, and generate the rest:

```bash
python scripts/produce_art.py inspect --workers 8 --budget-usd 2 --execute
python scripts/produce_art.py generate --workers 8 --low-resolution-only --limit 16 --budget-usd 3 --execute
python scripts/produce_art.py generate --workers 8 --limit 550 --budget-usd 30 --execute
```

New candidates automatically receive a paid GPT-5.4 mini inspection unless `--no-inspect` is specified. The inspector receives only the candidate image and its art specification. It returns an advisory PASS/REVIEW/FAIL, observed monster order and notes covering scene accuracy, species, count, text, visual quality and composition. It is not authoritative. No auto-approval, auto-import or paid auto-regeneration. Run `inspect` again for saved but uninspected images. The API key is read from the environment, not persisted in metadata. `store:false` is used on Responses inspection requests; provider retention policies still apply. The inspection payload/response is mocked in offline tests, not live verified.

## Budget and recovery
- `--budget-usd` is an estimate limit **per invocation**, not an enforced provider spending cap or remaining credit balance. It does not include v2.9.8 charges or other applications. Each paid call reserves an estimate before submission: image $0.10, inspection $0.03 by default. Change these with `--image-reserve` and `--inspection-reserve` if appropriate. When API usage arrives, estimates use returned input/output token counts and the known standard rates, conservatively ignoring discounts. Unknown costs retain their reserve. Actual usage can exceed the estimate (including in-flight requests), so set provider-side spending controls and monitor usage. No automatic replenishment or billing action.
- Standard direct Image 2.5 pricing used in estimate: $5/million text input, $8/million image input, $30/million image output; vision GPT-5.4 mini $0.75/million input, $4.50/million output. Other model IDs retain reserve unless recognized. See https://developers.openai.com/api/docs/pricing and https://developers.openai.com/api/docs/guides/image-generation. Estimates are not invoices.
- Progress reports active workers, completed/queued calls, throughput, approximate ETA, reported tokens, estimated USD, unresolved/reserved USD. ETA is based on currently scheduled calls, not future manual review or as-yet-unscheduled inspections; it can change when inspections are queued. A separate `status` summarizes persisted metadata and attempts. Candidate and ledger totals overlap: do not add them.
- Ctrl+C stops new submissions and drains/saves in-flight requests. Wait for the process to exit before starting another. One exclusive lock protects generation, inspection, review, status, import and package. Hard termination may leave an uncertain paid call. Requests with unknown outcome, HTTP errors or timeouts are recorded and held, not silently retried. After checking billing, explicitly select such a job with `--key ... --retry-uncertain`. For an HTTP 429 lower `--workers` and check API limits. Do not retry blindly. A validated image is written with SHA-bound metadata. If generation is interrupted between writes, preserve the existing file before explicitly replacing it. No API billing refund is implied by a local validation failure.

## Visual review and final integration

```bash
python scripts/produce_art.py inspect --workers 8 --budget-usd 3 --execute
python scripts/produce_art.py review
explorer.exe "$(wslpath -w "$PWD/.art_production")"
```

Open review.html; manually approve/reject and correct the observed left-to-right species when needed. The AI notes are shown alongside each image. Export review.csv. The existing CSV format and approvals are compatible. Import only manually approved candidates, with Django stopped:

```bash
python scripts/produce_art.py import-approved --approval-file /mnt/c/Users/chris/Downloads/review.csv
python scripts/audit_battle_art.py
python manage.py test game engine
python manage.py runserver 127.0.0.1:8008
```

When all 550 scenes and low-resolution replacements are ready, package with the new baseline:

```bash
python scripts/produce_art.py package --baseline /mnt/c/Users/chris/Downloads/Lost_Shadows_Reborn_v2.9.9_production_engine.zip --output /mnt/c/Users/chris/Downloads/Lost_Shadows_Reborn_v3.0.0.zip
```

The full-edition builder refuses incomplete coverage. Existing approved artwork paths are included; staging, credentials and database are excluded. Review still requires human judgment.

## Verification
76 standalone engine tests and 17 offline production/worker tests passed. Tests include 8 simultaneous simulated API calls, cost math and reserve limits, safe interruption, HTTP 429, persistent uncertain-request hold and explicit retry, mock vision schema, inspection checksum and manual approval, older candidate resume, and active-first priority. Full Django suite and live API calls remain to verify on the user's machine. No paid requests made here. No CSS additions or overrides.
