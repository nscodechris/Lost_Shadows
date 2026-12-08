import unittest
from engine import world,puzzles
from engine.rules import create_adventure
from game.scene_ui import context
from game.soundtrack import select_track,track_version,GENERATED_IDS
from pathlib import Path
from tempfile import TemporaryDirectory

class ViewportTests(unittest.TestCase):
    def test_forest_exit_separate_from_rumour(self):
        points,rest=context("forest","explore",[("crossing","Return to the Crossing"),("rumor","Share the rumour")],{"hotspots":[]})
        self.assertEqual([(p["action"],p["exit"]) for p in points],[("crossing",True)])
        self.assertEqual(rest,[("rumor","Share the rumour")])
    def test_exit_is_never_invented(self):
        for scene in ["forest","reception","snow","castle_approach"]:
            points,rest=context(scene,"explore",[],{"hotspots":[]})
            self.assertEqual(points,[])
            self.assertEqual(rest,[])
    def test_all_tracks_resolve_and_revisions_change(self):
        with TemporaryDirectory() as d:
            folder=Path(d)/"private_assets/music/generated"
            folder.mkdir(parents=True)
            for k in GENERATED_IDS:
                (folder/(k+".mp3")).write_bytes(k.encode())
            for scene,k in [("forest","forest"),("library","library"),("tree_door","root-shrine"),("castle_approach","castle-approach")]:
                self.assertEqual(select_track(d,scene,"explore",k),k)
            p=folder/"forest.mp3";old=track_version(d,"forest");p.write_bytes(b"new soundtrack bytes")
            self.assertNotEqual(old,track_version(d,"forest"))
            self.assertEqual(track_version(d,"../forest"),"legacy")
