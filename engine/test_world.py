import copy
import random
import unittest
from engine.rules import act,create_adventure
from engine.world import current_scene,options,SCENES
from engine.test_rules import FixedRandom
from game.catalogue import records

class WorldTests(unittest.TestCase):
    def setUp(self):
        self.s=create_adventure();self.c={(c,k):d['values'] for c,k,d in records()};self.r=FixedRandom()
    def do(self,*actions):
        for a in actions: act(self.s,a,self.c,self.r)
    def scene(self,name): self.assertEqual(current_scene(self.s),name)
    def test_old_town_save(self):
        self.s.update(phase='town',location='Abreheim',gil=123); before=copy.deepcopy(self.s)
        self.scene('town'); self.assertEqual(len(options(self.s)),7); self.assertEqual(self.s,before)
        self.do('go:item_shop','buy:potion');self.assertEqual(self.s['gil'],73)
    def test_store_gating(self):
        self.do('town'); before=copy.deepcopy(self.s)
        with self.assertRaises(ValueError): self.do('buy:potion')
        self.assertEqual(self.s,before)
        self.do('go:item_shop','buy:potion','back_town','go:weapon_shop','back_town','go:materia_shop');self.scene('materia_shop');self.assertEqual(self.s['gil'],150)
    def test_inn_and_library(self):
        self.do('town','go:inn','go:library');self.assertNotIn('talk:white',dict(options(self.s)))
        with self.assertRaises(ValueError): self.do('talk:white')
        self.do('go:inn','go:reception','sleep:small');self.scene('sleeping');self.do('wake_up');self.scene('room');self.assertEqual(self.s['gil'],100)
        self.do('search:drawer','search:drawer','search:closet','search:closet');self.assertEqual(self.s['gil'],200);self.assertEqual(self.s['inventory']['potion'],7)
        self.do('go:inn');self.assertNotIn('go:room',dict(options(self.s)))
        with self.assertRaises(ValueError):self.do('go:room')
        self.do('go:library','talk:white'); self.assertTrue(self.s['story_flags']['statue_hint']); self.assertIn('arm of the statue',self.s['dialogue'])
    def test_library_absence(self):
        class R(FixedRandom):
            def randint(self,a,b):return a
        self.r=R(); self.do('town','go:inn','go:library'); self.assertNotIn('talk:white',dict(options(self.s)))
        with self.assertRaises(ValueError):self.do('talk:white')
    def test_room_prices_and_recovery(self):
        self.do('town','go:inn','go:reception');before=copy.deepcopy(self.s)
        with self.assertRaises(ValueError):self.do('sleep:grand')
        self.assertEqual(self.s,before)
        self.s['party'][0].update(hp=1,mp=0,poison_turns=2);self.do('sleep:small');self.assertEqual(self.s['party'][0]['hp'],14);self.assertEqual(self.s['party'][0]['poison_turns'],0)
    def test_chest_cycle(self):
        self.do('explore','open_chest');self.assertEqual(self.s['gil'],600)
        self.do('explore','open_chest');self.assertEqual(self.s['phase'],'battle');self.do('magic','resume');self.scene('crossing')
        potion_count=self.s['inventory']['potion'];self.do('explore','open_chest');self.assertEqual(self.s['inventory']['potion'],potion_count+2)
        for n in (4,5):
            self.do('explore','open_chest');self.assertEqual(self.s['phase'],'battle');self.do('escape','resume')
        self.do('explore','open_chest');self.assertEqual(self.s['dialogue'],'Nothing inside.');self.do('explore','leave_chest');self.assertEqual(self.s['story_flags']['chest_count'],1)
    def test_rumor_and_forest(self):
        self.do('town','go:umbrella','rumor:yes','back_town','go:alley','go:green_hat','rumor:answer');self.assertEqual(self.s['story_flags']['rumor'],'Tall trees blooms in winter'); self.scene('town');self.do('crossing','go:forest');
        class ForestRandom(FixedRandom):
            def randint(self,a,b):return b
        self.r=ForestRandom();self.do('forest:rumor');self.assertEqual(self.s['gil'],260)
        for _ in range(10): self.do('forest:rumor')
        self.assertEqual(self.s['story_flags']['forest_visits'],6)
    def test_round_room(self):
        self.do('town','go:alley','go:wall','say:flag','go:round_room','inspect:flag');f=self.s['story_flags'];self.assertIn(f['rectangle_code'],self.s['dialogue']);self.do('rectangle:'+f['rectangle_code'],'rectangle:'+f['rectangle_code'],'triangle:'+f['triangle_code']);self.assertEqual(self.s['gil'],700);self.do('open:serpent');self.scene('alley')
        self.do('go:wall','say:wing','go:round_room','inspect:paper','burn:paper','move:arm','basement:left');self.scene('tic_tac_toe');self.assertIn('tic-tac-toe',self.s['dialogue'])
    def test_round_room_battle_resume(self):
        self.do('town','go:alley','go:wall','say:wing','go:round_room','inspect:left_wing');self.assertEqual(self.s['phase'],'battle');self.do('magic','resume');self.scene('round_room')
    def test_species_and_fire_immunity(self):
        species=set()
        for i in range(100):
            s=create_adventure();act(s,'encounter',self.c,random.Random(i));species.add(s['enemy']['species'])
        self.assertEqual(species,{'Spider','Giant','Dragon','Snake','Lizard'})
        class Dragon(FixedRandom):
            def choice(self,seq):return next((r for r in seq if isinstance(r,list) and r[1]=='Dragon'),seq[0])
        self.r=Dragon();self.do('encounter');hp=self.s['enemy']['hp'];self.do('magic');self.assertEqual(self.s['enemy']['hp'],hp);self.assertEqual(self.s['party'][0]['mp'],5)
    def test_use_antidote_outside_battle(self):
        self.s['inventory']['antidote']=1; self.s['party'][1]['poison_turns']=2;self.do('use:1:antidote');self.assertEqual(self.s['party'][1]['poison_turns'],0);self.assertEqual(self.s['inventory']['antidote'],0)
        with self.assertRaises(ValueError):self.do('use:1:antidote')
    def test_no_free_recovery_for_living_party(self):
        self.do('town');before=copy.deepcopy(self.s)
        with self.assertRaises(ValueError):self.do('recover')
        self.assertEqual(before,self.s)
        for h in self.s['party']: h['hp']=0
        self.do('recover');self.scene('inn');self.assertTrue(all(h['hp']==14 for h in self.s['party']))
