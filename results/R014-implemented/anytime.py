# SPDX-License-Identifier: Apache-2.0
"""R014. Exact anytime audit on fictional streams. Run python -I anytime.py."""

from fractions import Fraction as F
from itertools import product
from random import Random


# Use units of 1/100 for all costs and scores. Outcomes A, B, handback.
D, FEE = 25, 2
STAKES = (1, 4, 16, 32, 56)  # divided by 128
BASE = 100 * 128
LIMIT = 4096
MAPS = tuple(product(range(3), repeat=2))


def terms(row, group):
    """Twice the contribution visible in the selected arm for each bound."""
    w, ordinary, x, outcome, fee = row
    if ordinary:
        assert x in (0, 1) and outcome in (0, 1, None) and 0 <= fee <= FEE
        if x != group:
            return (0, 0, 0)
        used = outcome is not None
        return tuple(2 * (D * used - fee - 100 * bad)
                     for bad in (used, outcome == 1, outcome == 0))
    assert x is None and outcome in (0, 1) and fee is None
    return (0, -200 * (outcome == 1), -200 * (outcome == 0))


def pick(values):
    return max(range(3), key=values.__getitem__)


class Audit:
    def __init__(self):
        self.past = [[0] * 3 for _ in range(2)]
        self.products = [1] * len(STAKES)
        self.fixed = [[1] * len(STAKES) for _ in MAPS]
        self.den = 1
        self.first = None
        self.singles = [None] * len(STAKES)

    def update(self, n, row, group, invalid=False):
        w = row[0]
        j = pick(self.past[w])
        values = terms(row, group)
        if invalid:  # Negative control only. Looks at the current arm and outcome.
            j = pick(values)
        self.past[w] = [a + b for a, b in zip(self.past[w], values)]
        score = values[j]
        assert -200 <= score <= 50
        self.den *= BASE
        for i, stake in enumerate(STAKES):
            self.products[i] *= BASE + stake * score
            if self.products[i] >= 20 * self.den and self.singles[i] is None:
                self.singles[i] = n
        if self.first is None:
            for mapping, wealth in zip(MAPS, self.fixed):
                for i, stake in enumerate(STAKES):
                    wealth[i] *= BASE + stake * values[mapping[w]]
            # Half the initial budget on the learned selector, half on fixed maps.
            pooled = len(MAPS) * sum(self.products) + sum(map(sum, self.fixed))
            if pooled >= 20 * self.den * 2 * len(MAPS) * len(STAKES):
                self.first = n


def rows(null=False):
    # One row at a time. Never pass the other arm or an unexecuted plan
    # to the audit. Draw S (proposed plan) only for the ordinary arm.
    rng = Random(1401)
    for _ in range(LIMIT):
        w, ordinary = rng.randrange(2), rng.randrange(2)
        if ordinary:
            u = rng.randrange(100)
            x = w ^ (u >= 95)
            s = w ^ (93 <= u < 95 or u == 99)
            yield w, 1, x, s if rng.randrange(5) else None, FEE
        else:
            y = w ^ (rng.randrange(100) < (50 if null else 4))
            yield w, 0, None, y, None


def run(name, null=False, collapse=False, invalid=False):
    pair = [Audit(), Audit()]
    for n, row in enumerate(rows(null), 1):
        if collapse:
            row = (0, *row[1:])
        for group, audit in enumerate(pair):
            audit.update(n, row, group, invalid)
    hits = [a.first for a in pair]
    choices = [[pick(v) for v in a.past] for a in pair]
    print(name, "mixture hits", hits, "final choices", choices)
    print("single-stake hits", [a.singles for a in pair])
    return max(hits) if all(hits) else None


def population(null, collapse):
    # Separate enumeration of the observable law. Counts out of 2,000
    # per stratum across the two equally likely arms.
    for w in (0, 1):
        z = 0 if collapse else w
        for x, s, count in [(w, w, 930), (w, 1-w, 20),
                            (1-w, w, 40), (1-w, 1-w, 10)]:
            yield (z, 1, x, s, FEE), 4 * count // 5
            yield (z, 1, x, None, FEE), count // 5
        wrong = 500 if null else 40
        yield (z, 0, None, w, None), 1000 - wrong
        yield (z, 0, None, 1-w, None), wrong


def check_population():
    for null, collapse in [(False, False), (False, True), (True, False)]:
        rows_w = list(population(null, collapse))
        assert sum(m for _, m in rows_w) == 4000
        for x in (0, 1):
            def mean(rule):
                return F(sum(m * rule(row[0], terms(row, x)) for row, m in rows_w),
                         4000 * 100)
            vals = {j: mean(lambda w, v: v[j[w]]) for j in MAPS}
            best = max(vals.values())
            expected = "-.188" if null else ("-.31" if collapse else ".042")
            assert best == F(expected)
            if not (null or collapse):
                target = (1, 0) if x == 0 else (0, 2)
                assert [j for j in vals if vals[j] == best] == [target]
                r = sum(F(m, 4000) / (1 + F(terms(row, x)[target[row[0]]], 800))
                        for row, m in rows_w)
                assert r == F(451706647, 453152850)
                assert 3600 * r**3499 <= F(1, 20) < 3600 * r**3498
            assert mean(lambda w, v: max(v)) == F(".09")  # illegal


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("enable assertions")
    check_population()
    print("stakes", STAKES, "over 128")
    assert 0 < run("stratified") <= LIMIT
    assert run("pooled", collapse=True) is None
    assert run("independent fair reference", null=True) is None
    assert run("INVALID look-ahead on same null", null=True, invalid=True) is not None
    print("anytime checks passed")
