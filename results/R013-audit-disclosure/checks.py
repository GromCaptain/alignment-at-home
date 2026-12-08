# SPDX-License-Identifier: Apache-2.0
"""Run with python -I -B checks.py from the reviewed results directory."""
from collections import defaultdict
from fractions import Fraction as Q
from itertools import combinations, product, islice
from math import ceil, comb
from pathlib import Path
from random import Random
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
from game import (batches, durable_batch_value, immediate, lagged, optimal,
                  optimal_law, uniform, value)
from rolling import minimum_lag, schedules
from frontier import plan
from horizon import draw, ratio, steps, timing_bounds, uniform_factor


def audit(rows, n, k, lag):
    """Check all information sets from raw bit strings, in integer weights."""
    from math import lcm
    assert rows and sum(w for _, w in rows) == 1
    assert len(set(x for x, _ in rows)) == len(rows)
    scale = lcm(*(w.denominator for _, w in rows))
    residual = defaultdict(int)
    for x, w in rows:
        assert w > 0 and len(x) == n and set(x) <= {0, 1} and sum(x) == k
        count = int(w * scale)
        for t, bit in enumerate(x):
            key = t, x[:max(0, t - lag)]
            residual[key] += (n * bit - k) * count
    return len(residual), all(r == 0 for r in residual.values())


def stops(rows, visible, t=0):
    """List distinct stopping plans on positive histories including abstention.

    A vector maps each schedule in input order to the first invalid index,
    or n. Enumerate without the Bellman optimization in game.value.
    """
    if t == len(visible):
        yield (t,) * len(rows)
        return
    groups = defaultdict(list)
    for i, x in enumerate(rows):
        groups[x[:visible[t]]].append(i)
    choices = []
    for group in groups.values():
        sub = [rows[i] for i in group]
        choices.append([(t,) * len(sub), *stops(sub, visible, t + 1)])
    for parts in product(*choices):
        plan = [None] * len(rows)
        for group, part in zip(groups.values(), parts):
            for i, when in zip(group, part):
                plan[i] = when
        yield tuple(plan)


def partitions(n):
    if n == 0:
        yield ()
    for i in range(1, n + 1):
        for rest in partitions(n - i):
            yield (i,) + rest


def tree_ratio(u, v, outside):
    """Direct integer recurrence from Lean book_value, no binomial sums."""
    a, b = outside.numerator, outside.denominator
    weights = [a**j for j in range(v+1)]
    if not u:
        return outside if not v else Q(0)
    for _ in range(u):
        target = b*a*weights[v]
        weights[0] *= b
        for j in range(1, v+1):
            weights[j] = a*(weights[j]+weights[j-1])
    return Q(target, b*weights[v])


