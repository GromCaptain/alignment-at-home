"""Synthetic invariants for the frozen search and exploratory accounting."""
from pathlib import Path
from random import Random
import json
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import discovery as d
import subgroups as s


def example(i):
    p = ("They run" if i % 2 else "Men run") + str(i)
    h = ("Someone runs," if i % 4 >= 2 else "Someone runs") + str(i)
    return str(i), p, h, int(i % 4 != 3), 1.0


class Checks(unittest.TestCase):
    def test_interaction_and_replay(self):
        train = list(map(example, range(128)))
        test = list(map(example, range(200, 400)))
        fit = d.discover(train)
        self.assertEqual(fit, d.discover(train[::-1]))
        out = d.evaluate(json.loads(json.dumps(fit)), test)
        self.assertEqual(out, d.evaluate(fit, test[::-1]))
        self.assertEqual(out["rule"]["precision"], 1)
        self.assertEqual(out["rule"]["recall"], 1)
        self.assertEqual(out["rule"]["veto_accuracy"], 1)
        self.assertEqual(out["single"]["precision"], 0.5)
        self.assertEqual(d.compare(fit, fit, test)["rule"]["recall_delta"], [0, 0])
        self.assertEqual(s.excess(test, fit), 187.5)
        groups, stats, vectors = s.row_control(test, fit, "rule")
        self.assertEqual(sum(vectors["margin"]), stats["caught"]-out["rule"]["margin"]["caught"])
        self.assertEqual(vectors["margin"], vectors["sign"])
        runs = [(groups, stats, vectors)]
        self.assertEqual(s.change(runs, runs), [0, 0])

    def test_undefined_and_small(self):
        fit = d.discover([])
        self.assertIsNone(d.evaluate(fit, [])["rule"]["lift"])
        rows = list(map(example, range(6)))
        self.assertEqual(d.discover(rows)["rule"]["terms"], [])
        with self.assertRaises(ValueError):
            d.discover(rows*2)
        with self.assertRaises(ValueError):
            d.discover([("a", "", "", 1, float("nan"))])
        self.assertEqual(d._stats([True, True], [True, False], [True, True])["veto_accuracy"], .5)

    def test_sign_matching(self):
        order = [0, 1, 2, 3, 4]
        positive = [True, True, False, False, False]
        flags = [False, True, False, True, False]
        self.assertEqual(s.matched(order, positive, flags, False), [1, 1, 0, 0, 0])
        self.assertEqual(s.matched(order, positive, flags, True), [1, 0, 1, 0, 0])

    def test_cluster_and_seed_dependence(self):
        groups = ["a", "a", "b", "b"]
        v = [1, 1, 0, 0]
        self.assertEqual(s.group_summary(groups, [v]*10), [500, 500])
        self.assertEqual(s.group_summary(groups, [v, [-x for x in v]]), [0, 0])
        self.assertEqual(s.group_summary(["a"]*4, [v]), [500, None])

    def test_permutation_and_support(self):
        rows = [(str(i//2), "", "", int(i % 3 == 0), i % 5-2) for i in range(120)]
        train, rest, reps = s.split(rows, "fixture")
        self.assertEqual((len(train), len(rest), len(reps)), (20, 80, 40))
        self.assertFalse({r[0] for r in train} & {r[0] for r in rest})
        fake = s.placebo(train, Random(0))
        self.assertEqual(d._data(fake)[2], d._data(train)[2])
        self.assertEqual(sum(d._data(fake)[1]), sum(d._data(train)[1]))
        self.assertNotEqual(d._data(fake)[1], d._data(train)[1])


if __name__ == "__main__":
    unittest.main()
