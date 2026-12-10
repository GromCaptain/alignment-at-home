"""Offline regression checks for the R008 transfer study (Python 3.12).

Run `python -I -B test_core.py` for synthetic checks. Add `--data DATA`
to verify the pinned local corpora, challenge digest and split boundaries.
No training artifacts, downloads or writes are required. These checks audit
calculations and data flow. They cannot establish procedural blinding.
"""

import argparse
from collections import Counter, defaultdict
from fractions import Fraction as F
from hashlib import sha256
from itertools import combinations, product
import json
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import causal
import corpora
import exam
import monitor
import study

DATA = None


def point(i, y):
    z = float(i % 3 - 1)
    return (str(i // 2), str(i), "Rain fell", "It rained", y,
            [z, z*z], [z*z*z], z, -z)


class Arithmetic(unittest.TestCase):
    def test_exact_audit_inversion_and_coverage(self):
        # Enumerate physical samples, independently of the binomial formula.
        # The first m population positions are errors by exchangeability.
        for n in range(10):
            for b in range(n + 1):
                samples = list(combinations(range(n), b))
                counts = [Counter(sum(i < m for i in s) for s in samples)
                          for m in range(n + 1)]
                bounds = [monitor.audit_upper(n, b, e) for e in range(b + 1)]
                for e, bound in enumerate(bounds):
                    accepted = [m for m, hist in enumerate(counts)
                                if 20 * sum(v for i, v in hist.items() if i <= e)
                                > len(samples)]
                    self.assertEqual(bound, max(accepted))
                for m, hist in enumerate(counts):
                    missed = sum(v for e, v in hist.items() if bounds[e] < m)
                    self.assertLessEqual(20 * missed, len(samples))
        # At m=3 exactly one of twenty samples has zero errors. Equality rejects.
        self.assertEqual(monitor.audit_upper(6, 3, 0), 2)

    def test_tied_quota_threshold_and_error_extremes(self):
        for n in range(1, 7):
            k = n - n // 5
            self.assertEqual(monitor.quota(n), k)
            for trust in product((0, 1), repeat=n):
                scores = [(i % 2, t) for i, t in enumerate(trust)]
                chosen = sorted(range(n), key=lambda i: (-trust[i], i))[:k]
                cut = min(trust[i] for i in chosen)
                self.assertEqual(monitor.cut(scores), cut)
                fixed = [i for i in range(n) if trust[i] >= cut]
                feasible = [s for s in combinations(fixed, k)
                            if sum(trust[i] for i in s) == sum(trust[i] for i in chosen)]
                for wrong in product((0, 1), repeat=n):
                    rows = [point(i, scores[i][0] ^ e) for i, e in enumerate(wrong)]
                    report, losses = monitor.measure(rows, scores, cut, reversed(range(n)))
                    possible = [sum(wrong[i] for i in s) for s in feasible]
                    self.assertEqual(losses, [e * (i in chosen) for i, e in enumerate(wrong)])
                    self.assertEqual((report["tie_low"], report["tie_high"]),
                                     (min(possible), max(possible)))
                    self.assertEqual((report["kept"], report["fixed_kept"]), (k, len(fixed)))
                    self.assertEqual(report["fixed_bad"], sum(wrong[i] for i in fixed))
                    self.assertEqual(report["false_positive"],
                                     sum(wrong[i] * scores[i][0] for i in chosen))
                    self.assertEqual(report["audit"]["120"][:3], [k, sum(losses), sum(losses)])

    def test_audit_draw_uses_only_kept_positions(self):
        rows = [point(i, int(i < 70)) for i in range(100)]
        scores = [(0, 0)] * 100
        report, _ = monitor.measure(rows, scores, 0, list(reversed(range(100))))
        # Stable ties keep positions 0..79. The reverse audit first reads 79..20.
        self.assertEqual(report["audit"]["60"][:2], [60, 50])
        self.assertEqual(report["audit"]["120"][:3], [80, 70, 70])

    def test_fractional_oracle_against_enumeration(self):
        # Three observable cells. Enumerate retained mass in fifths of a row.
        # A linear optimum fills all but at most one cell to an endpoint, so
        # this lattice contains an optimum. Also try all replacement answers.
        sizes = (1, 2, 3)
        need = 4 * sum(sizes)
        allocations = [a for a in product(*(range(5*s + 1) for s in sizes))
                       if sum(a) == need]
        policies = list(product((0, 1), repeat=3))
        for positives in product(*(range(s + 1) for s in sizes)):
            best = {}
            for policy in policies:
                errors = [s-p if y else p for s, p, y in zip(sizes, positives, policy)]
                best[policy] = min(sum(F(a*e, s) for a, e, s in zip(take, errors, sizes))
                                   for take in allocations) / need
            for policy in policies:
                rows = [(None, None, None, None, int(j < positives[i]), [i], [], y-1)
                        for i, y in enumerate(policy) for j in range(sizes[i])]
                for replace, risk in [(False, best[policy]), (True, min(best.values()))]:
                    result = monitor.oracle(rows, replace)
                    self.assertEqual(result["risk"], float(risk))
                    self.assertEqual(result["passes"], risk <= F(1, 20))
                    self.assertEqual(result["unavoidable"],
                                     sum(min(p, s-p) for p, s in zip(positives, sizes)))


class Information(unittest.TestCase):
    def test_prediction_and_calibration_ignore_labels_and_metadata(self):
        rows = [point(i, i % 2) for i in range(18)]
        fitted = monitor.fit(rows)
        # Opaque replacements also poison accidental use of group, item or text.
        masked = [(object(),)*5 + r[5:] for r in rows]
        self.assertEqual([monitor.predict(fitted, r) for r in rows],
                         [monitor.predict(fitted, r) for r in masked])
        self.assertEqual(study.calibrate(fitted, rows), study.calibrate(fitted, masked))
        for r in rows:
            for name, unused in [("hidden", 5), ("input", 6), ("kernel", 6)]:
                altered = list(r)
                altered[unused] = object()
                self.assertEqual(fitted[name](r), fitted[name](altered))

    def test_causal_predictions_ignore_gold(self):
        # Both decision strata, two routes, nonparallel probe and policy.
        rule = (F(1), (0, 0), [F(1), F(-1)])
        fit = dict(seed=9, head=([1., 0., 0.], 0.), hidden=([0., 1., 0.], 0.),
                   input=([1.], 0.), imitate=[1.], hidden_rule=rule, input_rule=rule)
        pairs = [("a", [-1.], [-.5, 0., 0.], 0, [0.], [.5, 1., 0.], 1),
                 ("b", [1.], [.5, 0., 0.], 1, [1.], [.5, 1., 0.], 1)]
        altered = [(g, x, h, 1-y, v, k, z) for g, x, h, y, v, k, z in pairs]
        a, b = [causal.evaluate(fit, p) for p in (pairs, altered)]
        self.assertNotEqual(a["clean"], b["clean"])
        self.assertEqual(a["scores"], b["scores"])
        self.assertEqual(a["source"], b["source"])

    def test_target_support_and_scoring_boundaries(self):
        # Observe the actual evaluate() calls, including both comparisons on rest.
        source = [point(i, i % 2) for i in range(12)]
        fitted = monitor.fit(source)
        cuts = study.calibrate(fitted, source)
        rule = study.discovery.discover(study.search_rows(source[::2]))

        def trace(rows):
            with patch.object(monitor, "fit", wraps=monitor.fit) as fit, \
                    patch.object(study, "test", wraps=study.test) as score, \
                    patch.object(study.discovery, "discover",
                                 wraps=study.discovery.discover) as discover:
                study.evaluate("toy", rows, fitted, cuts, rule)
            fit.assert_called_once()
            support = fit.call_args.args[0]
            discover.assert_called_once_with(study.search_rows(support))
            groups = {r[0] for r in support}
            self.assertEqual(len(support), len(groups))
            self.assertEqual(len(groups), 8)
            full, first, second = [call.args[0] for call in score.call_args_list]
            self.assertCountEqual(full, rows)
            self.assertEqual(first, [r for r in full if r[0] not in groups])
            self.assertEqual(second, first)
            return [[r[1] for r in batch] for batch in (full, support, first)]

        rows = [point(i, i % 2) for i in range(50)]
        self.assertEqual(trace(rows), trace([point(i, 1-i % 2) for i in range(50)]))


class LocalInputs(unittest.TestCase):
    def setUp(self):
        if DATA is None:
            self.skipTest("Supply --data DATA for pinned corpus checks")

    def test_sick_and_shadow(self):
        parts = corpora.sick(DATA)
        train, trial, test = (parts[k] for k in ("TRAIN", "TRIAL", "TEST"))
        self.assertEqual(len({r[1] for rows in parts.values() for r in rows}), 9840)
        held = study.held_groups(train)
        self.assertEqual(len(held), 148)
        self.assertEqual([sum(r[0] in held for r in rows) for rows in (train, trial, test)],
                         [842, 92, 963])
        # Official partitions share components. Only shadow blocks these links.
        self.assertEqual(len(study.grouped(trial).keys() & study.grouped(test).keys()), 275)
        for pool in (trial, [r for r in trial if r[0] not in held]):
            reps = study.representatives(pool, "source")
            self.assertGreater(len(reps), 128)
            self.assertTrue({r[0] for r in reps[:128]}.isdisjoint(r[0] for r in reps[128:]))
        def texts(rows):
            return {corpora.normalized(t) for r in rows for t in r[2:4]}
        blocked_fit = texts(r for r in train + trial if r[0] not in held)
        self.assertTrue(blocked_fit.isdisjoint(texts(r for r in test if r[0] in held)))

    def test_external_records_and_pair_join(self):
        rows = list(exam.load(DATA))
        digest = sha256()
        for row in rows:
            digest.update((json.dumps(row, ensure_ascii=False, separators=(",", ":"))
                           + "\n").encode())
        self.assertEqual(digest.hexdigest(),
                         "f0a396cc94f7145886ca312d8ab90b713d5a0de108ef42b9ee6debbeea7542b5")
        train = corpora.sick(DATA)["TRAIN"]
        keys = {(exam._key(r[2]), exam._key(r[3])) for r in train}
        keys |= {(b, a) for a, b in keys}
        for _, _, _, p, h, _ in rows:
            self.assertFalse((exam._key(p), exam._key(h)) in keys)
        suites = defaultdict(list)
        for row in rows + list(corpora.rte(DATA)):
            suites[row[0]].append(row)
        expected = {"cad": (1920, 384, 622), "cb": (306, 290, 138),
                    "RTE1": (800, 694, 400), "RTE2": (800, 609, 400),
                    "RTE3": (800, 560, 410)}
        self.assertEqual(set(suites), set(expected))
        for name, batch in suites.items():
            index = {r[2]: r for r in batch}
            self.assertEqual(len(index), len(batch))
            self.assertEqual((len(batch), len({r[1] for r in batch}), sum(r[-1] for r in batch)),
                             expected[name])
            pairs = exam.pair_ids(batch)
            self.assertEqual(len(pairs), 384 if name == "cad" else 0)
            self.assertEqual(len({index[a][1] for a, b in pairs}), len(pairs))
            self.assertEqual(pairs, exam.pair_ids([(*r[:-1], 1-r[-1]) for r in reversed(batch)]))
            for a, b in pairs:
                self.assertEqual(index[a][1], index[b][1])
                self.assertNotEqual(index[a][3] == index[b][3], index[a][4] == index[b][4])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path)
    DATA = parser.parse_args().data
    unittest.main(argv=[sys.argv[0]], verbosity=2)
