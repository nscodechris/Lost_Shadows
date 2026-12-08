from django.test import TestCase
from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.urls import reverse
from engine import world, puzzles, balance
from engine.rules import create_adventure, hero_stats, start_battle
from engine.test_rules import FixedRandom
from game.models import Adventure
from game.catalogue import records

class BalancePresentation403(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command('seed_game',verbosity=0)
        cls.user=get_user_model().objects.create_user(username='balance403',password='test-only')
    def setUp(self):
        self.client.force_login(self.user)
    def test_learned_ranks_and_costs_match_server(self):
        s=puzzles.enable(create_adventure())
        for h in s['party']:
            h.update(hero_stats(6),level=6,materia={'fire':1500})
            h.update(hp=h['max_hp'],mp=h['max_mp'])
        c={(a,b):d['values'] for a,b,d in records()}
        start_battle(s,c,FixedRandom())
        a=Adventure.objects.create(owner=self.user,name='Balanced battle',state=s)
        response=self.client.get(reverse('play',args=[a.pk]))
        for rank,cost in [('fire',4),('fire2',22),('fire3',52)]:
            self.assertContains(response,'value="magic:cast:'+rank+'"')
            self.assertContains(response,rank.title()+' · '+str(balance.mana_cost(s['party'][0],rank,cost))+' MP')
        self.client.post(reverse('game_action',args=[a.pk]),{'revision':a.revision,'action':'magic:cast:fire'})
        a.refresh_from_db()
        self.assertEqual(a.state['party'][0]['mp'],s['party'][0]['mp']-balance.mana_cost(s['party'][0],'fire',4))
    def test_dialogue_and_exit_markup(self):
        s=puzzles.enable(create_adventure())
        world.move(s,'reception')
        a=Adventure.objects.create(owner=self.user,name='Inn',state=s)
        response=self.client.get(reverse('play',args=[a.pk]))
        self.assertContains(response,'data-toggle-scene-dialogue')
        self.assertContains(response,'id="scene-dialogue-content"')
        self.assertContains(response,'class="scene-exit-rail"')
        self.assertContains(response,'Back to the lobby')
