import copy
import random
import unittest
from engine.rules import act,create_adventure,hero_stats,weapon_damage,magic_damage,xp_threshold,enemy_stats
from game.catalogue import records

class FixedRandom:
    def randint(self,a,b): return 0 if (a,b)==(0,6) else b
    def choice(self,seq): return seq[0]
    def uniform(self,a,b): return a

class RulesTests(unittest.TestCase):
    def setUp(self):
        self.s=create_adventure(); self.c={(c,k):d['values'] for c,k,d in records()}; self.r=FixedRandom()
    def action(self,a): act(self.s,a,self.c,self.r)
    def test_legacy_initial_stats(self):
        h=self.s['party'][0]; self.assertEqual((h['max_hp'],h['max_mp'],h['strength'],h['attack']), (14,9,2.8,9)); self.assertEqual(weapon_damage(h,6),9); self.assertAlmostEqual(magic_damage(h,8),15.5); self.assertEqual(xp_threshold(1),51); self.assertEqual(enemy_stats(1)['max_hp'],13)
    def test_turn_and_victory(self):
        self.action('encounter'); self.action('attack'); self.assertEqual(self.s['turn'],1); self.action('attack'); self.assertEqual(self.s['phase'],'victory'); self.assertEqual(self.s['gil'],228); self.assertEqual(self.s['inventory']['silver_dust'],1); self.assertEqual(self.s['party'][0]['xp'],12)
    def test_fire(self):
        self.action('encounter'); self.action('magic'); self.assertEqual(self.s['party'][0]['mp'],5); self.assertEqual(self.s['phase'],'victory')
    def test_reject_invalid(self):
        s=copy.deepcopy(self.s)
        with self.assertRaises(ValueError): self.action('attack')
        self.assertEqual(s,self.s)
    def test_stock_isolated_and_purchase(self):
        other=create_adventure(); self.action('town'); self.action('go:item_shop'); self.action('buy:potion'); self.assertEqual(self.s['gil'],150); self.assertEqual(self.s['inventory']['potion'],4); self.assertEqual(self.s['shop_stock']['potion'],4); self.assertEqual(other['inventory']['potion'],3); self.assertEqual(other['shop_stock'],{})
    def test_rest(self):
        self.s['party'][0]['hp']=1; self.action('town'); self.action('go:inn'); self.action('go:reception'); self.action('sleep:small'); self.assertEqual(self.s['party'][0]['hp'],14); self.assertEqual(self.s['gil'],100)
    def test_potion_clamped(self):
        self.action('encounter'); self.s['party'][0]['hp']=12; self.action('potion'); self.assertEqual(self.s['party'][0]['hp'],14); self.assertEqual(self.s['inventory']['potion'],2)
    def test_defence_enemy_round(self):
        self.action('encounter'); self.action('defend'); self.action('defend'); self.assertEqual(self.s['turn'],0); self.assertEqual(self.s['party'][0]['hp'],13)
    def test_steal_once(self):
        self.action('encounter'); self.action('steal'); self.assertTrue(self.s['stolen']); self.assertEqual(self.s['inventory']['silver_dust'],1)
        with self.assertRaises(ValueError): self.action('steal')
    def test_escape(self):
        self.action('encounter'); self.action('escape'); self.assertEqual(self.s['phase'],'escaped'); self.action('encounter'); self.assertEqual(self.s['phase'],'battle')
    def test_level_up(self):
        self.s['party'][0]['xp']=xp_threshold(1)-1; self.action('encounter'); self.action('magic'); self.assertEqual(self.s['party'][0]['level'],2); self.assertGreater(self.s['party'][0]['max_hp'],14)
    def test_seed_unique_and_complete(self):
        rows=list(records()); self.assertEqual(len(rows),113); self.assertEqual(len(self.c),len(rows)); self.assertEqual(self.c[('magic','fire')][1:3],[8,4]); self.assertEqual(self.c[('weapon_powers','excalibur')][1:4],[9,5000,4])
    def test_random_simulation(self):
        for seed in range(50):
            s=create_adventure(); r=random.Random(seed); act(s,'encounter',self.c,r)
            for _ in range(100):
                if s['phase']!='battle': break
                act(s,'attack',self.c,r)
            self.assertIn(s['phase'],('victory','defeat')); self.assertTrue(all(0<=h['hp']<=h['max_hp'] for h in s['party']))

class PrologueTests(unittest.TestCase):
    def setUp(self):
        from engine.prologue import start_prologue
        self.s=start_prologue(create_adventure()); self.c={(c,k):d['values'] for c,k,d in records()}
    def action(self,a,roll=5):
        class R(FixedRandom):
            def randint(self,a,b): return 0 if (a,b)==(0,6) else min(b,max(a,roll))
        act(self.s,a,self.c,R())
    def test_mind_rewards_and_chapter(self):
        for roll,expected in [(1,600),(2,1200)]:
            self.setUp(); self.action('destiny:mind',roll); self.assertEqual(self.s['gil'],expected); self.assertEqual(self.s['phase'],'chapter_intro'); self.action('enter_chapter'); self.assertEqual(self.s['location'],'The Crossing'); self.assertEqual(self.s['phase'],'explore')
    def test_heart_all_five_outcomes(self):
        for roll in range(1,6):
            self.setUp(); self.action('destiny:heart',roll)
            if roll<=2: self.assertTrue(all(h['ring']=='the mark of the serpents' for h in self.s['party']))
            else: self.assertTrue(all(h['poison_turns']==2 for h in self.s['party']))
    def test_cannot_bypass_or_repeat_choice(self):
        for action in ('town','encounter','enter_chapter','destiny:unknown'):
            before=copy.deepcopy(self.s)
            with self.assertRaises(ValueError): self.action(action)
            self.assertEqual(self.s,before)
        self.action('destiny:mind',1); before=copy.deepcopy(self.s)
        with self.assertRaises(ValueError): self.action('destiny:heart',1)
        self.assertEqual(self.s,before); self.action('enter_chapter')
        with self.assertRaises(ValueError): self.action('destiny:mind',1)
    def test_poison_ticks_and_expires(self):
        self.action('destiny:heart',5);self.action('enter_chapter');self.action('encounter');self.action('defend');self.action('defend')
        self.assertTrue(all(h['poison_turns']==1 for h in self.s['party']))
        self.action('defend');self.action('defend');self.assertTrue(all(h['poison_turns']==0 for h in self.s['party']))
        self.assertTrue(any('loses 1 HP to poison' in x for x in self.s['log']))
    def test_antidote_and_rest(self):
        self.action('destiny:heart',5);self.action('enter_chapter');self.s['inventory']['antidote']=1;self.action('encounter');self.action('antidote');self.assertEqual(self.s['party'][0]['poison_turns'],0);self.assertEqual(self.s['inventory']['antidote'],0);self.action('escape',10);self.action('resume');self.action('town');self.action('go:inn');self.action('go:reception');self.action('sleep:small');self.assertTrue(all(h['poison_turns']==0 for h in self.s['party']))
    def test_ring_protection(self):
        self.action('destiny:heart',1);self.action('enter_chapter');self.action('encounter');self.s['party'][0]['poison_turns']=2;self.action('defend');self.action('defend');self.assertEqual(self.s['party'][0]['poison_turns'],0)
