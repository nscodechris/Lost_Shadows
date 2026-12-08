import copy, random, unittest
from engine import balance, gear, minigame, world, chapter_one
from engine.rules import (act,create_adventure,hero_stats,enemy_stats,balanced_enemy,
                          balanced_magic,balanced_strike,magic_damage,start_battle,xp_threshold)
from engine.test_rules import FixedRandom
from game.catalogue import records

class Balance403(unittest.TestCase):
    def setUp(self):
        self.c={(a,b):d['values'] for a,b,d in records()}

    def hero(self,level):
        return dict(create_adventure()['party'][0],**hero_stats(level)) | {'level':level}

    def party(self,level):
        s=create_adventure()
        for h in s['party']:
            h.update(hero_stats(level),level=level,materia={'fire':1500})
            h.update(hp=h['max_hp'],mp=h['max_mp'])
        return s

    def test_scaling_all_levels(self):
        for l in range(3,21):
            h=self.hero(l);e=balanced_enemy(l)
            with self.subTest(level=l):
                self.assertLessEqual(e['hp'],h['max_hp'])
                self.assertTrue(.27<=balanced_strike(h,6)/e['hp']<=.31)
                self.assertTrue(.60<=balanced_magic(h,64)/e['hp']<=.65)
                self.assertLess(balanced_magic(h,8),balanced_magic(h,20))
                self.assertLess(balanced_magic(h,20),balanced_magic(h,64))
                self.assertLessEqual(balance.poison_damage(h),h['max_hp']*.07+1)
                self.assertGreaterEqual(balance.mana_cost(h,'fire3',52),52)
                self.assertGreaterEqual(e['xp'],enemy_stats(l)['xp'])
                self.assertEqual(e['ap_reward'],enemy_stats(l)['xp']/2)

    def test_progression_keeps_old_regions_easier(self):
        s=self.party(20)
        start_battle(s,self.c,FixedRandom())
        self.assertEqual(s['enemy']['level'],8)
        world.move(s,'forest_depths')
        start_battle(s,self.c,FixedRandom(),boss=chapter_one.BOSSES['forest_depths'])
        self.assertEqual(s['enemy']['level'],20)
        self.assertGreater(s['enemy']['max_hp'],balanced_enemy(20)['hp']*3)

    def test_uneven_party_level_and_fallen_hero(self):
        s=self.party(10)
        s['party'][0]['level']=2
        s['party'][1]['hp']=0
        self.assertEqual(balance.level_for_party(s['party']),6)

    def test_species_and_defence(self):
        base=balanced_enemy(6)
        g=balance.species_profile(dict(base,species='Giant'))
        spider=balance.species_profile(dict(base,species='Spider'))
        self.assertGreater(g['hp'],spider['hp'])
        h=self.hero(6)
        r=FixedRandom()
        damage=balance.enemy_hit(g,h,[0]*11,r)
        self.assertLess(balance.enemy_hit(g,dict(h,defending=True),[0]*11,r),damage)
        self.assertLess(balance.enemy_hit(g,dict(h,armor='heavy armor'),[0]*11,r),damage)

    def test_learned_ranks_and_costs(self):
        s=self.party(6)
        start_battle(s,self.c,FixedRandom())
        h=s['party'][0]; before=h['mp']
        self.assertEqual([r for _,r in gear.available_casts(h,self.c)],['fire','fire2','fire3'])
        act(s,'magic:cast:fire',self.c,FixedRandom())
        self.assertEqual(h['mp'],before-balance.mana_cost(h,'fire',4))
        s['party'][1]['materia']={'fire':0}
        with self.assertRaises(ValueError):act(s,'magic:cast:fire3',self.c,FixedRandom())

    def test_inflight_legacy_keeps_original_damage(self):
        s=self.party(6)
        start_battle(s,self.c,FixedRandom())
        e=s['enemy'];e.pop('balance_version');e['hp']=e['max_hp']=enemy_stats(6)['hp'];e['immune']=''
        act(s,'magic',self.c,FixedRandom())
        self.assertEqual(s['phase'],'victory')

    def test_high_rank_no_peer_one_shot(self):
        s=self.party(6)
        start_battle(s,self.c,FixedRandom())
        e=s['enemy']; e['immune']=''
        act(s,'magic:cast:fire3',self.c,FixedRandom())
        self.assertGreater(e['hp'],0)

    def test_assisted_rival_misses_a_block(self):
        b=['X','X','','','O','','','','']
        choice=minigame.computer(b,FixedRandom(),assist=True)
        self.assertNotEqual(choice,2)
        b[choice]='O';b[2]='X'
        self.assertEqual(minigame.winner(b),'X')

    def test_rival_can_still_win(self):
        b=['O','O','','X','X','','','','']
        self.assertEqual(minigame.computer(b,FixedRandom(),assist=True),2)
