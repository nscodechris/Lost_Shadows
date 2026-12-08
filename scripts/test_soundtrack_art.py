import unittest
from soundtrack_art import PLAN, validate

class ScoreTests(unittest.TestCase):
    def score(self):
        return {"parts":[{"program":0,"notes":[{"start":i*4,"length":4,"pitch":60,"velocity":60} for i in range(8)]}]}
    def test_valid(self):
        self.assertEqual(validate(self.score(), PLAN["crossing"]),self.score())
    def test_bad_pitch(self):
        s=self.score();s["parts"][0]["notes"][0]["pitch"]=120
        with self.assertRaises(ValueError):validate(s,PLAN["crossing"])
    def test_overlap(self):
        s=self.score();s["parts"][0]["notes"][0]["length"]=5
        with self.assertRaises(ValueError):validate(s,PLAN["crossing"])
    def test_end(self):
        s=self.score();s["parts"][0]["notes"][-1]["start"]=256
        with self.assertRaises(ValueError):validate(s,PLAN["crossing"])
if __name__=="__main__":unittest.main()
