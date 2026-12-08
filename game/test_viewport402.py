"""Live Django regressions for protected exits and track revision."""
from django.test import TestCase
from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.urls import reverse
from engine import world,puzzles
from engine.rules import create_adventure
from game.models import Adventure

class ProtectedExitTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command("seed_game",verbosity=0)
        cls.user=get_user_model().objects.create_user(username="viewport-test",password="test-only")
    def test_forest_exit_and_rumour_are_separate_and_legal(self):
        state=puzzles.enable(create_adventure())
        world.move(state,"forest")
        state.setdefault("story_flags", {})["rumor"]="Tall trees blooms in winter"
        a=Adventure.objects.create(owner=self.user,name="Forest",state=state)
        self.client.force_login(self.user)
        url=reverse("play",args=[a.pk])
        response=self.client.get(url)
        self.assertEqual(response.status_code,200)
        self.assertContains(response,'class="scene-exit-rail"')
        self.assertContains(response,'value="crossing" class="scene-exit"')
        self.assertContains(response,"Share the rumour")
        self.assertContains(response,'class="scene-art-plane"')
        self.assertContains(response,'class="scene-context"')
        self.assertContains(response,"/music/forest/?v=")
        self.client.post(reverse("game_action",args=[a.pk]),{"action":"crossing","revision":a.revision})
        a.refresh_from_db()
        self.assertEqual(a.state["scene"],"crossing")
