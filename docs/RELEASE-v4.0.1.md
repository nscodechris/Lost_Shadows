# v4.0.1 Stability & Soundtrack
Restores chest/lock/catalogue action labels and the discovered clues section in the lock dialog. Updates only the two obsolete map/town test expectations, using the installed artwork's existence to choose the expected filename. Original state/reward assertions are unchanged.
Music is optional: OpenAI creates a structured original note score, not audio. Local FluidSynth + a General MIDI SoundFont and FFmpeg render MIDI to MP3; listen before import. Existing private tracks remain as fallback. No generation or API calls during gameplay or installation. Generated cues share a separate private folder.
The 31 cues are proposed musical direction; dialogue variants share location music. MP3 looping is approximate, not sample-perfect.
Verification: 6 new standalone unit tests, Python compilation and generation dry run. No live OpenAI requests, audio rendering or full Django suite here.
