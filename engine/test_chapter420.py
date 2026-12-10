import random, unittest, json
from engine import puzzles, world, prologue, journey, minigame, economy
from engine.rules import act, create_adventure, hero_stats
from engine.test_rules import FixedRandom
from game.catalogue import records

class Chapter420(unittest.TestCase):
    def setUp(self):
        self.s=puzzles.enable(prologue.start_prologue(create_adventure()))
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
        self.assertIn('climb',journey.objective(self.s).lower())
        # Combat-capable fixture: no story flags or quest items injected.
        # This checks progression, not the amount of grinding a human needs.
        for h in self.s['party']:
            h.update(hero_stats(6),level=6);h.update(hp=h['max_hp'],mp=h['max_mp'])
        self.s['inventory']['potion']=99
        self.do('back_town','crossing','go:mountains','climb:start','climb:left','climb:stone','cave:fight')
        self.fight()
        self.assertEqual(world.current_scene(self.s),'cave')
        self.do('puzzle:inspect:skeleton','puzzle:use:tree_key:tree')
        self.trial('root','rain','leaf')
        self.do('chapter1:cave','puzzle:use:knife:rope','puzzle:use:lion_rod:lion','chapter1:boss');self.fight()
        self.assertTrue(self.s['story_flags']['snow_boots'])
        self.do('crossing','go:snow','chapter1:snow','puzzle:inspect:satchel','puzzle:use:knife:satchel')
        self.assertIn('winter_pendant',puzzles.bag(self.s))
        self.trial('lantern','bridge','chest')
        self.do('chapter1:boss');self.fight()
        self.do('crossing','go:forest','chapter1:gate');self.trial('snow','tree','star')
        self.do('chapter1:depths','puzzle:inspect:reflection')
        gil=self.s['gil'];self.do('puzzle:use:winter_pendant:reflection','puzzle:use:winter_pendant:reflection')
        self.assertEqual(self.s['gil'],gil+150)
        self.trial('moon','water','star');self.do('chapter1:boss');self.fight()
        self.do('chapter1:castle','chapter1:finish')
        self.assertTrue(self.s['story_flags']['chapter_one_complete']);self.assertTrue(self.s['story_flags']['ending_seen'])
        self.do('crossing');xp=self.s['party'][0]['xp'];self.do('encounter');self.fight()
        self.assertGreater(self.s['party'][0]['xp'],xp)
    def test_shop_prices_and_restocks(self):
        self.do('destiny:mind','enter_chapter','town','go:item_shop')
        self.assertEqual(self.c['abreheim','ether'][1],120)
        self.assertEqual(economy.row('abreheim','ether',['Ether',77,5])[1],77)
        self.do('buy:ether');self.assertIn('ether',self.s['shop_stock'])
        self.do('back_town','go:inn','go:reception','sleep:small','wake_up','go:inn','go:library')
        self.assertEqual(self.s['shop_stock'],{});self.assertIn('talk:white',dict(world.options(self.s)))
    def test_round_room_ward(self):
        self.do('destiny:mind','enter_chapter','town','go:alley','go:wall','say:flag','go:round_room','chapter1:ward')
        self.assertEqual(self.s['phase'],'battle');self.fight()
        self.assertEqual(world.current_scene(self.s),'round_room')
