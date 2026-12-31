import unittest

from game import Game
from puzzle import START


class GameTests(unittest.TestCase):
    def setUp(self):
        self.game = Game()

    def test_same_tile_cancels_selection_without_moving(self):
        self.game.choose(2)
        self.assertEqual(self.game.selected, 2)
        self.game.choose(2)
        self.assertIsNone(self.game.selected)
        self.assertEqual(self.game.order, START)
        self.assertEqual(self.game.moves, 0)

    def test_undo_reverses_swaps_and_clears_pending_selection(self):
        self.game.choose(0)
        self.assertEqual(self.game.choose(3), (0, 3))
        first_order = ("Bell", "Leaf", "Sun", "Kite", "Moon", "Star")
        self.assertEqual(self.game.order, first_order)
        self.game.choose(1)
        self.game.choose(5)
        self.game.choose(3)
        self.assertEqual(self.game.undo(), (1, 5))
        self.assertIsNone(self.game.selected)
        self.assertEqual(self.game.order, first_order)
        self.assertEqual(self.game.moves, 1)
        self.game.undo()
        self.assertIsNone(self.game.undo())
        self.assertEqual(self.game.order, START)
        self.assertEqual(self.game.moves, 0)

    def test_restart_restores_the_whole_level(self):
        self.game.choose(0)
        self.game.choose(5)
        self.game.choose(1)
        self.game.restart()
        self.assertIsNone(self.game.selected)
        self.assertIsNone(self.game.undo())
        self.assertEqual(self.game.order, START)
        self.assertEqual(self.game.moves, 0)

    def test_five_swaps_can_add_one_clue_each_and_win(self):
        for move, (a, b) in enumerate([(0, 3), (1, 3), (0, 2), (3, 5), (4, 5)], 1):
            before = self.game.results
            self.game.choose(a)
            self.game.choose(b)
            self.assertEqual(self.game.moves, move)
            self.assertEqual(sum(self.game.results), move)
            self.assertTrue(all(not old or new for old, new in zip(before, self.game.results)))
            self.assertEqual(self.game.won, move == 5)
        self.game.choose(0)
        self.assertIsNone(self.game.selected)
        self.game.undo()
        self.assertFalse(self.game.won)
        self.assertEqual(self.game.moves, 4)
