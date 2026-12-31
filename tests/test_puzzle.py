import unittest
from itertools import permutations

from puzzle import CLUES, START, analyze, evaluate


class PuzzleTests(unittest.TestCase):
    def test_start_has_six_distinct_tiles_and_no_matching_clues(self):
        self.assertEqual(len(START), 6)
        self.assertEqual(len(set(START)), 6)
        self.assertEqual(evaluate(START), (False,) * 5)

    def test_unique_solution_and_cumulative_counts(self):
        counts, solutions = analyze()
        self.assertEqual(counts, (720, 48, 12, 4, 2, 1))
        self.assertEqual(solutions, [("Sun", "Kite", "Bell", "Star", "Leaf", "Moon")])

    def test_every_clue_is_necessary(self):
        results = [evaluate(order) for order in permutations(START)]
        for i, clue in enumerate(CLUES):
            with self.subTest(clue=clue.text):
                remaining = sum(all(row[:i] + row[i + 1:]) for row in results)
                self.assertGreater(remaining, 1)
