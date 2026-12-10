"""Small exhaustive and adversarial checks of the independent price verifier."""
from fractions import Fraction as Q
from itertools import combinations
from math import comb
from pathlib import Path
from random import Random
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import certificates as cv


def brute(c, w, cap, allowance, sure, weights):
    # Enumerate even states that defer a correct item while serving an
    # unread mistake. Explicitly flip subsets instead of using polynomial counts.
    best = Q(0)
    for a in range(min(c, cap)+1):
        for b in range(min(w, cap-a)+1):
            limit = allowance(a+b)
            for i in range(c-a+1):
                for j in range(w-b+1):
                    if sure and j > limit:
                        continue
                    value = Q(a+b+i+j)
                    for s, price in weights.items():
                        failures = 0
                        for changed in combinations(range(c), s):
                            if all(x < a+i for x in changed):
                                failures += j+sum(x >= a for x in changed) > limit
                        value -= price*failures/comb(c, s)
                    best = max(best, value)
    return best


class Tests(unittest.TestCase):
    def test_all_columns(self):
        rng = Random(778)
        for c in range(7):
            for cap in (0, 2):
                for sure in (False, True):
                    for _ in range(3):
                        args = c, 3, cap, lambda d: int(d == 0), sure
                        weights = {s: Q(rng.randrange(16), 3) for s in range(c+1)}
                        offset = brute(*args, weights)
                        cv.dual_check(*args, offset, weights)
                        with self.assertRaises(ValueError):
                            cv.dual_check(*args, offset-Q(1, 100000), weights)

    def test_census_and_tampering(self):
        # One correct item, zero tolerance. Census carries 19/20 mass.
        row = dict(k=1, w=0, limit=0, sure=True, reads="19/20",
                   dual=["0", "0", "1"], lottery=[[1, 0, "1/20"]])
        self.assertEqual(cv.verify(row, False, True), Q(19, 20))
        for edit in (dict(reads="1"), dict(dual=["0", "1", "0"]),
                     dict(dual=["0", "-1", "2"]), dict(lottery=[[1, 0, "1/19"]]),
                     dict(lottery=[[1, 0, "1/20"], [0, 0, "1"]])):
            with self.assertRaises(ValueError):
                cv.verify({**row, **edit}, False, True)

    def test_sure_restriction(self):
        # One wrong item. The ordinary optimum fails on the guess with
        # probability 1/20. Rebranding this certificate as sure must fail.
        row = dict(n=1, m=1, w=1, sure=False, reads="19/20",
                   dual=["0", {"0": "1"}], lottery=[[0, 1, 0, "1/20"]])
        self.assertEqual(cv.verify(row, True, False), Q(19, 20))
        with self.assertRaises(ValueError):
            cv.verify(dict(row, sure=True), True, True)


if __name__ == "__main__":
    unittest.main()
