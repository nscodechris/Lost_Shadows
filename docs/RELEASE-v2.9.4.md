# v2.9.4 — Inn regression hotfix

- Restores the original v2.9.0 lobby/reception artwork; preserves the newer guest bedroom illustration. Lobby art is older and lower resolution, not newly generated.
- Keeps v2.9.3 wake-to-lobby behavior and explicit guest room entry. The engine regression now enters the guest room before opening drawers or closets, and verifies that room-only actions are rejected in the lobby.
- Extends Django tests to check the lobby and bedroom scene paths and actual image bytes.
- Corrects the clickable basement chest to submit trap:loot instead of open_chest. Adds a regression for the action.
- Keeps battle artwork and CSS unchanged. Known outstanding issue: the cave encounter has no dedicated composite pack; the artwork quality and full stylesheet consolidation are not addressed by this hotfix.
- No database schema changes.
