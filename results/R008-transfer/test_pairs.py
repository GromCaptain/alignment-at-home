"""Synthetic unit checks for the exploratory pair analysis."""
from itertools import product
from pathlib import Path
from random import Random
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pairs


class TestPairs(unittest.TestCase):
    def test_outcomes(self):
        for y, z, a, b in product((0, 1), repeat=4):
            e = pairs.events(y, z, a-1, b-1)
            self.assertEqual(e["both"], e["original"] and e["revised"])
            self.assertEqual(e["flip"] == (y != z), e["both"] or e["both_wrong"])

    def test_paired_uncertainty(self):
        a = {0: [1, 0], 1: [0, 0]}
        b = {1: [0, 0], 0: [1, 1]}
        d = pairs.compare(dict(premise=a, hypothesis=b))
        self.assertEqual(d["mean"], .25)
        self.assertAlmostEqual(d["family_se"], .25)
        self.assertEqual((d["seed_min"], d["seed_max"]), (0, .5))

    def test_tied_ranking(self):
        self.assertEqual(pairs.triplet([0, 1, 0], [1, 1, -1]), .5)
        self.assertEqual(pairs.triplet([1, 0, 0], [1, 2, 2]), 0)

    def test_bounds(self):
        rng = Random(82)
        for _ in range(100):
            tables = [[(i < 2, rng.randint(-3, 3)) for i in range(5)] for _ in range(7)]
            # Every attainable decision pattern occurs at an integer threshold.
            feasible = [{t for t in range(-3, 5) if all((z >= t) == y for y, z in row)}
                        for row in tables]
            shared = max(sum(t in s for s in feasible) for t in range(-3, 5))
            self.assertEqual(pairs.bounds(tables), (shared/7, sum(map(bool, feasible))/7))


if __name__ == "__main__":
    unittest.main()
