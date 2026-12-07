# Lost Shadows v2.9.6 — cinematic artwork batch 1 + treasure UX

Cumulative upgrade from accepted v2.9.5. This is **not** the complete 550-slot art library. Nine slots are ready (eight active, one planned); 541 are missing (432 active, 109 planned). The three new full-scene native-resolution AI paintings are:
- Crossing bridge: single giant.
- Crossing waterfall: spider (left) and giant (right), standing in the stream.
- Northern cave entrance: dragon (left) and giant (right), in a snowy rocky cavern. This is an artistic interpretation of the mountain entrance; the story describes torches which are not visible in this painting.

One additional generated giant bridge painting duplicated an existing slot; two other generations returned fake UI. They are intentionally excluded. No sprite overlays, upscaled crops, fake UI, or new story encounter rules are introduced. Missing encounters still show the correct empty environment and real enemy controls. Art switches on living-group changes; a different available Crossing variant may be selected when the original has no matching survivor artwork.

## Treasure presentation
The existing closed chest image is now a large focusable submit button in the main image pane, against the location artwork. The left menu remains a second access path. Once opened, the reward artwork replaces the clickable chest; potion and empty/ambush illustrations show their existing panoramic scene at larger size, and gil uses the existing portrait art with the real environment behind it. Exact reward and quantity remain dynamic. No new chest art was approved in this batch. The view determines available chest actions from the engine options. Existing revision/duplicate protection and reward logic remain unchanged.

## Code and validation
Only one stylesheet is used, replacing the existing chest component rules in place. Legacy non-chest overlapping rules are not consolidated in this small update. No database schema changes. Standalone engine and artwork tests cover new file mapping, exact target identities, all group combinations, and coverage registry integrity. Added Django render/action tests for the large chest and waterfall encounter. The 73 standalone tests passed; the new desktop/mobile Chromium fixture (`scripts/test_chest_browser.py`) passed with mocked HTTP responses. Live browser visual acceptance and the full Django suite remain required on the user's ASUS.

The manifest is cumulative, with approved old v2.9.5 source hashes and original known obsolete asset deletion rules. Preserve user accounts, live database, legacy code, local assets and soundtrack. Install from the existing repository. The installer uses a database backup, tests, and collectstatic --clear.
