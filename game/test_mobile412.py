"""Server-rendered mobile UI contract; no changes to game actions or saves."""
from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.test import TestCase
from django.urls import reverse
from engine.rules import create_adventure
from engine import puzzles, world
from .models import Adventure


class MobileScreens412(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command("seed_game", verbosity=0)
        cls.user = get_user_model().objects.create_user(
            username="mobile-screens", password="Mobile-test-412")

    def setUp(self):
        self.client.force_login(self.user)

    def scene(self, name, flags=None, seen=None):
        state = puzzles.enable(create_adventure())
        world.move(state, name)
        state.setdefault("story_flags", {}).update(flags or {})
        if seen:
            state.setdefault("puzzle_data", {"items": [], "seen": {}, "clues": {}})
            state["puzzle_data"].setdefault("seen", {})[name] = seen
        save = Adventure.objects.create(owner=self.user, name=name, state=state)
        return self.client.get(reverse("play", args=[save.pk]))

    def test_locked_mountains_explain_gate_without_unlocking_it(self):
        response = self.scene("mountains")
        self.assertContains(response, "There is no way to climb without Iron Gloves.")
        self.assertNotContains(response, 'value="climb:start"')
        self.assertContains(response, 'value="crossing"')
        self.assertContains(response, "scene-location-note")

    def test_mountains_with_gloves_expose_legal_climb(self):
        response = self.scene("mountains", {"iron_gloves": True})
        self.assertContains(response, "Your Iron Gloves grip the sharp rock.")
        self.assertContains(response, 'value="climb:start"')

    def test_full_map_settings_and_inventory_contracts(self):
        response = self.scene("crossing")
        for marker in ('data-map-details', 'data-inventory-tab="supplies"',
                       'data-inventory-tab="clues"', 'settings-audio-slot',
                       'data-mobile-framing', 'scene-info-panel'):
            self.assertContains(response, marker)
        self.assertContains(response, reverse("account_delete"))
        self.assertContains(response, 'id="audio-toggle"', count=1)

    def test_lockboxes_preserve_original_post_fields(self):
        response = self.scene("round_room", seen=["table"])
        for shape in ("rectangle", "triangle"):
            self.assertContains(response, f'data-box-tab="{shape}"')
            self.assertContains(response, f'data-box-shape="{shape}"')
            self.assertContains(response, f'name="{shape}_code"', count=1)
            self.assertContains(response, f'value="{shape}_code"', count=1)
