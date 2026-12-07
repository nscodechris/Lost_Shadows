import copy, csv, itertools, unittest
from pathlib import Path
from engine.rules import act, create_adventure
from engine.world import move, options, current_scene
from engine.test_rules import FixedRandom
from game.artwork import MONSTERS, BATTLE_ART, ENVIRONMENTS, resolve_battle, scene_image
from game.catalogue import records

class StoryArtTests(unittest.TestCase):
    def setUp(self):
        self.s=create_adventure();self.c={(c,k):d['values'] for c,k,d in records()};self.r=FixedRandom()
    def do(self,*actions):
        for action in actions:act(self.s,action,self.c,self.r)
    def test_guest_room_requires_new_paid_stay(self):
        self.s['gil']=1000;self.do('town','go:inn','go:reception','sleep:small','wake_up')
        self.assertEqual(current_scene(self.s),'room');self.do('search:drawer','go:inn')
        with self.assertRaises(ValueError):self.do('go:room')
        self.do('go:reception','sleep:grand','wake_up');self.assertEqual(current_scene(self.s),'room')
        old=self.s['gil'];self.do('search:drawer');self.assertEqual(self.s['gil'],old)
    def test_library_flags_and_art_agree(self):
        self.do('town','go:inn','go:library');self.assertNotIn('talk:white',dict(options(self.s)))
        self.s['story_flags']['white_present']=True # backward compatible old save
        self.assertNotIn('talk:white',dict(options(self.s)))
        self.assertEqual(scene_image('library','town',self.s),'library-absent')
        self.do('go:inn','go:reception','sleep:small','wake_up','go:inn','go:library')
        self.assertIn('talk:white',dict(options(self.s)))
        self.assertEqual(scene_image('library','town',self.s),'library')
        self.do('talk:white');self.assertTrue(self.s['story_flags']['statue_hint'])
    def test_chest_result_tracks_exact_rewards(self):
        self.do('explore','open_chest');self.assertEqual(self.s['chest_result']['quantity'],400)
        self.assertEqual(self.s['chest_result']['kind'],'gil')
        before=copy.deepcopy(self.s)
        with self.assertRaises(ValueError):self.do('open_chest')
        self.assertEqual(self.s,before)
        self.do('explore');self.assertNotIn('chest_result',self.s)
        self.s['story_flags']['chest_count']=3;self.do('open_chest')
        self.assertEqual(self.s['chest_result']['quantity'],2);self.assertEqual(self.s['chest_result']['kind'],'potion')
        self.do('explore');self.s['story_flags']['chest_count']=6;self.do('open_chest')
        self.assertEqual(self.s['chest_result']['kind'],'empty')
    def test_ambush_reveal_does_not_reroll(self):
        self.do('explore');self.s['story_flags']['chest_count']=2;self.do('open_chest')
        self.assertEqual(self.s['phase'],'battle');self.assertEqual(self.s['chest_result']['kind'],'ambush')
        enemies=copy.deepcopy(self.s['enemies']);turn=self.s['turn'];gil=self.s['gil'];self.do('continue_chest_battle')
        self.assertEqual(self.s['enemies'],enemies);self.assertEqual(self.s['turn'],turn);self.assertEqual(self.s['gil'],gil)
        self.assertNotIn('chest_result',self.s)
        with self.assertRaises(ValueError):self.do('continue_chest_battle')
    def test_exact_painted_scene_and_original_target_ids(self):
        e=[{'species':'Giant','hp':13},{'species':'Spider','hp':13}]
        a=resolve_battle('crossing',e,0);self.assertTrue(a['painted']);self.assertEqual([x['target_index'] for x in a['enemies']],[{'giant':0,'spider':1}[sp] for sp in BATTLE_ART['crossing-bridge/giant-spider']['slots']])
        self.assertEqual(a['file'],'battle-painted-crossing-bridge-giant-spider.webp')
        e[0]['hp']=0;a=resolve_battle('crossing',e);self.assertTrue(a['painted']);self.assertEqual([x['target_index'] for x in a['enemies']],[1])
    def test_every_combination_resolves_without_missing_file_or_wrong_monster(self):
        root=Path(__file__).resolve().parents[1]/'game'/'static'/'game'
        for scene in ENVIRONMENTS:
            for count in (1,2,3):
                for combo in itertools.product(sorted(MONSTERS),repeat=count):
                    e=[{'species':sp,'hp':13} for sp in combo];a=resolve_battle(scene,e,2)
                    self.assertTrue((root/a['file']).is_file(),a['file'])
                    self.assertCountEqual([x['species'] for x in a['enemies']],combo)
                    self.assertCountEqual([x['target_index'] for x in a['enemies']],range(count))
                    if a['painted']:
                        self.assertEqual(sorted(combo),sorted(next(x['slots'] for x in BATTLE_ART.values() if x['file']==a['file'])))
    def test_coverage_manifest_counts(self):
        p=Path(__file__).resolve().parents[1]/'docs'/'battle-art-coverage.csv'
        with p.open() as f: rows=list(csv.DictReader(f))
        self.assertEqual(len(rows),550);self.assertEqual(sum(r['status']=='READY' for r in rows),len(BATTLE_ART))
        self.assertEqual(sum(r['existing_battle_trigger']=='True' for r in rows),440)

    def test_new_cinematic_battle_assets(self):
        giant={'species':'Giant','hp':13};spider={'species':'Spider','hp':13};dragon={'species':'Dragon','hp':13}
        self.assertEqual(resolve_battle('crossing',[giant],0)['file'],'battle-painted-crossing-bridge-giant.webp')
        waterfall=resolve_battle('crossing',[giant,spider],1)
        self.assertEqual(waterfall['file'],'battle-painted-crossing-waterfall-giant-spider.webp')
        self.assertEqual([e['target_index'] for e in waterfall['enemies']],[{'giant':0,'spider':1}[sp] for sp in BATTLE_ART['crossing-waterfall/giant-spider']['slots']])
        cave=resolve_battle('cave_entrance',[giant,dragon])
        self.assertEqual(cave['file'],'battle-painted-cave-dragon-giant.webp')
        self.assertEqual([e['target_index'] for e in cave['enemies']],[{'giant':0,'dragon':1}[sp] for sp in BATTLE_ART['cave/dragon-giant']['slots']])

    def test_every_registered_art_slot_has_unique_file_and_coverage_row(self):
        root=Path(__file__).resolve().parents[1]
        with (root/'docs'/'battle-art-coverage.csv').open() as f: rows=list(csv.DictReader(f))
        ready={r['environment']+'/'+r['monster_group'].replace(' + ','-'):r['asset'] for r in rows if r['status']=='READY'}
        self.assertEqual(ready,{k:v['file'] for k,v in BATTLE_ART.items()})
        self.assertEqual(len(set(ready.values())),len(ready))
        for key,entry in BATTLE_ART.items():
            self.assertEqual(key.split('/')[-1],'-'.join(sorted(entry['slots'])))
            self.assertTrue((root/'game'/'static'/'game'/entry['file']).is_file())

    def test_all_chest_ambush_outcomes_allow_direct_attack(self):
        for count in (2,4,5):
            with self.subTest(count=count):
                self.setUp();self.do('explore');self.s['story_flags']['chest_count']=count
                self.do('open_chest');self.assertEqual(self.s['phase'],'battle')
                self.assertEqual(self.s['battle_number'],1)
                self.assertEqual(self.s['gil'],200)
                self.assertEqual(self.s['inventory']['potion'],3)
                enemies=copy.deepcopy(self.s['enemies'])
                self.do('target:0');self.assertEqual(self.s['enemies'],enemies)
                self.assertEqual(self.s['battle_number'],1);self.assertNotIn('chest_result',self.s)
                self.do('attack');self.assertLess(self.s['enemies'][0]['hp'],enemies[0]['hp'])
                self.assertEqual(self.s['battle_number'],1)
    def test_direct_attack_clears_legacy_ambush_marker(self):
        self.do('explore');self.s['story_flags']['chest_count']=2;self.do('open_chest')
        self.do('magic');self.assertEqual(self.s['phase'],'victory');self.assertNotIn('chest_result',self.s)
        self.assertEqual(self.s['battle_number'],1);self.assertEqual(self.s['victories'],1)
    def test_new_dragon_scene_matches_living_group(self):
        result=resolve_battle('crossing',[{'species':'Dragon','hp':13}],0)
        self.assertTrue(result['painted']);self.assertEqual(result['file'],'battle-painted-crossing-bridge-dragon.webp')
        self.assertEqual(result['enemies'][0]['target_index'],0)
