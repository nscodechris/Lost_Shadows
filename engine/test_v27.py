import copy,json,random,unittest
from engine.rules import act,create_adventure
from engine import gear,minigame,world
from engine.test_rules import FixedRandom
from game.catalogue import records

class Roll(FixedRandom):
    def __init__(self,n):self.n=n
    def randint(self,a,b):return self.n if (a,b)==(0,6) else b

class RebornTests(unittest.TestCase):
    def setUp(self):self.c={(c,k):d['values'] for c,k,d in records()};self.s=create_adventure();self.r=FixedRandom()
    def do(self,*actions):
        for a in actions:act(self.s,a,self.c,self.r)
    def place(self,scene):world.move(self.s,scene)
    def test_all_encounter_rolls(self):
        for roll,count in enumerate([1,1,1,2,2,2,3]):
            s=create_adventure();act(s,'encounter',self.c,Roll(roll));self.assertEqual(len(s['enemies']),count)
    def test_targeting_does_not_spend_turn(self):
        self.r=Roll(6);self.do('encounter','target:2');self.assertEqual(self.s['turn'],0);self.assertEqual(self.s['target'],2);self.do('magic');self.assertEqual(self.s['enemies'][2]['hp'],0);self.assertEqual(self.s['enemies'][0]['hp'],13);self.assertEqual(self.s['phase'],'battle')
    def test_victory_rewards_all_enemies_once(self):
        self.r=Roll(3);self.do('encounter','magic','magic');self.assertEqual(self.s['phase'],'victory');self.assertEqual(self.s['gil'],256);self.assertEqual(self.s['party'][0]['xp'],24);self.assertEqual(self.s['party'][0]['materia']['fire'],12);self.assertEqual(self.s['victories'],1)
    def test_target_rejects_dead(self):
        self.r=Roll(3);self.do('encounter','magic');with_dead=copy.deepcopy(self.s)
        with self.assertRaises(ValueError):self.do('target:0')
        self.assertEqual(self.s,with_dead)
    def test_legacy_inflight_battle(self):
        self.do('encounter');self.s.pop('enemies');self.s.pop('target');self.s=json.loads(json.dumps(self.s));self.do('magic');self.assertEqual(self.s['phase'],'victory')
    def test_json_round_trip_multiple_enemies(self):
        self.r=Roll(3);self.do('encounter','magic');self.s=json.loads(json.dumps(self.s));self.do('magic');self.assertEqual(self.s['phase'],'victory')
    def test_enemy_attacks_once_each(self):
        self.r=Roll(6);self.do('encounter','defend','defend');self.assertEqual(self.s['party'][0]['hp'],11);self.assertEqual(self.s['turn'],0)
    def test_gear_purchase_equip_and_sell(self):
        self.s['gil']=1000;self.place('weapon_shop');self.do('buygear:0:blade storm','equip:0:blade storm','sellgear:0:wind storm');h=self.s['party'][0];self.assertEqual(h['weapon'],'blade storm');self.assertEqual(self.s['gil'],625);self.assertEqual(self.s['party'][1]['weapon'],'sand storm')
    def test_gear_transfer(self):
        self.s['gil']=1000;self.place('weapon_shop');self.do('buygear:0:blade storm','transfer:0:blade storm','equip:1:blade storm');self.assertEqual(self.s['party'][1]['weapon'],'blade storm');self.assertEqual(self.s['party'][0]['gear_bag']['blade storm'],0)
    def test_gear_price_and_scene_validated(self):
        for scene in ('crossing','weapon_shop'):
            self.place(scene);before=copy.deepcopy(self.s)
            with self.assertRaises(ValueError):self.do('buygear:0:excalibur')
            self.assertEqual(self.s,before)
    def test_materia_slots(self):
        self.s['gil']=1000;self.place('materia_shop');self.do('buyspell:0:ice');before=copy.deepcopy(self.s)
        with self.assertRaises(ValueError):self.do('equipspell:0:ice')
        self.assertEqual(self.s,before);self.do('unequipspell:0:fire','equipspell:0:ice');self.assertEqual(gear.spells(self.s['party'][0]),{'ice':0});self.do('sellspell:0:fire');self.assertEqual(self.s['gil'],700)
    def test_materia_expands_with_weapon(self):
        self.s['gil']=2000;self.place('weapon_shop');self.do('buygear:0:blade storm','equip:0:blade storm');self.place('materia_shop');self.do('buyspell:0:ice','equipspell:0:ice');self.assertEqual(len(gear.spells(self.s['party'][0])),2)
        with self.assertRaises(ValueError):self.do('equip:0:wind storm')
    def test_materia_rank_thresholds(self):
        for ap,rank in [(0,'fire'),(499,'fire'),(500,'fire2'),(1499,'fire2'),(1500,'fire3')]:self.assertEqual(gear.spell_name('fire',ap,self.c),rank)
    def test_unlearned_magic_rejected(self):
        self.do('encounter');before=self.s['enemy']['hp']
        with self.assertRaises(ValueError):self.do('magic:ice')
        self.assertEqual(self.s['enemy']['hp'],before)
    def test_ice_cast(self):
        self.s['party'][0]['materia']={'ice':0};self.do('encounter','magic:ice');self.assertEqual(self.s['phase'],'victory');self.assertEqual(self.s['party'][0]['mp'],5)
    def test_ttt_full_match_and_gloves(self):
        self.place('basement');self.do('basement:left');self.r=random.Random(27)
        # Play optimally; the legacy-style rival is intentionally not unbeatable.
        def score(board,turn):
            w=minigame.winner(board)
            if w:return 1 if w=='X' else -1
            if '' not in board:return 0
            vals=[]
            for i,v in enumerate(board):
                if not v:
                    b=board.copy();b[i]=turn;vals.append(score(b,'O' if turn=='X' else 'X'))
            return (max if turn=='X' else min)(vals)
        for _ in range(120):
            g=self.s['story_flags']['ttt']
            if g['finished']:break
            if g['result']:self.do('ttt:next');continue
            free=[]
            for i,v in enumerate(g['board']):
                if not v:
                    b=g['board'].copy();b[i]='X';free.append((score(b,'O'),i))
            self.do('ttt:cell:'+str(max(free)[1]))
        self.assertEqual(self.s['story_flags']['ttt']['wins'],3);self.do('ttt:finish');self.assertTrue(self.s['story_flags']['iron_gloves']);self.assertEqual(world.current_scene(self.s),'alley')
    def test_ttt_cannot_claim_early(self):
        self.place('basement');self.do('basement:left')
        with self.assertRaises(ValueError):self.do('ttt:finish')
        self.assertFalse(self.s['story_flags'].get('iron_gloves'))
    def test_ttt_illegal_square(self):
        self.place('basement');self.do('basement:left','ttt:cell:0')
        with self.assertRaises(ValueError):self.do('ttt:cell:0')
        with self.assertRaises(ValueError):self.do('ttt:cell:9')
    def test_ttt_failure_battle(self):
        self.place('basement');self.do('basement:left');self.s['story_flags']['ttt'].update(losses=3,finished=True,result='loss');self.do('ttt:finish');self.assertEqual(self.s['phase'],'battle');self.do('magic','resume');self.assertEqual(world.current_scene(self.s),'basement')
    def test_climb_gate(self):
        self.place('mountains')
        with self.assertRaises(ValueError):self.do('climb:start')
    def test_cave_branch_tree(self):
        self.s['story_flags']={'iron_gloves':True};self.place('mountains');self.do('climb:start','climb:left','climb:branch','cave:skeleton','cave:key','cave:tree');self.assertEqual(world.current_scene(self.s),'tree_door');self.assertFalse(self.s['story_flags']['tree_key'])
    def test_cave_branch_lion(self):
        self.place('cave');self.do('cave:rod','cave:lion');self.assertTrue(self.s['story_flags']['lion_used']);self.assertFalse(self.s['story_flags']['lion_rod']);self.assertEqual(world.current_scene(self.s),'lion_door')
    def test_cave_keys_required(self):
        self.place('cave')
        for a in ('cave:tree','cave:lion','cave:key'):
            with self.assertRaises(ValueError):self.do(a)
    def test_basement_chest_rewards(self):
        self.place('basement');self.do('basement:right','trap:fight','magic','resume','trap:loot');self.assertEqual(world.current_scene(self.s),'basement');self.assertEqual(self.s['gil'],528)
    def test_axe_and_burn_gate(self):
        self.do('town','go:alley','go:wall','say:flag','go:round_room','inspect:paper','move:arm');self.assertEqual(world.current_scene(self.s),'round_room');self.do('touch:axe');self.assertEqual(self.s['party'][0]['hp'],13);self.do('burn:paper','move:arm');self.assertEqual(world.current_scene(self.s),'basement')
    def test_round_room_deadline(self):
        self.do('town','go:alley','go:wall','say:flag','go:round_room');self.s['story_flags']['room_actions']=25;self.do('inspect:flag');self.assertEqual(self.s['phase'],'battle')
    def test_phoenix_down(self):
        self.s['party'][1]['hp']=0;self.s['inventory']['phoenix_down']=1;self.do('use:1:phoenix_down');self.assertGreater(self.s['party'][1]['hp'],0);self.assertEqual(self.s['inventory']['phoenix_down'],0)
    def test_silver_dust(self):
        self.s['party'][0]['paralyzed']=True;self.s['inventory']['silver_dust']=1;self.do('use:0:silver_dust');self.assertFalse(self.s['party'][0]['paralyzed'])
    def test_many_battles(self):
        for seed in range(300):
            s=create_adventure();r=random.Random(seed);act(s,'encounter',self.c,r)
            for _ in range(150):
                if s['phase']!='battle':break
                h=s['party'][s['turn']];a='magic' if h['mp']>=4 and s['enemy'].get('immune')!='fire' else 'attack';act(s,a,self.c,r)
                s=json.loads(json.dumps(s))
            self.assertIn(s['phase'],('victory','defeat'));self.assertTrue(all(0<=h['hp']<=h['max_hp'] and 0<=h['mp']<=h['max_mp'] for h in s['party']))
