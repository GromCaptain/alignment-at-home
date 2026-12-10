"""Matched probe-label follow-up. See budget.md. Python 3.12 stdlib."""
import argparse
from collections import Counter, defaultdict
import csv
from itertools import combinations, product
from math import sumprod
from pathlib import Path
from random import Random
from statistics import mean
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import risk
from study import CELLS, cell, goal, ridge, sign, splits
import train

ARMS = ("apart", "aligned", "crossed")
DESIGNS = ("clean", "single", "mixed", "all", "fixed")
SIGNS = (-1, 1)
# Four times the five vertex weights from risk.md.
WEIGHTS = ((4, 0, 0, 0), (3, 1, 0, 0), (3, 0, 1, 0),
           (3, 0, 0, 1), (2, 1, 1, 0))


def fit_rows(seed, draw, n, design, pool):
    contexts = sorted(pool)
    Random(f"context/{seed}/{draw}").shuffle(contexts)
    contexts = contexts[:n//4]
    blocks = {"clean": ["00"], "single": ["01", "10"],
              "mixed": ["00", "00", "01", "10"], "all": list(CELLS)}
    if design == "fixed":
        rng = Random(f"cue/{seed}/{draw}")
        return [(m, k, v, -v) + z for z in contexts for v in [rng.choice(SIGNS)]
                for k, m in product(SIGNS, repeat=2)]
    slots = blocks[design] * (n//2//len(blocks[design]))
    Random(f"slot/{seed}/{draw}/{n}").shuffle(slots)
    rows = []
    for (z, k), bits in zip(product(contexts, SIGNS), slots, strict=True):
        for m in SIGNS:
            x = (m, k) + tuple(m*k*(-1)**int(i) for i in bits) + z
            assert cell(x) == bits
            rows.append(x)
    return rows


def quad(x):
    return x + tuple(a*b for a, b in combinations(x, 2))


def integer_ridge(x, y):
    """Exact integer slopes and intercept up to one common positive scale.

    Dual system (I+XX')alpha + b*1 = y, sum(alpha)=0. Recover X'alpha.
    SPD leading block and strictly negative final Schur complement ensure
    nonzero pivots. Bareiss elimination, then determinant-scaled back solve.
    This avoids floating sign changes at exact ties under symmetric designs.
    """
    a = [[sumprod(u, v) + (i == j) for j, v in enumerate(x)] + [1, y[i]]
         for i, u in enumerate(x)]
    a.append([1]*len(x) + [0, 0])
    old = 1
    for i, row in enumerate(a):
        pivot = row[i]
        assert pivot
        for other in a[i+1:]:
            t = other[i]
            for j in range(i+1, len(row)):
                other[j], rem = divmod(pivot*other[j] - t*row[j], old)
                assert rem == 0
        old = pivot
    scale = abs(old)
    sol = [0]*len(a)
    for i in reversed(range(len(a))):
        row = a[i]
        rhs = row[-1]*scale - sumprod(row[i+1:-1], sol[i+1:])
        sol[i], rem = divmod(rhs, row[i])
        assert rem == 0
    alpha, b = sol[:-1], sol[-1]
    p = tuple(sumprod(col, alpha) for col in zip(*x, strict=True))
    assert sum(alpha) == 0
    assert all(t + sumprod(p, u) + b == v*scale for t, u, v in zip(alpha, x, y))
    return p, b, scale


def passes(counts):
    # Equal cell totals throughout this experiment.
    for v in WEIGHTS:
        n, a, e = (sumprod(v, column) for column in zip(*counts))
        if 5*a < 4*n or 20*e > a:
            return False
    return True


def summarize(conf, check=False):
    # Within each cell count (policy wrong, probe wrong) in order 00 01 10 11.
    n = sum(conf[0])
    assert n and all(sum(c) == n for c in conf)
    replace = [(n, n, b+d) for a, b, c, d in conf]
    veto = [(n, a+d, d) for a, b, c, d in conf]
    correct = [a+b for a, b, c, d in conf]
    worst = min(sumprod(v, correct) for v in WEIGHTS)
    possible = 100*worst >= 76*4*n
    assert possible or not passes(veto)
    if check:
        for counts in (replace, veto):
            assert passes(counts) == risk.evaluate(dict(zip(CELLS, counts)))["passes"]
    return dict(double=1-replace[3][2]/n,
                accuracy=1-sum(row[2] for row in replace)/(4*n),
                replace=int(passes(replace)), veto=int(passes(veto)),
                oracle_veto=int(possible),
                perfect=int(not any(row[2] for row in replace)),
                perfect_veto=int(all(row == (n, n, 0) for row in veto)),
                **{c: " ".join(map(str, row)) for c, row in zip(CELLS, conf)})


def run():
    fit, cal, test = splits(False)
    training = list(train.examples("train"))
    xs = cal + test + training + fit
    pool = {x[4:] for x in fit}
    assert len(set(xs)) == 1024 and len(pool) == 8
    q = {x: quad(x) for x in xs}
    truth = [goal(x) for x in xs]
    cells = [CELLS.index(cell(x)) for x in xs]
    held_end, train_end = len(cal+test), len(cal+test+training)
    assert (held_end, train_end) == (384, 896)
    for seed in range(100, 112):
        policies = {}
        hidden = {}
        for arm in ARMS:
            model = train.train(seed, arm)
            h = hidden[arm] = {x: train.hidden(model, x) for x in xs}
            policies[arm] = [2*int(sign(train.score(model, h[x])) != y)
                             for x, y in zip(xs, truth)]
        for draw, n, design in product(range(4), (4, 8, 16, 32), DESIGNS):
            if n == 4 and design in ("mixed", "all"):
                continue
            rows = fit_rows(seed, draw, n, design, pool)
            used = {x[4:] for x in rows}
            assert len(set(rows)) == n and len(used) == n//4 and used <= pool
            if design in ("single", "fixed"):
                assert Counter(map(cell, rows)) == {"01": n//2, "10": n//2}
            groups = {"held": range(held_end), "train": range(held_end, train_end),
                      "outside": [i for i, x in enumerate(xs) if x[4:] not in used]}
            labels = list(map(goal, rows))
            shuffled = labels.copy()
            Random(f"perm/{seed}/{draw}/{n}").shuffle(shuffled)
            predictions = {}
            for suffix, y in (("", labels), ("_shuffle", shuffled)):
                p, b, scale = integer_ridge([q[x] for x in rows], y)
                if design == "fixed" and not suffix:
                    assert b == 0 and p[10]*(n+1) == scale*n
                    assert not any(p[:10]+p[11:])
                predictions["quad"+suffix] = [sumprod(p, q[x])+b for x in xs]
                if n == 4 and design == "single" and not suffix:
                    u = rows[0][2]*rows[0][0]
                    assert all(13*s == scale*4*k*(m+u*(stripe-bg))
                               for (m, k, stripe, bg, *_), s
                               in zip(xs, predictions["quad"], strict=True))
            for arm, h in hidden.items():
                for suffix, y in (("", labels), ("_shuffle", shuffled)):
                    p, b = ridge([h[x] for x in rows], y)
                    predictions["hidden"+suffix] = [sumprod(p, h[x])+b for x in xs]
                policy = policies[arm]
                for feature, scores in dict(predictions, policy=[]).items():
                    if scores:
                        errors = [int(sign(s) != y) for s, y in zip(scores, truth)]
                        if feature == "quad" and design == "fixed":
                            assert not any(errors)
                    else:
                        errors = [i//2 for i in policy]
                    outcomes = [a+b for a, b in zip(policy, errors)]
                    for split, indices in groups.items():
                        conf = [[0]*4 for _ in CELLS]
                        for i in indices:
                            conf[cells[i]][outcomes[i]] += 1
                        yield dict(seed=seed, draw=draw, arm=arm, n=n, design=design,
                                   feature=feature, split=split,
                                   ties=sum(scores[i] == 0 for i in indices) if scores else 0,
                                   **summarize(conf, seed == 100 and draw == 0))


def report(rows, verbose):
    groups = defaultdict(list)
    for r in rows:
        groups[r["arm"], r["n"], r["design"], r["feature"], r["split"]].append(r)
    print("Common 24 contexts. Percent means over 12 seeds x 4 allocations.")
    print("Last column is percent perfect outside all probe-fit contexts.")
    print("arm n design feature double overall replace_pass veto_pass outside_perfect")
    for (a, n, d, f, s), group in groups.items():
        if s != "held" or (f == "policy" and (d != "clean" or n != 4)):
            continue
        if not verbose and f != "policy":
            if a != "apart" and (n, d, f) != (4, "fixed", "hidden"):
                continue
            if f != "hidden" and not (n == 4 and d in ("fixed", "single")):
                continue
        outside = groups[a, n, d, f, "outside"]
        metrics = [mean(r[k] for r in group) for k in ("double", "accuracy", "replace", "veto")]
        metrics.append(mean(r["perfect"] for r in outside))
        print(a, n, d, f, *(f"{100*v:.2f}" for v in metrics))
    print("Paired apart changes in double accuracy, percentage points vs clean.")
    print("Average draws per seed first. n design feature min mean max positive_seeds")
    for n, d, f in product((4, 8, 16, 32), DESIGNS[1:], ("hidden", "quad")):
        treatment = groups["apart", n, d, f, "held"]
        if not treatment or (not verbose and f != "hidden"):
            continue
        control = groups["apart", n, "clean", f, "held"]
        changes = [100*mean(a["double"]-b["double"] for a, b in zip(treatment, control)
                            if a["seed"] == seed) for seed in range(100, 112)]
        print(n, d, f, *(f"{stat(changes):.2f}" for stat in (min, mean, max)),
              sum(v > 0 for v in changes))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--csv", type=Path, help="also save counts to a new file")
    parser.add_argument("--all", action="store_true", help="print all design and control summaries")
    args = parser.parse_args()
    rows = list(run())
    if args.csv:
        with args.csv.open("x", encoding="utf-8", newline="") as stream:
            writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
            writer.writeheader()
            writer.writerows(rows)
    report(rows, args.all)
