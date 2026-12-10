"""Offline tests. Run python -I -B test_ranked.py with Python 3.12."""
from fractions import Fraction
from itertools import accumulate, combinations
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import monitor
import ranked
import study


class Review(unittest.TestCase):
    def test_cutoffs_match_full_inversion(self):
        for n in range(1, 21):
            for t in range(n+1):
                bounds = [monitor.audit_upper(n, t, e, Fraction(1, 200))-e
                          for e in range(t+1)]
                for allowance in (0, 1, n//3):
                    cut = ranked.critical(n, t, allowance)
                    self.assertEqual([b <= allowance for b in bounds],
                                     [e <= cut for e in range(t+1)])
        # Exactly 1/200 at n=200, t=1, m=199, e=0. Equality rejects.
        self.assertEqual(ranked.critical(200, 1, 198), 0)

    def test_every_sample_and_actual_read_union(self):
        # Compare to direct inversion and set unions under every sample.
        for errors in ([0]*12, [1]*12, [0, 1]*6, [0]*6+[1]*6, [1]*6+[0]*6):
            unsafe = count = 0
            k = len(errors)
            cumulative = list(accumulate(errors, initial=0))
            for sample in combinations(range(k), 6):
                observed = {i: errors[i] for i in sample}
                allowed, costs = [0], []
                for n in [0] + sorted({-(-j*k//10) for j in range(1, 11)}):
                    seen = set(sample).intersection(range(n))
                    e = sum(errors[i] for i in seen)
                    if n and monitor.audit_upper(n, len(seen), e, Fraction(1, 200))-e <= k//20:
                        allowed.append(n)
                    unread = set(range(n))-seen
                    if sum(errors[i] for i in unread) <= k//20:
                        costs.append(k-len(unread))
                stop = max(allowed)
                self.assertEqual(ranked.choose(k, observed), stop)
                read = set(sample).union(range(stop, k))
                left = sum(errors[i] for i in range(k) if i not in read)
                self.assertEqual(ranked.evaluate(cumulative, observed),
                                 (len(read), left, int(left > k//20), int(len(read) == k),
                                  min(costs)))
                unsafe += int(left > k//20)
                count += 1
            self.assertLessEqual(20*unsafe, count)

    def test_a_rare_violation_is_counted(self):
        # An audit can miss all six errors. The guarantee allows rare failures.
        observed = dict.fromkeys(range(87), 0)
        errors = [0]*94+[1]*6
        self.assertEqual(ranked.choose(100, observed), 100)
        self.assertEqual(ranked.evaluate(list(accumulate(errors, initial=0)), observed)[:3],
                         (87, 6, 1))

    def test_original_ties_and_replay(self):
        rows = [(i, i % 3, None, None, int(i % 4 == 0)) for i in range(11)]
        expected = study.shuffle(rows, "ties/toy")
        # Higher confidence first, stable within ties. Keep ceil(8.8).
        expected.sort(key=lambda r: -r[1])
        target = [r[4] for r in expected[:9]]
        def score(_, r):
            return {name: (0, r[1]) for name in ranked.METHODS}
        with patch.object(monitor, "predict", score):
            self.assertEqual(dict(ranked.releases(rows, None, "toy")),
                             dict.fromkeys(ranked.METHODS, target))
        result = ranked.simulate(target, "toy", 3)
        self.assertEqual(result, ranked.simulate(target, "toy", 3))
        for row in result["budgets"].values():
            self.assertEqual(row["ranked"], [27, 0, 0, 3, 27])
            self.assertEqual(row["ranked"], row["shuffled"])
            self.assertEqual(row["squares"], 0)

    def test_nonzero_allowance_and_unseen_suffix(self):
        # All ten unread prefix items fit within the allowance. Alter unread
        # truths to change losses without changing cost.
        k = 200
        observed = {i: 0 for i in range(90)}
        observed.update({i: 1 for i in range(100, 160)})
        stop = ranked.choose(k, observed)
        self.assertEqual(stop, 160)
        for truth in (0, 1):
            errors = [observed.get(i, truth) for i in range(k)]
            result = ranked.evaluate(list(accumulate(errors, initial=0)), observed)
            self.assertEqual(result[:3], (190, 10*truth, 0))


if __name__ == "__main__":
    unittest.main(verbosity=2)
