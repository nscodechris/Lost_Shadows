# Lost Shadows Reborn v3.0.0 — Experience Edition candidate

## Battle presentation
- Exact existing battle illustrations, no cropped monsters or stretching. A dimmed copy of the painting fills the aspect-ratio margins.
- Persistent active-hero card and compact party HP/MP display next to the action menu.
- Server-confirmed turn/result events: hits, spell names, misses, resistance, damage, HP recovery, poison, paralysis, defeat, victory, and levelling.
- The previous battle image stays visible while the accepted action is presented. HP bars update during playback. After playback the authoritative saved state and corresponding artwork replace the old view.
- Skip sequence button and reduced-motion support. Target selection does not consume a turn. Native navigation remains supported; if JavaScript is unavailable the current turn and confirmed action results are readable.
- Existing combat formulas, random rolls and save action validation remain unchanged. The journal now retains up to 250 entries instead of 40. General exploration actions have dismissible feedback, and discovered puzzle clues are stored independently.

## Adventure objects
- Round Room now has five illustrated inspection hotspots and accessible equivalent buttons, inspection-gated details, a shared object pouch, two-object combination, contextual object use, and an independent clue notebook.
- The redesigned route requires exploring other locations and assembling objects, not a list of solution verbs. Existing box rewards and the original basement, tic-tac-toe and mountain progression remain.
- The cave uses inspectable objects and the shared use-object mechanism. A utility object from another location is needed to free the rod.
- Wrong lock codes can still trigger battle. The new route does not silently change discovered codes after a number of clicks. Original old-route code is retained for compatibility with completed Round Room saves.
- Partially solved old saves migrate on the next successful action: previously earned fragments/keys, note and awakened hatch access are preserved. A GET never writes the adventure. No database migration or reset is necessary.
- Other dialogue puzzles and the tic-tac-toe challenge are retained; further quest development can use this object framework. No new paid artwork requests.

## Release procedure
The update builder uses the exact locally committed cinematic baseline `dc663c868c7b5c0535124a66fc14f34a220a4016`. It constructs a temporary candidate tree using tracked managed project files, applies the supplied source diff, checks all 550 registered paintings and the installed scene/item resolution, runs regression checks in that tree, and creates a full hash-verified ZIP. It does not modify the active game checkout. The installer then validates the archive, backs up the existing database and changed source, and overlays only the managed files. Private music, saves, environment variables, candidate artwork and backups are not part of this package.

Playtest the turn timing, desktop/mobile layout, both redesigned object puzzles and old-save progression on the ASUS before calling this release stable. The complete generated paintings are not included in the small builder archive; they come from the already published local Git commit. The builder requires your existing local Python environment and music for the Django tests.
