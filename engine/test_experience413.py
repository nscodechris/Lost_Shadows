"""Actual engine states drive optional audiovisual cues, not vice versa."""
import copy
import unittest
from engine import world, puzzles
from engine.rules import act, create_adventure
from engine.test_rules import FixedRandom
from game.catalogue import records
from game import reward_ui


class Experience413(unittest.TestCase):
    def setUp(self):
        self.state = puzzles.enable(create_adventure())
        self.catalogue = {(c,k):d["values"] for c,k,d in records()}

    def apply(self, action):
        old = copy.deepcopy(self.state)
        act(self.state, action, self.catalogue, FixedRandom())
        snapshot = copy.deepcopy(self.state)
        rewards = reward_ui.discoveries(old, self.state, action)
        cue = reward_ui.interaction_feedback(old, self.state, action, rewards)
        self.assertEqual(self.state, snapshot)
        return cue

    def test_pickup_only_once(self):
        world.move(self.state, "room")
        self.assertEqual(self.apply("puzzle:inspect:traveller_chest")["kind"], "pickup")
        self.assertEqual(self.apply("puzzle:inspect:traveller_chest")["kind"], "inspect")

    def test_combination_success_and_no_change(self):
        world.move(self.state, "town")
        self.state["puzzle_data"] = {"items":["cloth","brass_disc","banner_rubbing"], "seen":{}, "clues":{}}
        cue = self.apply("puzzle:combine:cloth:brass_disc")
        self.assertEqual(cue["kind"], "no-change")
        self.assertFalse(cue["pickup"])
        cue = self.apply("puzzle:combine:brass_disc:banner_rubbing")
        self.assertEqual(cue["kind"], "combine")
        self.assertTrue(cue["pickup"])
        self.assertCountEqual(puzzles.bag(self.state), ["cloth","aligned_seal"])

    def test_door_and_wrong_target(self):
        world.move(self.state, "round_room")
        self.state.setdefault("story_flags", {})
        self.state["puzzle_data"] = {"items":["serpent_key"],"seen":{},"clues":{}}
        self.assertEqual(self.apply("puzzle:use:serpent_key:chandelier")["kind"], "no-change")
        cue = self.apply("puzzle:use:serpent_key:door")
        self.assertEqual((cue["kind"],cue["target"],cue["moved"]), ("mechanism","door",True))
        self.assertEqual(world.current_scene(self.state), "alley")

    def test_lock_outcomes_do_not_expose_code(self):
        world.move(self.state, "round_room")
        self.state.setdefault("story_flags", {})["rectangle_code"] = "3728"
        self.state["puzzle_data"] = {"items":[],"seen":{"round_room":["table"]},"clues":{}}
        cue = self.apply("rectangle:3728")
        self.assertEqual(cue["kind"],"mechanism")
        self.assertNotIn("3728",str(cue))
        self.assertEqual(self.apply("rectangle:3728")["kind"],"no-change")

    def test_wrong_code_preserves_ambush(self):
        world.move(self.state, "round_room")
        self.state.setdefault("story_flags", {})["rectangle_code"] = "3728"
        self.state["puzzle_data"] = {"items":[],"seen":{"round_room":["table"]},"clues":{}}
        cue = self.apply("rectangle:0000")
        self.assertEqual(cue["kind"],"no-change")
        self.assertEqual(self.state["phase"], "battle")

    def test_travel(self):
        cue = self.apply("town")
        self.assertEqual(cue["kind"],"travel")
        self.assertTrue(cue["moved"])

    def test_rune_feedback_uses_actual_progress(self):
        world.move(self.state, "tree_door")
        self.state.setdefault("story_flags", {})
        cue = self.apply("chapter1:rune:root")
        self.assertEqual((cue["kind"], cue["target"]), ("mechanism", "rune:root"))
        self.assertEqual(self.apply("chapter1:rune:root")["kind"], "no-change")
        self.assertEqual(self.state["story_flags"]["tree_door_sequence"], 0)
        self.apply("chapter1:rune:root")
        self.apply("chapter1:rune:rain")
        self.assertEqual(self.apply("chapter1:rune:leaf")["kind"], "mechanism")
        self.assertTrue(self.state["story_flags"]["root_trial"])
