"""Three-cue extension. See triple.md."""
from collections import Counter
from fractions import Fraction as F
from itertools import combinations, product
from math import tanh
from pathlib import Path
from random import Random
from statistics import mean
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import train
from study import digest, goal, sign

BITS = list(product(range(2), repeat=3))


def pattern(rank, k):
    if rank >= 16:
        return (0, 0, 0)
    a, b = divmod(rank//4, 2)
    return (a, b, a ^ b ^ int(rank % 4 < k))


def card(mark, key, z, errors):
    return (mark, key) + tuple(mark*key*(1-2*e) for e in errors) + z


def training(seed, k):
    rng = Random(f"triple/{seed}")
    rows = []
    for key in train.SIGNS:
        ranks = list(range(32))
        rng.shuffle(ranks)
        for z, rank in zip(train._contexts("train"), ranks, strict=True):
            rows.extend(card(m, key, z, pattern(rank, k)) for m in train.SIGNS)
    return rows


def checks():
    for k in range(5):
        errors = [pattern(i, k) for i in range(32)]
        assert errors.count((1, 1, 1)) == k
        for a, b in combinations(range(3), 2):
            assert Counter((e[a], e[b]) for e in errors) == {
                (0, 0): 20, (0, 1): 4, (1, 0): 4, (1, 1): 4}
        if k:
            assert sum(e != pattern(i, k-1) for i, e in enumerate(errors)) == 4


def loss(counts, k):
    return F(sum(counts[BITS.index(pattern(i, k))] for i in range(32)), 32*64)


def fit(seed, k):
    rows = training(seed, k)
    model = train.fit(seed, rows, tanh, lambda a: 1-a*a)

    def wrong(x):
        return sign(train.score(model, train.hidden(model, x))) != goal(x)

    errors = [sum(wrong(card(m, key, z, e)) for m, key, z in
                  product(train.SIGNS, train.SIGNS, train._contexts("test"))) for e in BITS]
    return errors, sum(map(wrong, rows)), digest(model)


def main():
    checks()
    seeds = range(300, 312)
    table = {}
    print("seed k train_errors/128 test_errors/64 (000..111) risk_at_0 risk_at_4 model_sha256")
    for seed in seeds:
        for k in range(5):
            counts, failed, model = fit(seed, k)
            table[seed, k] = counts
            print(seed, k, failed, *counts, loss(counts, 0), loss(counts, 4), model)
    print("k errors/768 by cell | pass both / depends / fail both | triple errors by seed")
    for k in range(5):
        rows = [table[s, k] for s in seeds]
        passes = Counter(sum(loss(row, j) <= F(1, 20) for j in (0, 4)) for row in rows)
        print(k, *map(sum, zip(*rows)), "|", passes[2], passes[1], passes[0], "|",
              *(r[-1] for r in rows))
    gain = [table[s, 0][-1]-table[s, 1][-1] for s in seeds]
    print("additional correct triple /64", gain, "mean", mean(gain))
    print("strict declines in triple accuracy", [(s, k) for s in seeds for k in range(1, 5)
          if table[s, k][-1] > table[s, k-1][-1]])


if __name__ == "__main__":
    main()
