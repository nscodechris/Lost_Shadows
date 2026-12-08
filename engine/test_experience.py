import copy
import unittest
from engine.rules import act, create_adventure
from engine.test_rules import FixedRandom
from engine import presentation, puzzles, world
from game.catalogue import records

class ExperienceTests(unittest.TestCase):
    def setUp(self):
        self.s=puzzles.enable(create_adventure());self.c={(c,k):d['values'] for c,k,d in records()};self.r=FixedRandom()
    def do(self,*actions):
        for action in actions:act(self.s,action,self.c,self.r)
    def capture(self,action):
        with presentation.capture() as events:self.do(action)
        return events
    def room(self,cloth=False):
        self.do('town')
        if cloth:self.do('go:inn','go:library','puzzle:inspect:desk','go:inn','back_town')
        self.do('go:alley','go:wall','say:flag','go:round_room')
    def test_confirmed_hit_reports_actual_target_and_damage(self):
        self.do('encounter');enemy=self.s['enemy']['name'];hp=self.s['enemy']['hp'];events=self.capture('attack')
        self.assertEqual(events[0]['kind'],'hero_turn');self.assertEqual(events[0]['actor'],'Cloud')
        event=events[1];self.assertEqual(event['kind'],'hit');self.assertEqual(event['target'],enemy);self.assertEqual(event['amount'],hp-self.s['enemy']['hp']);self.assertEqual(event['index'],0);self.assertEqual(self.s['turn'],1)
    def test_spell_kill_reports_clamped_damage_then_victory(self):
        self.do('encounter');self.s['enemy']['hp']=1
        events=self.capture('magic');self.assertEqual([e['kind'] for e in events],['hero_turn','magic','defeated','victory']);self.assertEqual(events[1]['amount'],1);self.assertIn('Fire',events[1]['text']);self.assertEqual(self.s['phase'],'victory')
    def test_miss_preserves_hp(self):
        self.do('encounter');hp=self.s['enemy']['hp']
        class Miss(FixedRandom):
            def randint(self,a,b):return a
        self.r=Miss();events=self.capture('attack');self.assertEqual(events[1]['kind'],'miss');self.assertEqual(self.s['enemy']['hp'],hp);self.assertIn(self.s['enemy']['name'],events[1]['text'])
    def test_enemy_round_and_poison_order(self):
        self.do('encounter');self.s['enemy']['status']='poison';self.do('defend');before=self.s['party'][0]['hp'];events=self.capture('defend');kinds=[e['kind'] for e in events]
        self.assertEqual(kinds[:4],['hero_turn','info','enemy_turn','enemy_hit']);self.assertTrue(any('is poisoned' in e['text'] for e in events));self.assertTrue(any('HP to poison' in e['text'] for e in events));self.assertEqual(sum(e.get('amount',0) for e in events),before-self.s['party'][0]['hp']);self.assertEqual(self.s['turn'],0)
    def test_target_selection_not_a_turn(self):
        self.do('encounter');self.assertEqual(self.capture('target:0'),[]);self.assertEqual(self.s['turn'],0)
    def test_recovery_reports_real_gain(self):
        self.do('encounter');self.s['party'][0]['hp']=13;events=self.capture('potion');self.assertEqual(events[1]['amount'],1);self.assertEqual(events[1]['resource'],'hp');self.assertEqual(events[1]['hp'],14)
    def test_full_round_room_object_chain(self):
        self.room(True);f=self.s['story_flags'];self.assertIn('cloth',puzzles.bag(self.s));self.assertNotIn('burn:paper',dict(world.options(self.s)))
        self.assertFalse(puzzles.context(self.s,'round_room')['boxes']);self.assertNotIn(f['rectangle_code'],str(puzzles.context(self.s,'round_room')))
        self.do('puzzle:inspect:table','puzzle:inspect:paintings','puzzle:inspect:flag','puzzle:use:cloth:flag','puzzle:inspect:left_wing','puzzle:inspect:right_wing')
        self.assertTrue(puzzles.context(self.s,'round_room')['boxes']);self.assertEqual(self.s['phase'],'explore');self.assertIn(f['rectangle_code'],str(puzzles.context(self.s,'round_room')['clues']))
        self.do('rectangle:'+f['rectangle_code'],'triangle:'+f['triangle_code']);self.assertEqual(self.s['gil'],700)
        self.do('rectangle:'+f['rectangle_code']);self.assertEqual(self.s['gil'],700)
        self.do('puzzle:combine:triangle_half:rectangle_half');self.assertIn('serpent_key',puzzles.bag(self.s));self.assertNotIn('rectangle_half',puzzles.bag(self.s))
        self.do('puzzle:inspect:statue','puzzle:inspect:hand','puzzle:use:note:chandelier','puzzle:use:serpent_key:plinth');self.assertEqual(world.current_scene(self.s),'basement');self.assertNotIn('note',puzzles.bag(self.s))
        self.do('basement:left');self.assertEqual(world.current_scene(self.s),'tic_tac_toe')
    def test_puzzle_rejects_unowned_item_and_hidden_object(self):
        self.room();before=copy.deepcopy(self.s)
        for action in ('puzzle:inspect:hand','puzzle:use:cloth:flag','burn:paper','move:arm','rectangle:1234'):
            with self.assertRaises(ValueError):self.do(action)
            self.assertEqual(self.s,before)
    def test_wrong_code_encounter_keeps_discovered_codes(self):
        self.room();self.do('puzzle:inspect:table');code=self.s['story_flags']['rectangle_code'];self.do('rectangle:0000');self.assertEqual(self.s['phase'],'battle');self.assertEqual(self.s['story_flags']['rectangle_code'],code);self.assertEqual(self.s['gil'],200)
        self.do('escape','resume');self.assertEqual(world.current_scene(self.s),'round_room');self.assertTrue(puzzles.context(self.s,'round_room')['boxes'])
    def test_old_save_migrates_fragments_and_unlocked_hatch(self):
        s=create_adventure();s['story_flags']={'rectangle_opened':True,'secret_words':True,'burned_paper':True,'rectangle_code':'1234','triangle_code':'5678'};world.move(s,'round_room');puzzles.enable(s);before=copy.deepcopy(s);puzzles.enable(s);self.assertEqual(s,before);self.assertEqual(puzzles.bag(s),['rectangle_half']);self.assertIn('puzzle:operate:plinth',dict(world.options(s)));act(s,'puzzle:operate:plinth',self.c,self.r);self.assertEqual(world.current_scene(s),'basement')
    def test_old_save_both_boxes_key_and_cave_objects(self):
        s=create_adventure();s['story_flags']={'rectangle_opened':True,'triangle_opened':True,'tree_key':True,'lion_rod':True};puzzles.enable(s);self.assertCountEqual(puzzles.bag(s),['serpent_key','tree_key','lion_rod'])
    def test_cave_objects_require_actual_tool(self):
        self.do('town','go:weapon_shop','puzzle:inspect:workbench','back_town','crossing','go:mountains');self.s['story_flags']['iron_gloves']=True;self.do('climb:start','climb:left','climb:branch');self.assertEqual(world.current_scene(self.s),'cave')
        with self.assertRaises(ValueError):self.do('cave:rod')
        self.do('puzzle:inspect:rope','puzzle:use:knife:rope','puzzle:inspect:skeleton');self.assertIn('lion_rod',puzzles.bag(self.s));self.assertIn('tree_key',puzzles.bag(self.s))
        self.do('puzzle:use:lion_rod:lion');self.assertEqual(world.current_scene(self.s),'lion_door');self.assertNotIn('lion_rod',puzzles.bag(self.s));self.assertTrue(self.s['story_flags']['lion_used'])
    def test_repeated_objects_do_not_duplicate(self):
        self.do('town','go:inn','go:library','puzzle:inspect:desk','puzzle:inspect:desk');self.assertEqual(puzzles.bag(self.s),['cloth'])
    def test_capture_is_request_local(self):
        self.do('encounter');with_events=self.capture('attack');self.do('defend');self.assertEqual([e['kind'] for e in with_events],['hero_turn','hit'])

if __name__=='__main__':unittest.main()
