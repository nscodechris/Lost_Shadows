"""Rendered contracts and committed-action feedback; run on the full Django app."""
from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.test import TestCase
from django.urls import reverse
from engine import puzzles, world
from engine.rules import create_adventure
from .models import Adventure


class ExperienceWeb413(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command("seed_game", verbosity=0)
        cls.user = get_user_model().objects.create_user(username="experience413", password="Local-Experience-413")

    def setUp(self):
        self.client.force_login(self.user)

    def save(self, scene, items=()):
        state = puzzles.enable(create_adventure())
        world.move(state, scene)
        state.setdefault("story_flags", {})
        state["puzzle_data"] = {"items": list(items), "seen": {}, "clues": {}}
        return Adventure.objects.create(owner=self.user, name=scene, state=state)

    def submit(self, save, action):
        save.refresh_from_db()
        return self.client.post(reverse("game_action", args=[save.pk]), {"revision":save.revision,"action":action})

    def test_mobile_shell_and_settings(self):
        save = self.save("room")
        response = self.client.get(reverse("play", args=[save.pk]))
        for marker in ("manifest.webmanifest", "apple-mobile-web-app-capable", "game/experience.js",
                       'data-game-pref="motion"', 'data-game-pref="effects"', 'data-game-pref="ambience"',
                       'data-game-pref="effectsVolume"', 'data-game-pref="ambienceVolume"', "Inspect complete painting"):
            self.assertContains(response, marker)
        self.assertNotContains(response, 'class="mobile-only mobile-frame-icon"')
        self.assertContains(response, 'id="audio-toggle"', count=1)

    def test_discovery_feedback_is_one_shot(self):
        save = self.save("room")
        self.submit(save, "puzzle:inspect:traveller_chest")
        response = self.client.get(reverse("play", args=[save.pk]))
        cue = response.context["feedback"]["interaction"]
        self.assertEqual(cue["kind"], "pickup")
        self.assertContains(response, "data-reward-pouch")
        save.refresh_from_db()
        self.assertIn("brass_disc", puzzles.bag(save.state))
        response = self.client.get(reverse("play", args=[save.pk]))
        self.assertIsNone(response.context["feedback"])

    def test_neutral_attempt_and_committed_door(self):
        save = self.save("round_room", ["serpent_key"])
        self.submit(save, "puzzle:use:serpent_key:chandelier")
        response = self.client.get(reverse("play", args=[save.pk]))
        self.assertEqual(response.context["feedback"]["interaction"]["kind"], "no-change")
        self.submit(save, "puzzle:use:serpent_key:door")
        response = self.client.get(reverse("play", args=[save.pk]))
        self.assertEqual(response.context["feedback"]["interaction"]["kind"], "mechanism")
        self.assertTrue(response.context["feedback"]["interaction"]["moved"])
        save.refresh_from_db()
        self.assertEqual(world.current_scene(save.state), "alley")

    def test_stale_action_does_not_create_new_effect(self):
        save = self.save("room")
        self.submit(save, "puzzle:inspect:traveller_chest")
        self.client.get(reverse("play", args=[save.pk]))
        self.client.post(reverse("game_action", args=[save.pk]), {"revision":0, "action":"puzzle:inspect:traveller_chest"})
        response = self.client.get(reverse("play", args=[save.pk]))
        self.assertIsNone(response.context["feedback"])

    def test_bundled_audio_assets_present(self):
        import wave
        from django.contrib.staticfiles import finders
        names = ("select", "wheel", "pickup", "mechanism", "no-change", "door",
                 "footsteps", "attack", "magic", "chest", "ambient-wind",
                 "ambient-forest", "ambient-room", "ambient-fire", "ambient-cave")
        for name in names:
            path = finders.find("game/sfx/" + name + ".wav")
            self.assertTrue(path, name)
            with wave.open(path, "rb") as audio:
                self.assertEqual(audio.getnchannels(), 1)
                self.assertGreater(audio.getnframes(), 0)
        self.assertTrue(finders.find("game/manifest.webmanifest"))
        self.assertTrue(finders.find("game/app-icon-192.png"))
