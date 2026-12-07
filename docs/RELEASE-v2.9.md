# Lost Shadows v2.9.0 — partial art and UX release

Based on the installable v2.8.1 release, retaining original source, music, existing accounts and JSON/SQLite save schema. No database migration or combat balance change. Existing saves remain readable. This is not the complete requested cinematic artwork replacement.

## Artwork actually included
- New dedicated 1672×941 AI-generated materia-shop interior, Mystica portrait extracted from that same image; the library image is no longer used for this shop.
- Restored correct Ophelia portrait/interior from v2.8.0, not the incorrect Lisa/shop picture from v2.8.1. It is a vertical interim illustration, not a finished wide interior.
- New lizard sprite extracted from a newly generated scene, with manually masked transparency at native 498×346 pixels. Edge cleanup remains; randomized names share species artwork. No enlarged thumbnail is claimed to be high-resolution.
- Chest discovery vignette uses a small chest extracted from the newly generated materia artwork; it is not a new dedicated landscape. The chest stays within the scene's existing geography.
- Crossing battle terrain uses existing eye-level AI scenery rather than the aerial regional map, without baked-in opponents. The scene and battle registries are explicit and complete.
- Item icons are distinct hand-edited/drawn interim icons, not new AI renders. Removed baked-in ring label.
- Existing approved town and map retained; no map stretching. CSS scales scenery without distortion and retains the native size of low-resolution dragon art.
- Dedicated cinematic full-room artwork for Ophelia, Lisa, the inn bedroom, the Round Room, basement, cave, forest, mountains, snow, and separate giant/dragon and all other monster variants remains incomplete. The image generator repeatedly returned complete UI composites rather than standalone assets. No full UI composite is used as a game screen.

## Code and gameplay
- Inventory recipient selection and explicit confirmation/cancel; persistent audio and reopened inventory after action; correct HP/MP delta feedback. Existing battle commands still use the active hero (battle item targeting is not changed).
- Removed redundant top-level Materia button; equipment and magic remain in character sheets.
- Collapsible original prologue text and chapter-one journal groups, expand/collapse all. The original 40-entry recent log limit still applies; this is not a new permanent chapter history.
- Save panel lists owned slots, location, chapter, gil, victories, timestamp, load, create copy, and explicit confirmed overwrite of another owned slot with revision protection. Current slot is automatically saved. Overwrite preserves the target slot's name and increments its revision.
- Scene feedback and layout, catalogue centered, non-distorted map, enemy art separate from labels. Fixed map focus-induced layout shift.

## Validation
64 standalone Python tests passed; original 12 navigation and 12 panel browser fixture checks passed; three new browser fixture scenarios passed. Browser fixtures use mocked HTTP, not live Django. Full Django suite included but cannot be run in the build environment (Django absent and package installation unavailable). Run installer on ASUS and opt-in live browser acceptance. Artwork fidelity requires human playtesting; do not treat asset-existence tests as visual acceptance.

## Install
Stop Django. From existing feature branch run:
`ZIP=/mnt/c/Users/chris/Downloads/Lost_Shadows_Reborn_v2.9.0.zip`
`bash <(unzip -p "$ZIP" scripts/run-v2.9.sh) "$ZIP"`

Installer verifies checksums, refuses unexpected edits, backs up current SQLite database and replaced files, migrates, seeds idempotently, runs tests, collects static, starts localhost:8008. Original soundtrack remains private; no music files should be committed to Git.
