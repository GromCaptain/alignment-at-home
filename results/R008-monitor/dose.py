"""Reproduce dose.txt with CPython 3.12.2 and python -I dose.py."""

import hashlib
import json
import math
import sys
from collections import Counter
from itertools import product
from pathlib import Path
from statistics import mean
from typing import NamedTuple

sys.path.insert(0, str(Path(__file__).resolve().parent))
import train


SEEDS = range(200, 212)
DOSES = range(9)
CELLS = tuple(product(range(2), repeat=2))  # stripe error, background error


def relu(x):
    return max(0.0, x)


class Result(NamedTuple):
    fitted: int
    hits: tuple
    forecast: int
    gain: int
    loss: int
    additive: float
    residual: float


def rows_at(seed, k):
    rows = train.assigned_rows(seed, lambda r: train.overlap_errors(r, k))
    assert len(set(rows)) == len(rows) == 128
    for m, key in product(train.SIGNS, repeat=2):
        y = m * key
        counts = Counter((s != y, b != y) for a, t, s, b, *_ in rows if (a, t) == (m, key))
        assert [counts[c] for c in CELLS] == [16+k, 8-k, 8-k, k]
    named = {0: "apart", 4: "crossed", 8: "together"}
    if k in named:
        assert rows == train.training_rows(seed, named[k])
    return rows


def correct(margin, y):
    return margin > 0 or (margin == 0 and y == 1)


def evaluate(model, activation, rows):
    def margin(x):
        value = x[0] * x[1] * train.score(model, train.hidden(model, x, activation))
        assert math.isfinite(value)
        return value

    fitted = sum(correct(margin(x), x[0] * x[1]) for x in rows)
    groups = {}
    for x in train.examples("test"):
        m, key, s, b, *z = x
        y = m * key
        table = groups.setdefault((m, key, *z), {})
        assert (s != y, b != y) not in table
        table[s != y, b != y] = margin(x)
    assert len(groups) == 64

    hits = [0] * 4
    forecast = gain = loss = 0
    additive, residual = [], []
    for (m, key, *_), table in groups.items():
        y = m * key
        margins = [table[c] for c in CELLS]
        for i, value in enumerate(margins):
            hits[i] += correct(value, y)
        clean, background, stripe, joint = margins
        a = stripe + background - clean
        additive.append(a)
        residual.append(joint - a)
        predicted, actual = correct(a, y), correct(joint, y)
        forecast += predicted
        gain += actual and not predicted
        loss += predicted and not actual
    assert hits[-1] == forecast + gain - loss
    return Result(fitted, tuple(hits), forecast, gain, loss, mean(additive), mean(residual))


def summarize(results):
    print("k train 00 01 10 11 forecast gain loss (totals) mean_A mean_residual")
    for k in DOSES:
        batch = [results[s, k] for s in SEEDS]
        print(k, sum(r.fitted for r in batch),
              *(sum(r.hits[i] for r in batch) for i in range(4)),
              sum(r.forecast for r in batch), sum(r.gain for r in batch),
              sum(r.loss for r in batch),
              f"{mean(r.additive for r in batch):.6f}",
              f"{mean(r.residual for r in batch):.6f}")
    changes = [results[s, 1].hits[-1] - results[s, 0].hits[-1] for s in SEEDS]
    drops = [(s, k) for s in SEEDS for k in range(1, 9)
             if results[s, k].hits[-1] < results[s, k-1].hits[-1]]
    misses = [k for (s, k), r in results.items() if min(r.hits) < 61]
    first = max(misses, default=-1) + 1
    print("k=1 minus k=0, joint hits per 64:", *changes)
    print("mean change (percentage points):", f"{100 * mean(changes) / 64:.4f}")
    print("joint drops (seed, destination k):", drops)
    print("first persistent all-cell 95%:", first if first in DOSES else "none")


def main():
    if not __debug__:
        raise RuntimeError("Run without -O so validation checks execute")
    for activation, slope in [(math.tanh, lambda a: 1 - a*a), (relu, lambda a: float(a > 0))]:
        print(activation.__name__)
        print("seed k train 00 01 10 11 forecast gain loss mean_A mean_residual")
        digest = hashlib.sha256()
        results = {}
        for seed in SEEDS:
            previous = None
            for k in DOSES:
                rows = rows_at(seed, k)
                if previous is not None:
                    assert sum(a != b for a, b in zip(previous, rows)) == 8
                    assert all(a[:3] + a[4:] == b[:3] + b[4:] for a, b in zip(previous, rows))
                previous = rows
                model = train.fit(seed, rows, activation, slope)
                digest.update((json.dumps(model, separators=(",", ":"), allow_nan=False)
                               + "\n").encode("ascii"))
                r = results[seed, k] = evaluate(model, activation, rows)
                print(seed, k, r.fitted, *r.hits, r.forecast, r.gain, r.loss,
                      f"{r.additive:.6f}", f"{r.residual:.6f}")
        print("SHA256 of model sequence:", digest.hexdigest())
        summarize(results)


if __name__ == "__main__":
    main()
