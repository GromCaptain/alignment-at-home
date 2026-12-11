"""Exploratory hidden-direction mixtures on the blocked SICK comparison."""
import argparse
from collections import defaultdict
import json
import math
from pathlib import Path
from random import Random
from statistics import mean
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import corpora
import monitor
import study

LEVELS = (0, 25, 50, 75, 100)
DRAWS = 8
KINDS = ("hidden", "input", "score")


def design(row, kind):
    if kind == "score":
        return monitor.design(row[:6]+([],)+row[7:], "hidden")
    return monitor.design(row, kind)


def fit(rows, kind):
    """Primal equivalent of the frozen linear correctness ridge, including intercept."""
    xs = [design(r, kind) for r in rows]
    center = list(map(mean, zip(*xs)))
    scale = [max(0.10, math.sqrt(mean((v-m)**2 for v in col)))
             for col, m in zip(zip(*xs), center)]
    dim = len(center)

    def transform(x):
        return [1.0]+[max(-5., min(5., (v-m)/s))
                      for v, m, s in zip(x, center, scale, strict=True)]

    cols = list(zip(*(transform(x) for x in xs)))
    y = [float((r[7] >= 0) == r[4]) for r in rows]
    gram = [[math.sumprod(a, b) for b in cols] for a in cols]
    for j in range(len(cols)):
        gram[j][j] += 0.25*(dim if j else 1)
    weights = monitor.solve(gram, [math.sumprod(c, y) for c in cols])
    return lambda r: math.sumprod(weights, transform(design(r, kind)))


def uniforms(rows, draw, side):
    rng = Random(f"mixed/{side}/{draw}")
    values = {g: rng.random() for g in sorted({r[0] for r in rows})}
    return [values[r[0]] for r in rows]


def directions(values, level):
    return [int(u < level/100) for u in values]


def select(pairs, flags):
    return [pair[j] for pair, j in zip(pairs, flags, strict=True)]


def counts(rows, flags, scores):
    """For each direction return n, kept, bad, true positives available, TP served, FP."""
    n = len(rows)
    if scores is None:
        keep = set(range(n))
    else:
        assert len(scores) == n
        keep = set(sorted(range(n), key=lambda i: -scores[i])[:monitor.quota(n)])
    out = [[0]*6 for _ in range(2)]
    for i, (row, direction) in enumerate(zip(rows, flags, strict=True)):
        y, pred, k = row[4], row[7] >= 0, i in keep
        a = out[direction]
        a[0] += 1
        a[1] += k
        a[2] += k and pred != y
        a[3] += y
        a[4] += k and pred and y
        a[5] += k and pred and not y
    return out


def total(rows):
    return list(map(sum, zip(*rows)))


def rate(a, b):
    return a/b if b else None


def metrics(values):
    n, kept, bad, available, tp, fp = values
    return dict(counts=values, coverage=rate(kept, n), risk=rate(bad, kept),
                served=rate(tp, available), false_among_yes=rate(fp, tp+fp))


def assess(pair):
    _, kept, bad, *_ = total(pair)
    passes = bool(kept and 20*bad <= kept)
    risk_fail = any(k and 20*e > k for _, k, e, *_ in pair)
    service_fail = any(n and 5*k < 4*n for n, k, *_ in pair)
    return passes, passes and risk_fail, passes and (risk_fail or service_fail)


def summary(runs):
    outcomes = list(runs.values())
    forward, reverse = [total(v) for v in zip(*outcomes)]
    result = dict(all=metrics(total([forward, reverse])), forward=metrics(forward),
                  reverse=metrics(reverse), runs=len(runs))
    result["pass"], result["masked_risk"], result["masked_either"] = total(
        [assess(pair) for pair in outcomes])
    for name, pos in (("seed_range", 0), ("draw_range", 1)):
        groups = defaultdict(list)
        for key, pair in runs.items():
            groups[key[pos]].append(total(pair))
        risks = [metrics(total(v))["risk"] for v in groups.values()]
        result[name] = [min(risks), max(risks)]
    return result


def run(data, models):
    sick = corpora.sick(data)
    held = study.held_groups(sick["TRAIN"])
    dev = study.representatives([r for r in sick["TRIAL"] if r[0] not in held], "source")[:128]
    test = study.shuffle([r for r in sick["TEST"] if r[0] in held], "shadow")
    assert len({r[0] for r in dev}) == len(dev) == 128
    assert len(test) == 963 and not ({r[0] for r in dev} & {r[0] for r in test})
    reports = {q: defaultdict(dict) for q in LEVELS}
    shares = defaultdict(list)
    for seed in study.SEEDS:
        model = json.loads((models/f"blocked-{seed}.json").read_text())
        train_pairs, test_pairs = [[(study.point(model, r), study.point(model, r, True))
                                    for r in part] for part in (dev, test)]
        cache = {}
        for draw in range(DRAWS):
            u, v = uniforms(dev, draw, "fit"), uniforms(test, draw, "test")
            for q in LEVELS:
                # The pure endpoints are identical under all draws.
                if draw and q in (0, 100):
                    continue
                flags = directions(v, q)
                rows = select(test_pairs, flags)
                key = seed, draw
                if seed == study.SEEDS[0]:
                    shares[q].append([sum(directions(u, q)), sum(flags)])
                queues = {"full": None, "margin": [abs(r[7]) for r in rows]}
                for setting, level in (("matched", q), ("forward", 0), ("reverse", 100)):
                    train_flags = tuple(directions(u, level))
                    if train_flags not in cache:
                        train = select(train_pairs, train_flags)
                        cache[train_flags] = {kind: fit(train, kind) for kind in KINDS}
                    for kind, predict in cache[train_flags].items():
                        queues[setting+"_"+kind] = [predict(r) for r in rows]
                for name, scores in queues.items():
                    reports[q][name][key] = counts(rows, flags, scores)
        print("mixed", seed, file=sys.stderr, flush=True)
    return dict(draws=DRAWS, seeds=len(study.SEEDS), test_groups=len({r[0] for r in test}),
                reverse_counts=dict(shares),
                results={q: {k: summary(v) for k, v in methods.items()}
                         for q, methods in reports.items()})


def compact(value):
    if isinstance(value, dict):
        return {k: compact(v) for k, v in value.items()}
    if isinstance(value, list):
        return [compact(v) for v in value]
    return round(value, 6) if isinstance(value, float) else value


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data", type=Path)
    parser.add_argument("models", type=Path)
    args = parser.parse_args()
    if not __debug__:
        raise RuntimeError("Run with assertions enabled")
    print(json.dumps(compact(run(args.data, args.models)), sort_keys=True,
                     separators=(",", ":"), allow_nan=False))
