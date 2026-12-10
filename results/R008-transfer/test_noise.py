"""Checks for robust stopping with order-dependent review errors."""
from collections import defaultdict
from fractions import Fraction
from itertools import product
from math import comb
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import noise


class Tests(unittest.TestCase):
    def test_exact_counterexample(self):
        # Independent one-draw recurrence. Miss the first four real errors.
        k, m = 245, 13
        cuts = dict(noise.audit.correction(k, 4))
        active = {0: Fraction(1)}
        failure = 0
        for t in range(1, k+1):
            nxt = defaultdict(Fraction)
            for e, p in active.items():
                for j, count in enumerate([k-t+1-m+e, m-e]):
                    if count == 0:
                        continue
                    weight = p*count/(k-t+1)
                    observed = max(0, e+j-4)
                    if observed <= cuts.get(t, -1):
                        if m-observed > k//20:
                            failure += weight
                    else:
                        nxt[e+j] += weight
            active = nxt
        self.assertFalse(active)
        self.assertEqual(failure, noise.counterexample())
        self.assertGreater(failure, Fraction(1, 20))

    def test_sharp_costs(self):
        # All true streams, all corruption masks, including anticipatory ones.
        looks = [(1, -1), (2, 0), (3, 2), (5, 3), (6, 6)]
        for r in range(3):
            cuts = [list(noise.boundaries(looks, r, m))
                    for m in ("earliest", "clean", "latest")]
            for truth in product((0, 1), repeat=6):
                stops = []
                for mask in product((0, 1), repeat=6):
                    if sum(mask) > r:
                        continue
                    seen = [x ^ y for x, y in zip(truth, mask)]
                    stops.append(next(t for t, c in looks
                                      if noise.stop(t, sum(seen[:t]), c, r)))
                actual = [min(stops), stops[0], max(stops)]
                derived = [next(t for t, c in run if sum(truth[:t]) <= c)
                           for run in cuts]
                self.assertEqual(actual, derived)

    def test_residual_bound(self):
        for k, r in [(21, 1), (55, 1), (80, 2)]:
            looks = noise.audit.correction(k, r)
            # Even an order-dependent stop using any passing look is protected.
            for total in range(k+1):
                bad = 0
                for t, cut in looks:
                    for e in range(max(0, t+total-k), min(total, cut)+1):
                        if total-e+r > k//20:
                            bad += comb(total, e)*comb(k-total, t-e)*comb(k, total)//comb(k, t)
                self.assertLessEqual(20*bad, comb(k, total))


if __name__ == "__main__":
    unittest.main()
