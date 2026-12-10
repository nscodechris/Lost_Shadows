import random, unittest, json
from engine import puzzles, world, prologue, journey, minigame, economy, story421
from engine.rules import act, create_adventure, hero_stats
from engine.test_rules import FixedRandom
from game.catalogue import records

class Story421(unittest.TestCase):
    def setUp(self):
        self.s=puzzles.enable(prologue.start_prologue(create_adventure()));self.s["chapter_route"]=421
        self.c={(c,k):d['values'] for c,k,d in records()}
        self.r=FixedRandom()
    def do(self,*actions):
        for a in actions:
            act(self.s,a,self.c,self.r)
            self.s=json.loads(json.dumps(self.s))
    def fight(self):
        for _ in range(150):
            if self.s['phase']!='battle':break
            h=self.s['party'][self.s['turn']]
            self.do('potion' if 0<h['hp']<h['max_hp']*.4 and self.s['inventory'].get('potion',0) else 'attack')
        self.assertEqual(self.s['phase'],'victory')
        self.do('resume')
    def trial(self,*keys):
        self.do('chapter1:inspect',*['chapter1:rune:'+k for k in keys])
    def test_story_route_and_training_after_ending(self):
        self.do('destiny:mind','enter_chapter','town','go:inn','go:reception','sleep:small','wake_up',
                'puzzle:inspect:traveller_chest','go:inn','go:library','talk:white','puzzle:inspect:desk','puzzle:inspect:folio',
                'go:inn','back_town','go:weapon_shop','puzzle:inspect:workbench','back_town','go:umbrella','rumor:yes','back_town',
                'go:alley','go:green_hat','rumor:answer','go:alley','go:wall','say:flag','go:round_room',
                'puzzle:inspect:table','puzzle:inspect:paintings','puzzle:use:cloth:flag','puzzle:inspect:left_wing','puzzle:inspect:right_wing')
        f=self.s['story_flags']
        self.do('rectangle:'+f['rectangle_code'],'triangle:'+f['triangle_code'],'puzzle:combine:triangle_half:rectangle_half',
                'puzzle:inspect:statue','puzzle:inspect:hand','puzzle:use:note:chandelier','puzzle:use:serpent_key:plinth','basement:left')
        self.r=random.Random(27)
        for _ in range(100):
            g=self.s['story_flags']['ttt']
            if g['finished']:break
            if g['result']:self.do('ttt:next');continue
            b=g['board'];free=[i for i in [4,0,2,6,8,1,3,5,7] if not b[i]]
            choice=free[0]
            for mark in ('O','X'):
                for i in free:
                    t=b.copy();t[i]=mark
                    if minigame.winner(t)==mark:choice=i;break
            self.do('ttt:cell:'+str(choice))
        self.assertGreaterEqual(self.s['story_flags']['ttt']['wins'],3)
        self.r=FixedRandom();self.do('ttt:finish')
        self.assertTrue(self.s['story_flags']['iron_gloves'])
        self.assertIn('rowan',journey.objective(self.s).lower())
        # Combat-capable fixture: no story flags or quest items injected.
        # This checks progression, not the amount of grinding a human needs.
        for h in self.s['party']:
            h.update(hero_stats(6),level=6);h.update(hp=h['max_hp'],mp=h['max_mp'])
        self.s['inventory']['potion']=99
        self.do('back_town','crossing','go:mountains','story:visit:mountain_refuge','story:talk:past',
                'puzzle:inspect:lantern_box','puzzle:inspect:lens_shelf','puzzle:combine:lantern_shell:lantern_lens',
                'puzzle:use:signal_lantern:refuge_hearth','puzzle:use:lit_lantern:rowan','story:visit:mountains','climb:start','climb:left','climb:stone','cave:fight')
        self.fight()
        self.assertEqual(world.current_scene(self.s),'cave')
        self.do('puzzle:inspect:skeleton','puzzle:use:tree_key:tree')
        self.assertNotIn('chapter1:rune:root',dict(world.options(self.s)))
        self.do('puzzle:inspect:root_panel','puzzle:use:mountain_chart:root_panel')
        self.do('chapter1:cave','puzzle:use:knife:rope','puzzle:use:lion_rod:lion','chapter1:boss');self.fight()
        self.assertTrue(self.s['story_flags']['snow_boots'])
        self.do('crossing','go:snow','chapter1:snow','puzzle:inspect:satchel','puzzle:use:knife:satchel')
        self.assertIn('winter_pendant',puzzles.bag(self.s))
        self.trial('lantern','bridge','chest')
        self.do('chapter1:boss');self.fight()
        self.do('story:visit:snow_shelter','story:talk:case','puzzle:inspect:rope_rack','puzzle:inspect:hook_crate',
                'puzzle:combine:courier_hook:courier_rope','story:visit:snow_pass','puzzle:use:retrieval_line:dispatch_ledge',
                'story:visit:snow_shelter','puzzle:use:dispatch_case:asta','crossing','go:forest','chapter1:gate')
        self.assertNotIn('chapter1:rune:snow',dict(world.options(self.s)))
        self.do('puzzle:inspect:gate_socket','puzzle:use:winter_pendant:gate_socket')
        self.do('chapter1:depths','puzzle:inspect:reflection')
        gil=self.s['gil'];self.do('puzzle:use:winter_pendant:reflection','puzzle:use:winter_pendant:reflection')
        self.assertEqual(self.s['gil'],gil+150)
        self.trial('moon','water','star');self.do('chapter1:boss');self.fight()
        self.assertNotIn('chapter1:castle',dict(world.options(self.s)))
        with self.assertRaises(ValueError):self.do('chapter1:castle')
        self.do('story:visit:forest_keeper','story:talk:water','puzzle:inspect:reed_bank','puzzle:inspect:resin_bark',
                'puzzle:combine:tree_resin:hollow_reed','puzzle:use:channel_patch:broken_channel',
                'puzzle:combine:snow_chart:mountain_chart','puzzle:combine:forest_chart:joined_chart',
                'crossing','town','go:alley','go:dark_alley','alley:investigate','puzzle:use:castle_chart:road_arch',
                'story:visit:castle_passage','story:talk:history','story:visit:castle_approach','chapter1:finish')
        self.assertTrue(self.s['story_flags']['chapter_one_complete']);self.assertTrue(self.s['story_flags']['ending_seen'])
        self.do('crossing');xp=self.s['party'][0]['xp'];self.do('encounter');self.fight()
        self.assertGreater(self.s['party'][0]['xp'],xp)

    def test_story_actions_validate_and_items_are_one_time(self):
        self.do('destiny:mind','enter_chapter')
        with self.assertRaises(ValueError):self.do('story:visit:mountain_refuge')
        world.move(self.s,'mountain_refuge')
        self.do('puzzle:inspect:lantern_box','puzzle:inspect:lens_shelf','puzzle:inspect:lantern_box')
        self.assertEqual(puzzles.bag(self.s).count('lantern_shell'),1)
        self.do('puzzle:combine:lantern_shell:lantern_lens','puzzle:inspect:lantern_box')
        self.assertNotIn('lantern_shell',puzzles.bag(self.s))
        with self.assertRaises(ValueError):self.do('puzzle:use:lit_lantern:rowan')
        before=json.dumps(self.s,sort_keys=True)
        self.do('puzzle:use:signal_lantern:rowan')
        self.assertIn('signal_lantern',puzzles.bag(self.s))
        self.assertNotIn('mountain_chart',puzzles.bag(self.s))
        self.do('puzzle:use:signal_lantern:refuge_hearth','puzzle:use:lit_lantern:rowan')
        self.assertIn('mountain_chart',puzzles.bag(self.s))
        self.assertNotIn('lit_lantern',puzzles.bag(self.s))
        with self.assertRaises(ValueError):self.do('puzzle:use:lit_lantern:rowan')
    def test_old_saves_keep_route_until_they_visit_new_npc(self):
        self.s=puzzles.enable(create_adventure())
        self.s['story_flags']={'forest_trial':True,'iron_gloves':True}
        world.move(self.s,'forest_depths')
        self.assertIn('chapter1:castle',dict(world.options(self.s)))
        self.do('story:visit:forest_keeper')
        self.assertEqual(self.s['chapter_route'],421)
        self.do('story:visit:forest_depths')
        self.assertNotIn('chapter1:castle',dict(world.options(self.s)))
        self.s['story_flags']['chapter_one_complete']=True
        self.assertIn('chapter1:castle',dict(world.options(self.s)))
    def test_castle_requires_charts_and_regional_trials(self):
        self.s=puzzles.enable(create_adventure());self.s['chapter_route']=421
        self.s['puzzle_data']={'items':['castle_chart'],'seen':{},'clues':{}}
        world.move(self.s,'dark_alley')
        self.do('puzzle:use:castle_chart:road_arch')
        self.assertFalse(self.s.get('story_flags',{}).get('courier_arch_open'))
        with self.assertRaises(ValueError):self.do('story:visit:castle_passage')
        self.s['story_flags']={key:True for key in ('root_trial','lion_trial','snow_trial','forest_trial')}
        self.do('puzzle:use:castle_chart:road_arch','story:visit:castle_passage','story:visit:castle_approach')
        self.assertTrue(self.s['story_flags']['chapter_one_complete'])
        self.do('story:visit:castle_passage','story:visit:dark_alley','story:visit:castle_passage','story:visit:castle_approach')
        self.assertTrue(self.s['story_flags']['chapter_one_complete'])
    def test_economy_accepts_old_and_420_catalogues(self):
        for price in (1500,120,350):
            self.assertEqual(economy.row('abreheim','ether',['ether',price,5])[1],350)
        self.assertEqual(economy.row('abreheim','ether',['ether',99,5])[1],99)
        for key in ('light armor','heavy armor','the mark of the serpents','silver ring','excalibur'):
            self.assertEqual(self.c['shop_buy',key][2],2*self.c['shop_sell',key][2])
