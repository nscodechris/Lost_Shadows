"""Rendered contracts for the new chapter story (run with Django)."""
from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.test import TestCase
from django.urls import reverse
from engine.rules import create_adventure
from engine import puzzles, world
from .models import Adventure

class StoryScreens421(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command("seed_game", verbosity=0)
        cls.user=get_user_model().objects.create_user(username="story421",password="test-story-421")
    def setUp(self):
        self.client.force_login(self.user)
    def scene(self,name,flags=None):
        state=puzzles.enable(create_adventure())
        state["chapter_route"]=421
        world.move(state,name)
        state.setdefault("story_flags",{}).update(flags or {})
        self.save=Adventure.objects.create(owner=self.user,name=name,state=state)
        return self.client.get(reverse("play",args=[self.save.pk]))
    def test_refuge_dialogue_and_objects(self):
        response=self.scene("mountain_refuge",{"iron_gloves":True})
        self.assertContains(response,"story-conversation-line")
        self.assertContains(response,'value="story:talk:past"')
        self.assertContains(response,'data-puzzle-target="lantern_box"')
        self.assertContains(response,'data-puzzle-target="lens_shelf"')
        response=self.client.post(reverse("game_action",args=[self.save.pk]),{"revision":self.save.revision,"action":"story:talk:past"},follow=True)
        self.assertContains(response,"I measured the old road")
    def test_physical_gate_has_no_rune_action(self):
        response=self.scene("forest_gate",{"snow_trial":True})
        self.assertContains(response,'data-puzzle-target="gate_socket"')
        self.assertNotContains(response,'value="chapter1:rune:')
    def test_mountain_refuge_access(self):
        response=self.scene("mountains",{"iron_gloves":True})
        self.assertContains(response,'value="story:visit:mountain_refuge"')
