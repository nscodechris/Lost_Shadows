from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from .soundtrack import select_track, generated_path

class SoundtrackSelectionTests(TestCase):
    def test_fallback_and_generated_location(self):
        with TemporaryDirectory() as d:
            self.assertEqual(select_track(d,'library','town','inn'),'inn')
            dest=Path(d)/'private_assets/music/generated/library.mp3'
            dest.parent.mkdir(parents=True)
            dest.write_bytes(b'placeholder')
            self.assertEqual(select_track(d,'library','town','inn'),'library')
            self.assertEqual(generated_path(d,'library'),dest)
            self.assertIsNone(generated_path(d,'../library'))
    def test_boss_and_victory(self):
        with TemporaryDirectory() as d:
            dest=Path(d)/'private_assets/music/generated/boss-frost.mp3'
            dest.parent.mkdir(parents=True)
            dest.write_bytes(b'placeholder')
            self.assertEqual(select_track(d,'snow_pass','battle','snow','snow_pass'),'boss-frost')
            self.assertEqual(select_track(d,'snow_pass','battle','snow'),'battle')
            self.assertEqual(select_track(d,'snow_pass','victory','snow','snow_pass'),'victory')
