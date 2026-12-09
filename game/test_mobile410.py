from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.test import TestCase
from django.urls import reverse
from engine.rules import create_adventure
from engine import puzzles
from .models import Adventure

class MobileMarkup410(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command("seed_game", verbosity=0)
        cls.user = get_user_model().objects.create_user(username="mobile-markup",password="Mobile-password-410")
        cls.save = Adventure.objects.create(owner=cls.user, name="Mobile", state=puzzles.enable(create_adventure()))

    def setUp(self):
        self.client.force_login(self.user)

    def test_exploration_controls_and_account_link(self):
        r=self.client.get(reverse("play",args=[self.save.pk]))
        self.assertContains(r,"mobile-explore-dock")
        self.assertContains(r,'id="scene-pouch"',count=1)
        self.assertContains(r,'id="mobile-menu-panel"',count=1)
        self.assertContains(r,'id="audio-toggle"',count=1)
        self.assertContains(r,reverse("account_delete"))
        self.assertContains(r,"data-mobile-framing")
        self.assertContains(r,"data-puzzle-reveal")
        self.assertContains(r,"data-mobile-pouch")
        self.assertContains(r,"game/mobile.js")
        self.assertContains(r,"game/mobile.css")

    def test_battle_action_forms_remain_unique(self):
        self.client.post(reverse("game_action",args=[self.save.pk]),{"revision":0,"action":"encounter"})
        self.save.refresh_from_db()
        self.assertEqual(self.save.state["phase"],"battle")
        r=self.client.get(reverse("play",args=[self.save.pk]))
        for marker in ('id="mobile-magic-options"','id="mobile-item-options"','value="attack"','value="potion"','value="ether"','value="defend"','value="steal"','value="escape"','id="audio-toggle"'):
            self.assertContains(r,marker,count=1)
        self.assertContains(r,'data-combat-menu="magic"')
        self.assertContains(r,'data-combat-menu="items"')
        self.assertContains(r,"battle-terrain")
        self.assertNotContains(r,"mobile-explore-dock")
