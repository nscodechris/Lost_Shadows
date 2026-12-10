import unittest
from copy import deepcopy
from engine import puzzles, world
from engine.rules import create_adventure
from game import reward_ui, scene_ui

class RewardUI313Tests(unittest.TestCase):
    def setUp(self):
        self.before=puzzles.enable(create_adventure())
        world.move(self.before,'crossing')
    def test_combine_reward_only_new_item(self):
        self.before['puzzle_data']={'items':['rectangle_half','triangle_half'],'seen':{},'clues':{}}
        after=deepcopy(self.before)
        after['puzzle_data']['items']=['serpent_key']
        snapshot=deepcopy(after)
        rewards=reward_ui.discoveries(self.before,after,'puzzle:combine:rectangle_half:triangle_half')
        self.assertEqual([x['key'] for x in rewards],['serpent_key'])
        self.assertEqual(rewards[0]['art'],'clue-serpent-key.webp')
        self.assertEqual(after,snapshot)
    def test_no_duplicate_chest_reward(self):
        after=deepcopy(self.before)
        after['inventory']['potion']+=2
        after['chest_result']={'kind':'potion','quantity':2}
        self.assertEqual(reward_ui.discoveries(self.before,after,'open_chest'),[])
    def test_exploration_gain_and_no_purchase(self):
        after=deepcopy(self.before)
        after['inventory']['potion']+=2
        after['gil']+=150
        self.assertEqual([x['quantity'] for x in reward_ui.discoveries(self.before,after,'search:closet')],[2,150])
        self.assertEqual(reward_ui.discoveries(self.before,after,'buy:potion'),[])
    def test_battle_not_duplicated(self):
        after=deepcopy(self.before)
        after['phase']='victory'
        after['gil']+=300
        self.assertEqual(reward_ui.discoveries(self.before,after,'attack'),[])
    def test_wallet_uses_actual_saved_values(self):
        after=deepcopy(self.before)
        after['gil']+=300
        v=scene_ui.victory(self.before,after)
        self.assertEqual(v['gil_before'],self.before['gil'])
        self.assertEqual(v['gil_after'],after['gil'])
        self.assertEqual(v['gil'],300)
    def test_clues_show_sources_only_after_discovery(self):
        self.assertEqual(reward_ui.clue_cards(self.before),[])
        self.before['story_flags']={'rumor':'rumor'}
        cards=reward_ui.clue_cards(self.before)
        self.assertEqual(cards[0]['lead'],'The Alley')
        self.assertNotIn('Tall trees',cards[0]['text'])
        self.before['story_flags']['rumor']='Tall trees blooms in winter'
        self.assertEqual(reward_ui.clue_cards(self.before)[0]['lead'],'Eastern Forest')
    def test_shop_catalogue_and_exit_available_without_fallback(self):
        world.move(self.before,'item_shop')
        pts,rest=scene_ui.context('item_shop','town',world.options(self.before),puzzles.context(self.before,'item_shop'),True)
        self.assertTrue(any(x.get('panel')=='catalogue-panel' for x in pts))
        self.assertTrue(any(x.get('action')=='back_town' for x in pts))
        self.assertEqual(rest,[("story:talk:supplies","Ask Lisa about supplies")])
