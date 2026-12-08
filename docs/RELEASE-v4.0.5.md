# v4.0.5 — Composition-safe battle artwork

The 4.0.4 fill-first battle rule could crop enemy heads or feet on wide stages.
All three battle artwork preferences now preserve the complete painting with
object-fit: contain. On desktop (>=1000px wide, >=601px high), non-immersive
battle modes give the painting both content rows, move enemy targets into
the command rail, and size the art column from the image's natural aspect
ratio and the actual available height. Commands use two columns when room
permits. The existing backdrop fills any unavoidable residual area.

Phone layouts keep their existing controls and no longer crop the painting.
Small landscape screens can still have blurred margins due to limited height.
Exploration retains the 4.0.4 Fill scene / Full painting choice; Fill scene
intentionally crops where aspect ratios differ. No assets, game rules,
soundtrack, save state or inventory sizing are changed.

Validation: 18 battle fixture cases across six viewports and multiple aspect
ratios and enemy counts, all three battle artwork preferences; 24 previous
viewport fixtures, 14 dialogue fixtures, 8 artwork/pouch viewport checks.
Fixtures are not live Django or physical phone acceptance tests.
