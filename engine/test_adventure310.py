import unittest
from engine import puzzles, world
from engine.rules import act, create_adventure
from engine.test_rules import FixedRandom
from game.catalogue import records

class AdventureEditionTests(unittest.TestCase):
    def setUp(self):
        self.s=puzzles.enable(create_adventure())
        self.c={(c,k):d['values'] for c,k,d in records()}
        self.r=FixedRandom()
    def do(self,*actions):
        for a in actions:act(self.s,a,self.c,self.r)
    def test_multi_location_cache_and_no_duplicate_reward(self):
        world.move(self.s,'room')
        self.do('puzzle:inspect:traveller_chest','puzzle:inspect:traveller_chest','go:inn','go:library','puzzle:inspect:desk','puzzle:inspect:folio','go:inn','back_town','crossing','puzzle:inspect:banner','puzzle:use:cloth:banner','puzzle:use:cloth:banner')
        self.assertCountEqual(puzzles.bag(self.s),['cloth','brass_disc','banner_rubbing'])
        self.do('puzzle:combine:brass_disc:banner_rubbing')
        self.assertIn('aligned_seal',puzzles.bag(self.s))
        self.do('town','go:alley','puzzle:inspect:wall_emblem','go:wall','say:flag','go:round_room','puzzle:inspect:statue')
        gil=self.s['gil']
        self.do('puzzle:use:aligned_seal:plinth','puzzle:use:aligned_seal:plinth')
        self.assertEqual(self.s['gil'],gil+150)
        self.assertTrue(puzzles.data(self.s)['travellers_cache'])
    def test_global_combine_and_invalid_attempt_preserve_objects(self):
        world.move(self.s,'town')
        self.s['puzzle_data']={'items':['cloth','brass_disc','banner_rubbing'],'seen':{},'clues':{}}
        self.do('puzzle:combine:cloth:brass_disc')
        self.assertEqual(puzzles.bag(self.s),['cloth','brass_disc','banner_rubbing'])
        self.do('puzzle:combine:banner_rubbing:brass_disc')
        self.assertCountEqual(puzzles.bag(self.s),['cloth','aligned_seal'])
