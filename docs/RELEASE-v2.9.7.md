# Lost Shadows v2.9.7 — immediate chest ambush and cinematic art batch 2

This cumulative upgrade is based on the user's accepted v2.9.6. It is not the complete cinematic edition.

## Immediate battle
Opening a Crossing chest that triggers an ambush already creates the encounter in the same engine action. The prior presentation layer incorrectly required a second acknowledgment. The Django play view now renders battle controls whenever the saved phase is `battle`, selects the battle soundtrack, and retains the actual ambush message in the battle caption. There is no separate "Face the approaching monsters" button. Existing saved ambush events render the same way, without mutating state on GET. The first successful combat action consumes the presentation event. The old acknowledgment action is retained only for compatibility with stale clients. No changes to encounter probabilities, reward quantities, targeting, battle turn, or revision protection.

## Art
One newly generated standalone single-dragon painting on the Crossing bridge (1672 × 941 pixels, converted to WebP without resizing). All previous approved images retained. Two other generations produced promotional UI graphics; those are not assets or evidence of release completeness and are excluded.

The artwork registry contains 10 approved groups out of 550 (9 of 440 active, 1 of 110 planned). The remaining 540 are not generated or included. Exact-match fallback behavior is unchanged: real enemy controls and environment if matching art is unavailable. `scripts/audit_battle_art.py` checks the full matrix, registry and WebP files; use `--show-missing` for exact prompts/file names, `--require-complete` for the eventual full release gate, or `--active-only` for currently reachable locations. The audit cannot judge visual composition; individual review remains necessary. The strict completion gate intentionally fails for this incomplete art batch.

## Testing
76 standalone engine and artwork tests passed. Two Chromium fixture checks passed (desktop/mobile; mocked responses), checking one chest POST, immediate battle controls, soundtrack selection and correct subsequent attack revision. Added two Django integration tests for new and existing saved ambushes; full Django suite must execute on ASUS (Django not available in build container). No new migrations. No CSS changes, no sprite compositing, no changes to inventory, shop, library, inn or reward display. Live visual playtest remains necessary.
