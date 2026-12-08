# Lost Shadows Reborn v3.1.3 - Adventure & Reward Experience

Install on the v3.1.2 checkout using `python /tmp/install-v3.1.3.py <zip>`.
Stop the development server before installation. The existing artwork hotfix,
candidate directory, artwork, database, .env and private assets are not replaced.

- Removed duplicated location actions/description panel from the play view.
- Scene buttons and conversation overlays still use legal engine actions.
- Merchant catalogue hotspot remains visible even with hints hidden.
- Larger, equal-height visual adventure pouch cards; modal has no hotspot toggle.
- Combine inside Inventory; the updated dialog reopens with the resulting object
  and discovery feedback. Explicit Use selected item on scene closes the modal.
- Large chest reward art and visual discovery cards for new exploration items.
  Rewards are already committed by the engine; dismissing does not award twice.
- Victory wallet shows previous balance + awarded gil and counts to the saved total.
  XP and AP presentation retained, including reduced-motion preferences.
- Clues have discovery source, title, recorded evidence, and known leads.
  No unobserved clues or new puzzle solutions are revealed.
- Castle map marker aligned to the new castle painting; no new travel route.
- Manage saves via the Adventures navigation or the Save dialog. Deletion requires
  a confirmed POST, CSRF, matching revision and ownership. Backup before testing.

Verification: 108 recovered engine tests run, 103 passed, 5 failed because full
battle artwork files are not accessible in the truncated source archive.
7 new pure Python tests passed. Existing JS presentation contract and syntax
checks passed. Five Django save-management tests included for local execution;
Django and real browser acceptance are not available in the build environment.

Acceptance checklist:
1. Enter each merchant; click the merchant with hotspot hints off, buy an item,
   leave using the exit hotspot. Confirm no redundant location menu.
2. Collect a new item: view reward artwork, dismiss, reload, verify exactly one item.
3. Open a potion chest and confirm the large result stays on the painting.
4. Combine fragments in Inventory; verify dialog remains available and new art shows.
   Try an invalid combination; check the visible feedback. Select and use on scene.
5. Win a battle: verify prior gil, reward and count-up to actual total, XP and AP.
   Repeat with animations off and reload before continuing.
6. Verify discovered clues in Inventory, Journal and Map; castle is not a route.
7. Make a disposable save copy. Delete only the copy using Manage saves, and
   confirm the original remains. Run Django tests for ownership/stale revision.
8. Check the original Round Room and minigame actions without the removed fallback.
