import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
from game import artwork
from engine.rules import act,create_adventure
from game.artwork import SCENE_IMAGES, scene_image,monster_image,item_image
from engine.world import SCENES

class V29Tests(unittest.TestCase):
    def test_scene_registry_complete(self):
        self.assertEqual(set(SCENE_IMAGES),set(SCENES))
        self.assertEqual(scene_image('chest','explore'),'chest')
        self.assertEqual(scene_image('chest','battle'),'battle-crossing')
        expected='basement-treasure' if (artwork._ASSET_DIR/'scene-basement-treasure.webp').is_file() else 'basement'
        self.assertEqual(scene_image('basement_chest','explore'),expected)
        self.assertNotEqual(scene_image('materia_shop','town'),scene_image('library','town'))
    def test_v420_basement_treasure_optional_art_and_fallback(self):
        # The registry only checks existence here; decoding is tested elsewhere.
        # Exercise both paths independently of generated assets on this machine.
        with TemporaryDirectory() as d:
            root=Path(d)
            with patch.object(artwork,'_ASSET_DIR',root):
                self.assertEqual(scene_image('basement_chest','explore'),'basement')
                (root/'scene-basement-treasure.webp').touch()
                self.assertEqual(scene_image('basement_chest','explore'),'basement-treasure')
                self.assertEqual(scene_image('basement_chest','battle'),'basement')
    def test_monster_identity(self):
        for species in ('Spider','Snake','Giant','Dragon','Lizard'):
            self.assertEqual(monster_image({'species':species}),species.lower())
            self.assertEqual(monster_image({'name':'Demon '+species}),species.lower())
    def test_consumable_icons_distinct(self):
        self.assertEqual(len({item_image(k) for k in ('potion','ether','antidote','phoenix_down','silver_dust','tent')}),6)
    def test_item_effect_keeps_original_formula(self):
        for idx in (0,1):
            s=create_adventure();s['party'][idx]['hp']=1;other=s['party'][1-idx]['hp'];act(s,f'use:{idx}:potion',{})
            self.assertEqual(s['party'][idx]['hp'],5.2);self.assertEqual(s['party'][1-idx]['hp'],other);self.assertEqual(s['inventory']['potion'],2);self.assertIn('HP restored by 4.2',s['dialogue'])
        s=create_adventure();s['party'][0]['mp']=0;act(s,'use:0:ether',{});self.assertEqual(s['party'][0]['mp'],2.7);self.assertIn('MP restored by 2.7',s['dialogue'])
