"""Synthetic tests for the blocked mixture analysis."""
import math
from pathlib import Path
from random import Random
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import mixed as m


def fixture():
    rng = Random(913)
    rows = []
    for i in range(150):
        x = [rng.gauss(0, 1) for _ in range(49)]
        x[0] = 0.0
        h = [math.tanh(v) for v in x[:12]]
        z = sum(h)
        rows.append((str(i//3), i, "", "", int(x[1] > 0), x, h, z, 0.0))
    return rows


class Checks(unittest.TestCase):
    def test_frozen_equivalence(self):
        rows = fixture()
        for kind in m.KINDS:
            primal = m.fit(rows[:128], kind)
            data = [r[:6]+([],)+r[7:] for r in rows] if kind == "score" else rows
            dual = m.monitor.ridge(data[:128], "hidden" if kind == "score" else kind)
            for r, ref in zip(rows, data):
                self.assertAlmostEqual(primal(r), dual(ref)[0], places=10)
                self.assertEqual(primal(r), primal(("g", 0, "x", "y", 1-r[4])+r[5:]))

    def test_coupled_by_group(self):
        rows = fixture()
        u = m.uniforms(rows, 1, "test")
        self.assertEqual(u, m.uniforms(rows[::-1], 1, "test")[::-1])
        self.assertEqual(u[::3], u[1::3])
        for j in range(len(rows)):
            path = [m.directions(u, q)[j] for q in m.LEVELS]
            self.assertEqual(path, sorted(path))
            self.assertEqual((path[0], path[-1]), (0, 1))

    def test_service_and_ties(self):
        rows = [(None,)*4+(y, None, None, z) for y, z in
                [(1, 0), (1, -1), (0, 1), (0, -1), (1, 1)]]
        pair = m.counts(rows, [0, 0, 1, 1, 1], [1]*5)
        self.assertEqual(pair, [[2, 2, 1, 2, 1, 0], [3, 2, 1, 1, 0, 1]])
        stats = m.metrics(m.total(pair))
        self.assertEqual(stats["risk"], .5)
        self.assertEqual(stats["served"], 1/3)
        self.assertEqual(stats["false_among_yes"], .5)
        self.assertIsNone(m.metrics([0]*6)["served"])
        self.assertEqual(m.monitor.quota(963), 771)

    def test_masking(self):
        risk = [[90, 72, 0, 1, 1, 0], [10, 8, 4, 4, 0, 0]]
        coverage = [[90, 80, 0, 1, 1, 0], [10, 0, 0, 4, 0, 0]]
        self.assertEqual(m.assess(risk), (True, True, True))
        self.assertEqual(m.assess(coverage), (True, False, True))
        result = m.summary({(0, 0): risk, (1, 0): coverage})
        self.assertEqual(result["seed_range"], [0, .05])
        self.assertEqual(result["draw_range"], [.025, .025])
        self.assertEqual(result["masked_risk"], 1)


if __name__ == "__main__":
    unittest.main()
