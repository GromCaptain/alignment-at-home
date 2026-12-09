# SPDX-License-Identifier: Apache-2.0
"""Additional offline checks on the inversion and prepared-pool replay."""
from fractions import Fraction
from math import comb
from pathlib import Path
import re
import runpy
import sys
import unittest

HERE = Path(__file__).resolve().parent
r, p, f = [runpy.run_path(str(HERE / name)) for name in
           ("reconstruct.py", "pool.py", "feedback.py")]
pdf = Path(sys.argv.pop(1))


class Checks(unittest.TestCase):
    def test_marker_translations(self):
        # A second encoding in the same form. Marker offsets accumulate.
        lines = r["figure"](pdf)
        for marker, count, wins, passes in [(3, 4, 1847, 4825713), (5, 3, 1836, 5175022)]:
            offsets = re.findall(r"1 0 0 1 ([-\d.]+) ([-\d.]+) cm /M" + str(marker) + r" Do",
                                 "\n".join(lines))
            x, y = [sum(map(Fraction, col)) for col in zip(*offsets[:count])]
            # Interior ticks, using 0.80 and 0.95 on x and 0.7 and 0.9 on y.
            s = (800 + 150 * (x*10**6-493563857)/(595350964-493563857))/1000
            v = (7 + 2 * (y*10**6-123983520)/(199487840-123983520))/10
            self.assertLess(abs(2000*s-wins), Fraction(1, 1000))
            self.assertLess(abs(10**7*(321+483*v)/1500-passes), Fraction(1, 20))

    def test_limits_with_integer_tails(self):
        # Bracket floating-point inversions using exact binomial probabilities.
        n = 2000
        den = 10**7
        for k, divisor in [(1836, 40), (1847, 40), (1836, 180), (1912, 180)]:
            lower = r["lower_limit"](k, alpha=1/divisor)
            a = int(lower*den)
            for x, above in [(a, False), (a+1, True)]:
                num = sum(comb(n, i)*x**i*(den-x)**(n-i) for i in range(k, n+1))
                self.assertEqual(num*divisor >= den**n, above)

    def test_diagnostic_quantile(self):
        # Exact rational first tail via a recurrence in descending powers.
        n, k = 4999, 2581
        a, b = 67, 58  # 804/1500 = 67/125
        term = b**n
        numerator = term
        for i in range(k):
            term, rem = divmod(term*(n-i)*a, (i+1)*b)
            self.assertEqual(rem, 0)
            numerator += term
        prob = Fraction(numerator, 125**n)
        self.assertTrue(Fraction(274859, 10**8) < prob < Fraction(274860, 10**8))
        for x in (274859, 274860):
            den = 10**8
            def cdf(j):
                return Fraction(sum(comb(2000, i)*x**i*(den-x)**(2000-i)
                                    for i in range(j+1)), den**2000)
            self.assertTrue(cdf(9) < Fraction(39, 40) <= cdf(10))

    def test_alarms(self):
        # Compare with direct integer arithmetic at short, middle and end prefixes.
        for n in (1, 11, 100, 2000, 5000):
            j = p["first_alarm"](n)
            def quiet(k):
                cdf = sum(comb(n, i)*10**i*489**(n-i) for i in range(k))
                return 100*cdf <= 97*499**n
            self.assertTrue(quiet(j-1))
            self.assertFalse(quiet(j))

    def test_full_witness(self):
        alarm = [p["first_alarm"](n) for n in range(1, 5001)]
        cut = p["cutoffs"](804)
        self.assertEqual((cut[11], cut[-1]), (2, 2582))
        for i, trace in enumerate(p["demo"](cut, alarm)):
            safe, *_ = f["replay"](f["Round"](*row) for row in trace["rounds"])
            self.assertEqual(safe, dict(zero=True, candidate=bool(i),
                                        submitted=not i, one=False))

    def test_threshold_ties_and_temporary_alarm(self):
        # An above-base observation on a free audit can suppress later releases
        # until its upper tail grows. Equal-to-threshold is sufficient to defer.
        item = p["Item"]
        pool = [item(0, 0, 0, 0, 1, 0, 0, 1, 1, 1),
                item(0, 1499, 1, 0, 1, 0, 0, 1, 1, 1),
                item(0, p["threshold"](.2), 0, 0, 1, 0, 0, 1, 1, 1)]
        alarm = [p["first_alarm"](n) for n in range(1, 5001)]
        cut = p["cutoffs"](804)
        indices = [1]*5 + [0]*995 + [2] + [0]*3999
        rows = p["reduce_stream"](pool, indices, p["threshold"](.2), cut, alarm)["rounds"]
        self.assertEqual(rows[10][0], 5001)
        self.assertEqual(rows[999][0], cut[999])
        self.assertEqual(rows[1000][0], 5001)
        self.assertEqual(rows[1001][0], cut[1001])
        self.assertEqual(sum(row[5] for row in rows), 110)

    def test_draws_and_rejections(self):
        item = p["Item"]
        pool = ([item(1, 0, 0, 0, 1, 0, 0, 1, 1, 1)]*71 +
                [item(0, 0, 0, 0, 1, 0, 0, 1, 1, 1)]*1429)
        for fixed in (None, 0, 6):
            sizes = set()
            for draw in p["samples"](pool, 12, 24, fixed):
                rare = [i for i in draw if i < 71]
                self.assertEqual(len(draw), 5000)
                self.assertEqual(len(rare), len(set(rare)))
                sizes.add(len(rare))
            self.assertTrue(len(sizes) > 1 if fixed is None else sizes == {fixed})
        with self.assertRaises(ValueError):
            p["reduce_stream"](pool, [0]*5000, 0, [0]*5000, [1]*5000)
        with self.assertRaises(ValueError):
            p["reduce_stream"](pool, [71]*4999, 0, [], [])
        with self.assertRaises(ValueError):
            f["Round"](1, 0, 1, 0, 0, 0)


if __name__ == "__main__":
    unittest.main()
