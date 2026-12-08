import unittest
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
from engine import world, puzzles
from engine.rules import create_adventure
from game import artwork, scene_ui

class Scene312Tests(unittest.TestCase):
    def state(self,scene):
        s=puzzles.enable(create_adventure())
        world.move(s,scene)
        return s
    def test_dialogue_choices_include_all_responses_and_exit(self):
        for scene in ("reception","umbrella","wall_offer","green_hat","wall"):
            with self.subTest(scene=scene):
                s=self.state(scene);choices=world.options(s)
                pts,rest=scene_ui.context(scene,s["phase"],choices,puzzles.context(s,scene))
                self.assertTrue(all(p["exit"] for p in pts))
                self.assertCountEqual([(p["action"],p["label"]) for p in pts]+rest,choices)
                self.assertTrue(any(p["exit"] for p in pts) or any(label.lower().startswith("decline") for _,label in rest))
    def test_snow_escape_is_on_image(self):
        s=self.state("snow")
        pts,rest=scene_ui.context("snow",s["phase"],world.options(s),puzzles.context(s,"snow"))
        self.assertIn("snow:escape",[p["action"] for p in pts])
        self.assertNotIn("snow:escape",dict(rest))
    def test_departed_woman_not_interactable(self):
        s=self.state("alley")
        self.assertIn("go:green_hat",dict(world.options(s)))
        s.setdefault("story_flags",{})["rumor"]="Tall trees blooms in winter"
        self.assertNotIn("go:green_hat",dict(world.options(s)))
        with self.assertRaises(ValueError):
            world.handle(s,"go:green_hat",{},None,None,None)
    def test_battle_environment_locked_even_when_monster_dies(self):
        enemies=[dict(species="lizard",hp=10),dict(species="spider",hp=10),dict(species="spider",hp=10)]
        reg={
          "crossing-waterfall/lizard-spider-spider":{"file":"full.webp","slots":["spider","lizard","spider"]},
          "crossing-waterfall/lizard-spider":{"file":"two.webp","slots":["spider","lizard"]},
          "crossing-bridge/lizard-spider":{"file":"wrong.webp","slots":["lizard","spider"]},
        }
        with TemporaryDirectory() as td:
            assets=Path(td)
            for entry in reg.values(): (assets/entry["file"]).touch()
            with patch.object(artwork,"_ASSET_DIR",assets),patch.object(artwork,"BATTLE_ART",reg):
                first=artwork.resolve_battle("crossing",enemies,0)
                self.assertEqual(first["environment"],"crossing-waterfall")
                enemies[2]["hp"]=0
                second=artwork.resolve_battle("crossing",enemies,0)
                self.assertEqual(second["file"],"two.webp")
                self.assertEqual([e["target_index"] for e in second["enemies"]],[1,0])
                enemies[1]["hp"]=0
                third=artwork.resolve_battle("crossing",enemies,0)
                self.assertEqual(third["environment"],"crossing-waterfall")
                self.assertFalse(third["painted"])
    def test_optional_art_preserves_old_files(self):
        s=self.state("alley")
        with TemporaryDirectory() as td,patch.object(artwork,"_ASSET_DIR",Path(td)):
            self.assertEqual(artwork.scene_image("town","town",s),"town")
            (Path(td)/"scene-town-lisa.webp").touch()
            self.assertEqual(artwork.scene_image("town","town",s),"town-lisa")
            (Path(td)/"scene-alley-departed.webp").touch()
            self.assertEqual(artwork.scene_image("alley","town",s),"alley")
            s.setdefault("story_flags",{})["rumor"]="Tall trees blooms in winter"
            self.assertEqual(artwork.scene_image("alley","town",s),"alley-departed")
