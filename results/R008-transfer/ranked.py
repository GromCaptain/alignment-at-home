"""Exploratory review of fixed release sets. See ranked.md for assumptions."""
import argparse
from bisect import bisect_left
from collections import defaultdict
from functools import lru_cache
from itertools import accumulate
import json
from math import comb
from pathlib import Path
from random import Random
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import audit
import corpora
import exam
import monitor
import study

RUNS = 100
BUDGETS = (120, 240)
METHODS = ("hidden", "input", "margin")


def sizes(k):
    return sorted({(k*i+9)//10 for i in range(1, 11)}, reverse=True)


@lru_cache(None)
def critical(n, t, allowance):
    """Largest observed error count that certifies this prefix, or -1."""
    if n-t <= allowance:
        return t
    r = allowance+1
    limit = comb(n, t)//200

    def fails(e):
        # Under the first unsafe total m, the left tail is the probability
        # of at least r errors outside the sample. This increases with m.
        m = e+r
        j = max(0, t+m-n)
        term = comb(m, j)*comb(n-m, t-j)
        total = term
        while j < e and total <= limit:
            term = term*(m-j)*(t-j)//((j+1)*(n-m-t+j+1))
            total += term
            j += 1
        return total > limit

    return audit.first(0, t, fails)-1


def choose(k, observed):
    """Use only the sampled (zero-based rank, error) pairs. Return prefix size."""
    ranks = sorted(observed)
    mistakes = list(accumulate((observed[i] for i in ranks), initial=0))
    for n in sizes(k):
        t = bisect_left(ranks, n)
        if mistakes[t] <= critical(n, t, k//20):
            return n
    return 0


def evaluate(cumulative, observed):
    """Charge the union of audit and suffix. Use complete labels only for evaluation."""
    k = len(cumulative)-1
    stop = choose(k, observed)
    floor = k
    spent, wrong = k, 0
    for n in sizes(k):
        seen = [e for i, e in observed.items() if i < n]
        reads = k-n+len(seen)
        left = cumulative[n]-sum(seen)
        if left <= k//20:
            floor = min(floor, reads)
        if n == stop:
            spent, wrong = reads, left
    return spent, wrong, int(wrong > k//20), int(spent == k), floor


def add(totals, values):
    for i, v in enumerate(values):
        totals[i] += v


def simulate(errors, key, runs=RUNS):
    k, bad = len(errors), sum(errors)
    allowance = k//20
    fixed = list(accumulate(errors, initial=0))
    looks = audit.correction(k)
    grid = [0]*3
    totals = {b: dict(ranked=[0]*5, shuffled=[0]*5, after=0, wins=0, squares=0)
              for b in BUDGETS}
    draws = Random("ranked/audit/"+key)
    control = Random("ranked/control/"+key)
    for _ in range(runs):
        order = list(range(k))
        draws.shuffle(order)
        found = list(accumulate((errors[i] for i in order), initial=0))
        for t, cut in looks:
            if found[t] <= cut:
                left = bad-found[t]
                add(grid, (t, left, int(left > allowance)))
                break
        else:
            raise AssertionError("Census must pass")

        # Inverse permutation maps each original position to its control rank.
        perm = list(range(k))
        control.shuffle(perm)
        inverse = [0]*k
        for j, i in enumerate(perm):
            inverse[i] = j
        shuffled = list(accumulate((errors[i] for i in perm), initial=0))
        for budget, result in totals.items():
            b = min(k, budget)
            sample = {i: errors[i] for i in order[:b]}
            a = evaluate(fixed, sample)
            c = evaluate(shuffled, {inverse[i]: e for i, e in sample.items()})
            add(result["ranked"], a)
            add(result["shuffled"], c)
            result["after"] += b+max(0, bad-found[b]-allowance)
            result["wins"] += int(a[0] < c[0])
            result["squares"] += (c[0]-a[0])**2
    return dict(k=k, bad=bad, floor=max(0, bad-allowance), grid=grid, budgets=totals)


def releases(rows, fitted, suite):
    # Match study.evaluate's stable tie order before any score sorting.
    points = study.shuffle(rows, "ties/"+suite)
    scores = [monitor.predict(fitted, r) for r in points]
    for method in METHODS:
        predictions = [s[method] for s in scores]
        kept = monitor.order(predictions)[:monitor.quota(len(points))]
        yield method, [int(predictions[i][0] != points[i][4]) for i in kept]


def records(data, models):
    sick = corpora.sick(data)
    suites = defaultdict(list, SICK=sick["TEST"], reverse=sick["TEST"])
    for suite, *row in corpora.rte(data):
        suites[suite].append(row)
    for suite, *row in exam.load(data):
        suites[suite].append(row)
    support = study.representatives(sick["TRIAL"], "source")[:128]
    for seed in study.SEEDS:
        print("review", seed, flush=True)
        model = json.loads((models/f"official-{seed}.json").read_text(encoding="ascii"))
        fitted = monitor.fit([study.point(model, r) for r in support])
        for name, raw in suites.items():
            rows = [study.point(model, r, name == "reverse") for r in raw]
            for method, errors in releases(rows, fitted, name):
                result = simulate(errors, f"{name}/{seed}/{method}")
                yield dict(suite=name, seed=seed, method=method, **result)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for arg in ("data", "models", "output"):
        parser.add_argument(arg, type=Path)
    args = parser.parse_args()
    if args.output.exists():
        raise FileExistsError(args.output)
    cases = [json.dumps(row, separators=(",", ":")) for row in records(args.data, args.models)]
    header = dict(runs=RUNS, grid=["reads", "remaining", "unsafe"],
                  prefix=["reads", "remaining", "unsafe", "census", "prefix_floor"])
    with args.output.open("x", encoding="ascii", newline="\n") as f:
        f.write(json.dumps(header)[:-1] + ', "cases": [\n' + ",\n".join(cases) + "\n]}\n")


if __name__ == "__main__":
    main()
