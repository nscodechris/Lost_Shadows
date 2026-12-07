# Lost Shadows Reborn v2.9.3

## Focus
This release responds to feedback that battle monsters felt like separate stickers instead of part of the world, that the inn flow felt wrong, and that Mystica's catalogue needed more varied artwork.

## What changed
- Reworked battle presentation to use precomposed battle-scene artwork for all ordered 1-, 2-, and 3-enemy combinations in the supported battle environments:
  - The Crossing / chest encounters
  - Southern Snow encounters
  - Round Room / Basement encounters
- Kept enemy target buttons, but moved them into a slimmer cinematic overlay so the main battle image carries the scene.
- Added unique materia artwork mappings for spell families instead of reusing one generic image.
- Made treasure chests directly clickable in the scene art.
- Changed inn wake-up flow so the player returns to the inn lobby after sleeping.
- Added an optional "Visit your guest room" action from the inn after renting a room.
- Removed temporary generation helper assets from the runtime package.

## Notes
- The battle art pipeline is now deterministic and file-based. This makes future asset replacement easier if you want even higher-fidelity hand-picked or AI-regenerated scenes later.
- Existing saves remain compatible.
