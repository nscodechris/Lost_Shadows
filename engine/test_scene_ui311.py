import unittest
from engine import puzzles, world
from engine.rules import create_adventure, xp_threshold
from game.scene_ui import context, victory
from copy import deepcopy

class SceneUI311Tests(unittest.TestCase):
    def test_hotspots_respect_legal_actions(self):
        s=puzzles.enable(create_adventure())
        world.move(s,'town')
        choices=world.options(s)
        points,rest=context('town','town',choices,puzzles.context(s,'town'))
        self.assertEqual({p['action'] for p in points}, {a for a,_ in choices})
        self.assertTrue(any(p['exit'] for p in points))
    def test_library_empty_and_occupied(self):
        s=puzzles.enable(create_adventure())
        world.move(s,'library')
        self.assertNotIn('talk:journal',dict(world.options(s)))
        self.assertIn('puzzle:inspect:folio',dict(world.options(s)))
        s.setdefault('story_flags',{}).update(slept_at_inn=True,white_present=True)
        self.assertIn('talk:journal',dict(world.options(s)))
        self.assertIn('talk:white',dict(world.options(s)))
    def test_victory_xp_crosses_level_boundary(self):
        old=create_adventure();old['party'][0]['xp']=xp_threshold(1)-2
        new=deepcopy(old);new['party'][0].update(level=2,xp=5,ap=3.5)
        new['gil']+=40;new['inventory']['potion']+=2
        report=victory(old,new)
        self.assertEqual(report['gil'],40)
        self.assertEqual(report['heroes'][0]['gained'],7)
        self.assertTrue(report['heroes'][0]['level_up'])
        self.assertEqual(report['heroes'][1]['gained'],0)
        self.assertEqual(report['loot'][0]['quantity'],2)
    def test_victory_has_no_navigation_until_resume(self):
        s=puzzles.enable(create_adventure());s['phase']='victory'
        points,rest=context('crossing','victory',world.options(s),puzzles.context(s,'crossing'))
        self.assertEqual(points,[])
        self.assertEqual(rest,[('resume','Continue exploring')])
