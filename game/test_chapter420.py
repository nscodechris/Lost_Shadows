"""Rendered contracts; execute with the complete Django project."""
from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.test import TestCase
from django.urls import reverse
from engine import world, puzzles
from engine.rules import create_adventure
from .models import Adventure

class ChapterWeb420(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command('seed_game',verbosity=0)
        cls.user=get_user_model().objects.create_user(username='chapter420',password='Chapter-test-420')
    def scene(self,scene,flags=None):
        self.client.force_login(self.user)
        s=puzzles.enable(create_adventure())
        world.move(s,scene);s.setdefault('story_flags',{}).update(flags or {})
        a=Adventure.objects.create(owner=self.user,name=scene,state=s)
        return a,self.client.get(reverse('play',args=[a.pk]))
    def test_wallet_and_sliders(self):
        _,response=self.scene('crossing')
        for marker in ('mobile-wallet','data-game-pref="effectsVolume"','data-game-pref="ambienceVolume"','settings-audio-slot'):
            self.assertContains(response,marker)
        self.assertContains(response,'id="audio-toggle"',count=1)
    def test_rune_controls_separate_from_dialogue(self):
        _,response=self.scene('tree_door')
        self.assertContains(response,'trial-controls')
        self.assertContains(response,'data-rune="root"')
        self.assertEqual(response.context['chapter_trial']['status'],'Examine the inscription.')
    def test_chapter_completion_acknowledgement(self):
        a,response=self.scene('castle_approach',{'chapter_one_complete':True})
        self.assertContains(response,'data-chapter-ending')
        self.client.post(reverse('game_action',args=[a.pk]),{'revision':a.revision,'action':'chapter1:finish'})
        a.refresh_from_db()
        self.assertTrue(a.state['story_flags']['ending_seen'])
        self.assertNotContains(self.client.get(reverse('play',args=[a.pk])),'data-chapter-ending')