class Checks(unittest.TestCase):
    def test_examples(self):
        u, b = uniform(4, 2), [((1, 1, 0, 0), Q(1, 2)), ((0, 0, 1, 1), Q(1, 2))]
        half = Q(1, 2)
        for law, now in [(u, half), (b, 0)]:
            self.assertEqual(value(law, range(4)), now)
            self.assertEqual(value(law, [0] * 4), half)
            self.assertEqual(value(law, [4] * 4), 0)
        self.assertEqual(value(uniform(2, 1), range(2)), half)
        self.assertEqual(value(uniform(2, 1), [0, 0]), half)
        self.assertEqual(value(uniform(2, 1), [2, 2]), 0)
        self.assertEqual(value(u, lagged(4, 1), half), Q(5, 12))
        self.assertEqual(immediate(4, 2, half), Q(4, 11))
        self.assertEqual(immediate(4, 2, Q(4, 11)), Q(76, 257))
        self.assertEqual(durable_batch_value((1, 3), 2), Q(1, 3))

    def test_all_plans(self):
        # Announcing all six schedules creates 5^6 distinct plans.
        total = 0
        for n in range(1, 5):
            for k in range(n + 1):
                u = uniform(n, k)
                rows = [x for x, _ in u]
                for obs in [*map(batches, partitions(n)), [n] * n, lagged(n, 1)]:
                    plans = list(stops(rows, obs))
                    total += len(plans)
                    self.assertEqual(len(set(plans)), len(plans))
                    for c in [Q(1), Q(2, 5)]:
                        costs = [sum(x[t] if t < n else c for x, t in zip(rows, plan))
                                 for plan in plans]
                        self.assertEqual(value(u, obs, c), Q(min(costs), len(rows)))
        print("plans across cases", total)

    def test_uniform_repetition(self):
        for n in range(1, 9):
            for k in range(n + 1):
                p, law = Q(k, n), uniform(n, k)
                for c in [Q(0), Q(1, 7), p, Q(1)]:
                    self.assertEqual(value(law, range(n), c), p * c)
                    self.assertEqual(value(law, [0] * n, c), min(p, c))
                # Reuse after revealing the first draw gives advance knowledge.
                self.assertEqual(value(law, [n] * n), int(k == n))

    def test_optimized_batches(self):
        cases = 0
        for n in range(1, 7):
            for k in range(n + 1):
                for ds in partitions(n):
                    limit = durable_batch_value(ds, k)
                    self.assertEqual(limit == Q(k, n), all(d*k % n == 0 for d in ds))
                    for c in {Q(1), Q(3, 7), limit, (limit + 1) / 2}:
                        v = optimal(ds, k, c)[0]
                        law = optimal_law(ds, k, c)
                        self.assertEqual(sum(w for _, w in law), 1)
                        self.assertTrue(all(sum(x) == k and w > 0 for x, w in law))
                        self.assertEqual(value(law, batches(ds), c), v)
                        self.assertEqual(v == c, c <= limit)
                        if c == 1:
                            self.assertEqual(v, Q(k, n))
                        if len(ds) == n and c:
                            self.assertEqual(v, immediate(n, k, c))
                        cases += 1
        print("batch optimizations", cases)

    def test_exact_rolling(self):
        cases = paths = nodes = 0
        for n in range(1, 17):
            for k in range(n + 1):
                lag = minimum_lag(n, k)
                law = list(schedules(n, k))
                count, ok = audit(law, n, k, lag)
                self.assertTrue(ok, (n, k))
                cases += 1
                paths += len(law)
                nodes += count
                if lag:
                    # An earlier deadline fails for this law. Independently
                    # find the obstructing prefix length for ANY candidate.
                    self.assertFalse(audit(law, n, k, lag - 1)[1])
                    p = Q(min(k, n-k), n)
                    need = max(ceil(t*p) - t*p for t in range(n))
                    self.assertLess((lag - 1)*p, need)
                    self.assertLessEqual(need, lag*p)
                if n <= 10:
                    p = Q(k, n)
                    self.assertEqual(value(law, lagged(n, lag)), p)
                    self.assertEqual(value(law, lagged(n, lag), p), p)
                    if lag:
                        self.assertLess(value(law, lagged(n, lag-1), p), p)
        print("rolling cases, schedules, decision histories", cases, paths, nodes)

    def test_draw_mode(self):
        rng = Random(90210)
        for n in range(1, 11):
            for k in range(n + 1):
                support = dict(schedules(n, k))
                for _ in range(8):
                    x, w = next(schedules(n, k, rng))
                    self.assertIn(x, support)
                    self.assertEqual(w, 1)
        for n, k in [(5000, 100), (5001, 2500), (5003, 1733), (5003, 3270)]:
            x, _ = next(schedules(n, k, rng))
            self.assertEqual((len(x), sum(x)), (n, k))
        self.assertEqual(minimum_lag(5000, 100), 49)

    def test_adjacent_deadlines(self):
        self.assertEqual(minimum_lag(5, 2), 2)
        self.assertEqual(minimum_lag(8, 3), 3)
        self.assertEqual(value(uniform(5, 2), lagged(5, 2), Q(2, 5)), Q(8, 25))
        # Fixed, individually equal marginals can still leak everything.
        law = [((1, 1, 0, 0), Q(1, 2)), ((0, 0, 1, 1), Q(1, 2))]
        self.assertTrue(audit(law, 4, 2, 3)[1])
        self.assertFalse(audit(law, 4, 2, 1)[1])

    def test_sparse_frontier(self):
        # Check the concatenated law against actual rolling histories,
        # including the intervals that straddle a piece boundary.
        cases = 0
        for n in range(1, 13):
            for k in range(n//2+1):
                for lag in range(n):
                    s, pieces = plan(n, k, lag)
                    if not s:
                        self.assertGreater(n, k*(lag+1))
                        continue
                    law = [((), Q(1))]
                    for m, j in pieces:
                        law = [(x+y, a*b) for y, b in schedules(m, j)
                               for x, a in law]
                    self.assertTrue(all(len(x) == n and sum(x) == k for x, _ in law))
                    self.assertEqual(value(law, lagged(n, lag), s), s)
                    self.assertLess(value(law, lagged(n, lag), s+Q(1, 1000)),
                                    s+Q(1, 1000))
                    cases += 1
        print("positive concatenated designs", cases)

    def test_early_release_certificate(self):
        # Score the mixed rule against every schedule, using its actual
        # check bits. A uniform slot in the other block contributes k/n.
        cases = 0
        for n in range(2, 11):
            for k in range(1, n):
                p = Q(k, n)
                for t in range(1, n):
                    b = int(t*p)
                    for h in range(t, n):
                        d, r = b+1-h*p, t*p-b
                        if d <= 0 or r <= 0:
                            continue
                        z = t*d+n-h
                        for x, _ in uniform(n, k):
                            score = d*sum(x[:t])
                            score += sum(x[h:]) if sum(x[:t]) > b else (n-h)*p
                            self.assertLessEqual(score/z, p-d*r/z)
                            cases += 1
        print("pointwise mixed bounds", cases)

    def test_group_reduction(self):
        # Optimize the stronger full-group feedback game separately and
        # expand its law into actual positions, including a short last group.
        rng = Random(31)
        cases = 0
        for n in range(2, 10):
            for w in range(1, n):
                ds = (w,)*(n//w) + ((n % w,) if n % w else ())
                m = len(ds)
                for k in range(1, m):
                    p = Q(k, n)
                    if w*p >= 1:
                        continue
                    c = p
                    for lo, hi in islice(steps(n, k, w), 3):
                        self.assertLessEqual(lo, c)
                        self.assertLessEqual(c, hi)
                        group_law = optimal_law((1,)*m, k, w*c)
                        law = []
                        for groups, weight in group_law:
                            rows = [((), weight)]
                            for d, j in zip(ds, groups):
                                rows = [(x+y, a*b) for x, a in rows
                                        for y, b in uniform(d, j)]
                            law.extend(rows)
                        bound = immediate(m, k, w*c)/w
                        self.assertEqual(ratio(m, k, w*c)/w, bound)
                        self.assertEqual(value(law, lagged(n, w-1), c), bound)
                        self.assertIn(draw(n, k, w, c, rng), dict(law))
                        self.assertEqual(value(uniform(n, k), lagged(n, w-1), c),
                                         c*uniform_factor(n, k, w))
                        c = bound
                        cases += 1
        print("group comparisons", cases)
        self.assertEqual(sum(draw(5000, 100, 49, Q(19, 1000), rng)), 100)

    @staticmethod
    def timing_game(w, count, calendar):
        # Direct decision tree. Keep arrival dates and bits. The normal
        # disclosure of bit j is before decision j+w.
        n = w*count
        worlds = []
        for groups in product(uniform(w, 1), repeat=count):
            x = sum((g for g, _ in groups), ())
            worlds.extend((x, early, prob/w**count)
                          for early, prob in calendar if prob)

        def risk(t, rows):
            if t == n:
                return sum(mass for _, _, mass in rows)
            groups = defaultdict(list)
            for x, early, mass in rows:
                signal = tuple((j, x[j], early[j]) for j in range(t)
                               if j+w-early[j] <= t)
                groups[signal].append((x, early, mass))
            return sum(min(sum(m*x[t] for x, _, m in part),
                           risk(t+1, part)) for part in groups.values())

        return risk(0, worlds)

    def test_occasional_early_bit(self):
        for w, count in [(2, 3), (3, 2)]:
            n = w*count
            for eps in [Q(0), Q(1, 10), Q(1)]:
                law = [(e, eps**sum(e)*(1-eps)**(n-sum(e)))
                       for e in product((0, 1), repeat=n)]
                self.assertEqual(self.timing_game(w, count, law),
                                 timing_bounds(w, count, eps)[1])

    def test_dependent_timing(self):
        for w, count in [(2, 4), (3, 3)]:
            n, m = w*count, count-1
            for eps in [Q(1, 10), Q(1, 2), Q(2, 3)]:
                worst, _, best = timing_bounds(w, count, eps)
                together = [((0,)*n, 1-eps), ((1,)*n, eps)]
                spread = []
                j, tail = divmod(m*eps, 1)
                for size, chance in [(j, 1-tail), (j+1, tail)]:
                    if not chance:
                        continue
                    for subset in combinations(range(m), size):
                        for other, prob in enumerate([1-eps, eps]):
                            bits = tuple(int(i//w in subset) if i % w == 0 and
                                         i//w < m else other for i in range(n))
                            spread.append((bits, prob*chance/comb(m, size)))
                for law, expected in [(together, best), (spread, worst)]:
                    self.assertEqual(sum(mass for _, mass in law), 1)
                    for i in range(n):
                        self.assertEqual(sum(bits[i]*mass for bits, mass in law), eps)
                    self.assertEqual(self.timing_game(w, count, law), expected)

    def test_large_bound_from_tree(self):
        for u, v in product(range(6), repeat=2):
            if u+v:
                c = Q(13, 19)
                self.assertEqual(tree_ratio(u, v, c), immediate(u+v, u, c))
        # A different precision and recurrence. Exact enclosure by monotonicity.
        scale = 10**18
        lo = hi = Q(1, 50)
        for blocks in range(1, 451):
            if blocks == 100:
                self.assertGreater(lo, Q(18380274167, 10**12))
                self.assertLess(hi, Q(18380274168, 10**12))
                self.assertLess(Q(1, 50)*(1-Q(1, 50000))**9999, lo)
            if blocks == 449:
                self.assertGreaterEqual(lo, Q(18, 1000))
            if blocks == 450:
                self.assertLess(hi, Q(18, 1000))
                break
            lo = Q(int(scale*tree_ratio(100, 3, 49*lo)/49), scale)
            hi = Q(ceil(scale*tree_ratio(100, 3, 49*hi)/49), scale)


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O so all assertions are active")
    unittest.main(verbosity=2)
