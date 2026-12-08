# Lost Shadows — Cinematic Soundtrack add-on (v4.0.1)
Requires the installed v4.0.1 upgrade and its docs/soundtrack-v4.0.1.json.
Additive: no game files, existing MIDI candidates, saved games, .env, or artwork are modified.

Provider: ElevenLabs official /v1/music API; default music_v2_5.
Paid generation uses ELEVENLABS_API_KEY from the local .env. No OpenAI calls.
FFmpeg/ffprobe are used only for validation and loop preparation, not for musical synthesis.
Review your subscription, credits, and music rights before paid generation.

1. python scripts/soundtrack_cinematic.py plan
2. python scripts/soundtrack_cinematic.py generate --keys crossing town battle --limit 3
3. Repeat with --execute to authorize paid requests (one per missing raw cue).
4. python scripts/soundtrack_cinematic.py prepare --keys crossing town battle
5. Listen to .art_production/soundtrack-cinematic/candidates/*.mp3.
6. python scripts/soundtrack_cinematic.py import --keys crossing town battle --replace-generated
7. Restart game / reload browser and enable music.

--replace-generated backs up only matching generated MP3s; older private tracks remain intact.
--workers 1 (default), 2–4 optionally for parallel requests; provider quotas apply.
--retry-uncertain authorizes new paid attempts after checking previous billing.
No automatic paid retries. Original audio and request metadata are kept.
If raw or candidate audio is invalid, inspect and move the file before retrying.
To generate all missing tracks after approving the pilot: generate --limit 31 --workers 2 --execute.
Then prepare; listen to all candidates before import --all-approved --replace-generated.
Existing raw audio is never automatically regenerated.
Victory is prepared as a one-shot cue (no crossfade); existing game playback policy is unchanged.
Loop prep shortens a cue by about 0.7 seconds; musical and browser loop continuity require listening.
No provider request was performed during development; local dry run and FFmpeg fixture checks passed.
