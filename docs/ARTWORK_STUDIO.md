# Lost Shadows v2.9.10 — Artwork Studio

Install on top of v2.9.9 Adaptive Turbo. Stop generation before installing. The patch adds a local review server and extends the complete-release builder to include Studio. It does not update gameplay or any artwork.

## Start

From the project directory with `.venv` active:

```bash
python scripts/artwork_studio.py serve
```

Open http://127.0.0.1:8010/ in Edge. The server binds to loopback only. No account or API key is needed for review. Do not expose it through Tailscale or a reverse proxy.

## Review

Filter by environment, AI verdict, decision, or low-resolution replacements. Search by monster or filename. Thumbnails load on demand and are cached locally; click a card to view the native image. For replacement artwork the current original appears next to the candidate. Confirm actual left-to-right species, editing the field if needed. A approves, R rejects, arrow keys navigate and Esc closes the preview (shortcuts are inactive in text fields). Select verified cards across pages and explicitly approve or reject the selection. AI PASS is not manual approval. Every decision is atomically saved in `.art_production/review.csv`, associated with the candidate checksum. Export CSV is optional. If you have decisions in a separate downloaded CSV, preserve it and merge those decisions into the workspace CSV before review; Studio reads the workspace file only.

## Regenerate

Reject bad images first. Open the regeneration panel and prepare a command with an explicit estimated budget. Run the command in another Ubuntu terminal, or remove `--execute` for a dry run. Existing rejected originals, metadata and decisions are archived under `.art_production/backups/`. Replacements do not inherit approval or inspection. Never manually delete the attempt ledger. The budget is an estimate per invocation, not an enforced API billing cap. Click Refresh from disk after generation completes. Avoid simultaneous mutation by the CLI and Studio; the workspace lock blocks conflicts.

## Import

Stop the Django game, not Studio. Click Import approved artwork and confirm. Existing import validation checks image resolution, opaque WebP, checksum, metadata, species order and duplicate battle art; originals are backed up. Restart Django after import and use `python manage.py collectstatic --noinput --clear` for collected static assets. Refresh the browser. Approvals do not affect runtime until imported.

## Complete release

When registered battles reach 550/550 and low-resolution count is zero, use the ZIP command in the release panel (adjust Downloads paths if needed). The v2.9.9 full baseline ZIP is required. The existing builder checks the battle registry, artwork sizes, Django checks, migrations and game/production/Studio tests before packaging. The v3.0.0 ZIP includes Studio; it excludes private candidates, database, keys and review history. Keep a backup of `.art_production` locally. The Studio patch itself does not contain your 555 locally generated paintings or a completed v3.0.0 game.

## Tests

`python scripts/test_artwork_studio.py` and `python scripts/test_art_workers.py`. Offline fixture tests; no API spending. Live visual acceptance is still required on your ASUS.
