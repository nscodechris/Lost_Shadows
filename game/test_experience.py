"""Django integration coverage for the v3 presentation and object puzzles."""
from unittest.mock import patch
from django.test import TestCase
from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.urls import reverse
from engine import puzzles, world
from engine.rules import act, create_adventure
from engine.test_rules import FixedRandom
from game.models import Adventure
from game.views import get_catalogue

class ExperienceWebTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command('seed_game',verbosity=0)
        cls.user=get_user_model().objects.create_user(username='experience-test',password='not-used-in-test')
    def setUp(self):
        self.a=Adventure.objects.create(owner=self.user,name='Experience',state=create_adventure())
        self.client.force_login(self.user)
        self.play=reverse('play',args=[self.a.pk]);self.action=reverse('game_action',args=[self.a.pk])
    def do(self,action,**fields):
        self.a.refresh_from_db()
        with patch('game.views.act',side_effect=lambda s,a,c:act(s,a,c,FixedRandom())):
            response=self.client.post(self.action,{'revision':self.a.revision,'action':action,**fields},follow=True)
        self.a.refresh_from_db();self.assertEqual(response.status_code,200);return response
    def test_combat_events_once_with_authoritative_revision(self):
        response=self.do('encounter');self.assertTrue(response.context['feedback']['encounter']);self.assertContains(response,'data-active-hero="Cloud"');self.assertContains(response,'battle-backdrop')
        hp=self.a.state['enemy']['hp'];response=self.do('attack');feedback=response.context['feedback'];self.assertEqual(feedback['revision'],self.a.revision);self.assertEqual(feedback['events'][1]['amount'],hp-self.a.state['enemy']['hp']);self.assertContains(response,'data-active-hero="Elena"');self.assertContains(response,'action-feedback-data')
        before=self.a.state.copy();self.assertIsNone(self.client.get(self.play).context['feedback']);self.a.refresh_from_db();self.assertEqual(self.a.state,before)
    def test_target_is_not_a_turn_and_stale_post_cannot_repeat(self):
        self.do('encounter');before=self.a.revision;response=self.do('target:0');self.assertIsNone(response.context['feedback']);self.assertEqual(self.a.state['turn'],0);self.client.post(self.action,{'revision':before,'action':'attack'});self.a.refresh_from_db();self.assertEqual(self.a.revision,before+1)
    def test_hotspots_puzzle_fields_and_hidden_clues(self):
        for action in ('town','go:inn','go:library','puzzle:inspect:desk','go:inn','back_town','go:alley','go:wall','say:flag','go:round_room'):
            response=self.do(action)
        self.assertContains(response,'puzzle-hotspot');self.assertNotContains(response,'value="burn:paper"');self.assertNotContains(response,'id="puzzle-panel"');self.assertNotIn(self.a.state['story_flags']['rectangle_code'],str(response.context['puzzle']['clues']))
        self.do('puzzle:inspect:table');self.do('puzzle:inspect:paintings');response=self.do('puzzle_use',puzzle_item='cloth',puzzle_target='flag');self.assertContains(response,'id="puzzle-panel"');self.assertContains(response,self.a.state['story_flags']['rectangle_code']);self.assertContains(response,'Discovered puzzle clues')
        self.do('rectangle_code',rectangle_code=self.a.state['story_flags']['rectangle_code']);self.do('triangle_code',triangle_code=self.a.state['story_flags']['triangle_code']);self.do('puzzle_combine',combine_first='rectangle_half',combine_second='triangle_half');self.assertIn('serpent_key',puzzles.bag(self.a.state))
    def test_old_save_get_is_read_only_and_migrates_on_action(self):
        state=create_adventure();world.move(state,'round_room');state['story_flags']={'rectangle_opened':True,'rectangle_code':'1234','triangle_code':'5678','burned_paper':True};self.a.state=state;self.a.save(update_fields=['state']);response=self.client.get(self.play);self.assertContains(response,'Serpent fragment');self.a.refresh_from_db();self.assertNotIn('puzzle_version',self.a.state);self.do('puzzle:operate:plinth');self.assertEqual(self.a.state['scene'],'basement');self.assertIn('rectangle_half',puzzles.bag(self.a.state))
    def test_no_forged_objects_or_invalid_code_fields(self):
        state=puzzles.enable(create_adventure());world.move(state,'round_room');state['story_flags']={'rectangle_code':'1234','triangle_code':'5678'};self.a.state=state;self.a.save(update_fields=['state']);self.do('puzzle_use',puzzle_item='serpent_key',puzzle_target='plinth');self.assertEqual(self.a.revision,0);self.do('rectangle_code',rectangle_code='12x4');self.assertEqual(self.a.revision,0)
