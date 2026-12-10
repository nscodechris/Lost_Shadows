import copy, json, unittest
from engine import world,puzzles,chapter_one,minigame
from engine.rules import act,create_adventure,hero_stats
from engine.test_rules import FixedRandom
from game.catalogue import records
from game import reward_ui, scene_ui

class ChapterOneTests(unittest.TestCase):
    def setUp(self):
        self.s=puzzles.enable(create_adventure())
        self.c={(c,k):d['values'] for c,k,d in records()}
        self.r=FixedRandom()
        self.s['story_flags']={'iron_gloves':True,'rumor':'Tall trees blooms in winter'}
        for hero in self.s['party']:
            hero.update(hero_stats(6),level=6)
            hero.update(hp=hero['max_hp'],mp=hero['max_mp'])
        self.s['inventory']['potion']=99
    def do(self,*actions):
        for a in actions:
            act(self.s,a,self.c,self.r)
            self.s=json.loads(json.dumps(self.s))
    def place(self,scene):world.move(self.s,scene)
    def reject(self,action):
        old=copy.deepcopy(self.s)
        with self.assertRaises(ValueError):self.do(action)
        self.assertEqual(self.s,old)
    def win(self,scene,name):
        self.do('chapter1:boss')
        self.assertEqual(self.s['phase'],'battle')
        self.assertEqual(len(self.s['enemies']),1)
        self.assertEqual(self.s['enemy']['name'],name)
        for _ in range(100):
            if self.s['phase']!='battle':break
            h=self.s['party'][self.s['turn']]
            if h['hp']<h['max_hp']*.4 and self.s['inventory']['potion']:
                self.do('potion')
            else:self.do('attack')
        self.assertEqual(self.s['phase'],'victory')
        self.assertEqual(world.current_scene(self.s),scene)
        self.do('resume')
    def trial(self,*keys):
        self.do('chapter1:inspect',*['chapter1:rune:'+k for k in keys])
    def test_entire_continuation_from_mountains(self):
        self.do('go:mountains','climb:start','climb:left','climb:branch','puzzle:inspect:skeleton','puzzle:use:tree_key:tree')
        self.trial('root','rain','leaf')
        self.assertTrue(self.s['story_flags']['root_trial'])
        self.assertNotIn('snow_boots',self.s['story_flags'])
        self.do('chapter1:cave','crossing','town','go:weapon_shop','puzzle:inspect:workbench','back_town','crossing','go:mountains','chapter1:cave','puzzle:use:knife:rope','puzzle:use:lion_rod:lion')
        self.win('lion_door','Lion Sentinel')
        self.assertEqual(self.s['inventory']['snow_boots'],1)
        self.do('crossing','go:snow','chapter1:snow')
        self.trial('lantern','bridge','chest')
        self.assertEqual(self.s['inventory']['ether'],3)
        self.win('snow_pass','Frost Wyrm')
        self.do('crossing','go:forest','chapter1:gate')
        self.reject('chapter1:depths')
        self.trial('snow','tree','star')
        self.do('chapter1:depths')
        self.trial('moon','water','star')
        self.assertTrue(self.s['story_flags']['moonwell'])
        self.win('forest_depths','Heartwood Guardian')
        self.do('chapter1:castle')
        self.assertTrue(self.s['story_flags']['chapter_one_complete'])
        self.assertEqual(self.s['chapter'],1)
        self.assertEqual(world.current_scene(self.s),'castle_approach')
        self.reject('chapter1:boss')
        self.do('crossing','go:forest','chapter1:gate','chapter1:depths','chapter1:castle')
        self.assertEqual(self.s['victories'],3)
    def test_locked_routes_and_wrong_sequence(self):
        self.reject('chapter1:snow')
        self.do('go:forest')
        self.reject('chapter1:gate')
        self.place('tree_door')
        self.trial('root','leaf')
        self.assertEqual(self.s['story_flags']['tree_door_sequence'],0)
        self.trial('root','rain','leaf')
        self.reject('chapter1:rune:root')
    def test_boss_escape_does_not_unlock(self):
        self.place('snow_pass')
        self.do('chapter1:boss','escape','resume')
        self.assertFalse(self.s['story_flags'].get('snow_trial'))
        self.assertIn('chapter1:boss',dict(world.options(self.s)))
    def test_relic_legacy_migration_and_sale(self):
        self.s['puzzle_data']={'items':['aligned_seal','cloth'],'seen':{},'clues':{},'travellers_cache':True}
        original=self.s['gil']
        puzzles.enable(self.s);puzzles.enable(self.s)
        self.assertEqual(self.s['gil'],original)
        self.assertEqual(puzzles.bag(self.s),['cloth'])
        self.assertEqual(self.s['inventory']['travellers_relic'],1)
        self.reject('chapter1:sell_relic')
        self.place('item_shop')
        self.do('chapter1:sell_relic')
        self.assertEqual(self.s['gil'],original+450)
        self.reject('chapter1:sell_relic')
        puzzles.enable(self.s)
        self.assertEqual(self.s['inventory']['travellers_relic'],0)
    def test_snow_cache_and_well_only_once(self):
        self.place('snow_pass')
        self.trial('lantern','bridge','chest')
        self.reject('chapter1:rune:chest')
        self.place('forest_depths')
        self.s['party'][0]['hp']=1
        self.trial('moon','water','star')
        self.assertEqual(self.s['party'][0]['hp'],self.s['party'][0]['max_hp'])
        self.reject('chapter1:rune:star')
    def test_hotspots_cover_chapter_actions(self):
        for scene in chapter_one.SCENES:
            self.place(scene)
            opts=world.options(self.s)
            points,remaining=scene_ui.context(scene,'explore',opts,puzzles.context(self.s,scene))
            self.assertTrue(all(a.startswith('story:talk:') for a,_ in remaining),scene)
            self.assertEqual(set(a for a,_ in opts),set(p['action'] for p in points) | {'puzzle:inspect:'+p['key'] for p in puzzles.context(self.s,scene)['hotspots']} | {a for a,_ in remaining})
    def test_boot_reward_after_boss_resume(self):
        before=copy.deepcopy(self.s);before.update(phase='victory',chapter1_boss='lion_door')
        after=copy.deepcopy(self.s);after['story_flags']['snow_boots']=True;after['inventory']['snow_boots']=1
        results=reward_ui.discoveries(before,after,'resume')
        self.assertEqual(len(results),1)
        self.assertEqual(results[0]['key'],'snow_boots')
