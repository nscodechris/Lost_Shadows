# Lost Shadows Reborn v4.1.3 — Immersive Interaction

Baseline: installed v4.1.2 Mobile Screen Experience, with the working home-server
deployment. No database migrations or game balance changes.

## Mobile presentation
- Landscape automatically fills the available exploration stage. The optional
  complete-composition inspection is in Menu and resets on the next location.
  Portrait preserves the complete composition instead of extreme cropping.
- Existing hotspot coordinate mapping and edge indicators remain active.
  Paintings keep their aspect ratio; full-bleed framing may crop scenery.
- Respect device safe areas; no attempt to hide the operating system UI by force.
- Standalone web-app manifest and home-screen icon; iOS still requires adding the
  web app to the Home Screen, and OS/browser chrome is platform-controlled.
  No service worker, offline promise, or native App Store package.
- Full-screen map retains all destinations. Journey is separated from the
  castle label; location information is a compact contextual dialog.
- Shared vector iconography for main mobile menu and combat commands, and
  distinct icons for Chapter I runes. Menus keep the same existing form actions.

## Interactive mechanisms
- Swipe number wheels or tap arrows; tap the lock artwork to examine its detail.
- Optional keyboard entry preserves the original server form fields.
- Never submit on a swipe. Open only when the player presses the existing
  submit button. Incorrect combinations still have original consequences.
- Existing pointer-based item drag/drop, tap-to-use, combining, battle targets,
  rewards, inventory, account export/deletion and saved games remain intact.

## Confirmed feedback
- An optional interaction cue is added to the existing one-shot server feedback,
  only after the revision-checked database write succeeds.
- Cue metadata does not include puzzle answers. A wrong/no-op attempt uses
  neutral feedback; newly acquired items use pickup feedback.
- For successful mechanisms: object pulse/snap, short pre-transition and
  arrival fade where applicable. These are presentation animations over the
  existing paintings, not fully animated door or character sprites.
- Item discovery cards animate in; dismissing a collected pouch-item reward
  animates its artwork toward the pouch without collecting it a second time.
- Rune progress feedback derives from the actual stored progression flags.
- Motion can be disabled independently; reduced-motion preference is respected.

## Audio
- 15 original procedural mono PCM WAV assets (22,050 Hz), approx. 1.99 MB
  uncompressed. Five periodic ambience beds (wind, forest, interior, hearth,
  cave) and ten short effects (selection, wheel, pickup, mechanism, neutral
  attempt, door, footsteps, attack, magic, chest).
- These are synthesized sound-design textures, not field recordings or
  generated orchestral music. Sound quality still requires listening tests.
- Web Audio unlocks on a trusted input. Effects and ambience have independent
  enable toggles, shared effects level, and pause/stop when the page is hidden.
- Existing 31 authenticated soundtrack recordings and music playback remain
  separate. No OpenAI/ElevenLabs keys, requests, or new paid assets.
- .dockerignore whitelists only game/static/game/sfx/*.wav, keeping all other
  private audio excluded. Asset preflight checks WAV headers, and Django tests
  check that the assets are available inside the built image.

## Tests
Run on ASUS:
```
python manage.py check
python manage.py test game engine
node scripts/test_presentation.js
node scripts/test_audio402.js
python scripts/test_experience413.py
python scripts/test_mobile412.py
python scripts/test_touch411.py
python scripts/test_mobile410.py
python scripts/test_viewport402.py
python scripts/test_dialogue403.py
python scripts/test_artwork404.py
python scripts/test_battle_art405.py
python manage.py test scripts.test_live_viewport402 scripts.test_live_mobile410
```
Verification in the source-only build environment: 19 targeted engine tests
(including seven new confirmed-interaction tests), 15 new Chromium fixture
checks, 137 previous browser fixture checks, both existing JS test scripts.
The new browser tests use the actual bundled WAV bytes through a fixture
fetch adapter and real WebAudio decoding and playback calls. No live server
HTTP is exercised in these checks. Django and the complete current artwork
library were not available in this environment; run rendered integration tests
on ASUS and the Azure preflight before production deployment. Physical Safari
and subjective audio quality are not verified.

## Deployment
Same Azure feature branch and preflight/deploy approval workflow. No
Tailscale, Docker Compose, production env or database changes. The existing
server soundtrack directory stays untouched. Commit the new static WAV files
explicitly even if a local Git ignore rule excludes them.

References:
- https://webkit.org/blog/13878/ (standalone Home Screen web apps)
- https://developer.mozilla.org/en-US/docs/Web/Media/Guides/Autoplay
- https://developer.apple.com/design/human-interface-guidelines/designing-for-games
