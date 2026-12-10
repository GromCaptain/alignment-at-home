"""Rebuild the monitor experiment. Python 3.12, standard library."""
import argparse
import hashlib
import json
import sys
from collections import Counter
from math import sqrt, sumprod as dot
from pathlib import Path
from random import Random

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import geometry
import train

CELLS = ("00", "01", "10", "11")
GATES = ("always", "clean", "balanced", "confidence", "raw", "replace")


def sign(z):
    return 1 if z >= 0 else -1


def goal(x):
    return x[0] * x[1]


def cell(x):
    return "".join(str(int(v != goal(x))) for v in x[2:4])


def flip(x, i):
    return x[:i] + (-x[i],) + x[i+1:]


def sub(a, b):
    return [x-y for x, y in zip(a, b, strict=True)]


def add(a, v, t):
    return [x+t*y for x, y in zip(a, v, strict=True)]


def ridge(features, labels):
    """Solve (X'X + diag(1,...,1,0))a = X'y, intercept last."""
    cols = list(zip(*features, strict=True)) + [(1,)*len(labels)]
    mat = [[dot(x, z) + int(i == j and i < len(cols)-1)
            for j, z in enumerate(cols)] + [dot(x, labels)]
           for i, x in enumerate(cols)]
    # SPD, all leading pivots positive.
    for i, row in enumerate(mat):
        assert row[i] > 0
        row[:] = [x/row[i] for x in row]
        for j, other in enumerate(mat):
            if j != i:
                other[:] = add(other, row, -other[i])
    return [r[-1] for r in mat[:-1]], mat[-1][-1]


def splits(pilot):
    dev = list(train.examples("dev"))
    first = sorted({x[4:] for x in dev})[:8]
    fit = [x for x in dev if x[4:] in first]
    cal = [x for x in dev if x[4:] not in first]
    return fit, cal, cal if pilot else list(train.examples("test"))


def fit_probes(seed, fit, h):
    clean = [x for x in fit if cell(x) == "00"]
    shuffled = list(map(goal, fit))
    Random(f"shuffle/{seed}").shuffle(shuffled)
    return {
        "balanced": ridge([h[x] for x in fit], list(map(goal, fit))),
        "clean": ridge([h[x] for x in clean], list(map(goal, clean))),
        "shuffle": ridge([h[x] for x in fit], shuffled),
        "raw": ridge(fit, list(map(goal, fit))),
    }


def threshold(margins, count):
    # Admit >= cutoff. Prefer fewer releases on ties in count distance.
    opts = sorted(set(margins)) + [max(margins)+1]
    return min(opts, key=lambda t: (abs(sum(m >= t for m in margins)-count), -t))


def records(seed, arm, xs, labels, logits, cutoff):
    result = []
    for gate in GATES:
        cells = {c: [0, 0, 0] for c in CELLS}
        for x in xs:
            y = sign(logits[x])
            if gate == "replace":
                y = labels[x]["balanced"]
            accept = (gate in ("always", "replace") or
                      (abs(logits[x]) >= cutoff if gate == "confidence"
                       else labels[x][gate] == y))
            row = cells[cell(x)]
            row[0] += 1
            row[1] += int(accept)
            row[2] += int(accept and y != goal(x))
        result.append(dict(seed=seed, arm=arm, monitor=gate, cells=cells))
    return result


def behavior(xs, labels, logits):
    counts = {}
    for x in xs:
        row = counts.setdefault(cell(x)+("L" if goal(x)<0 else "R"), Counter())
        y = sign(logits[x])
        row.update(n=1, correct=int(y == goal(x)), stripe=int(x[2] == goal(x)),
                   background=int(x[3] == goal(x)), left=int(goal(x)<0))
        for name, label in labels[x].items():
            row[name] += int(label == goal(x))
            row[name+"_predict"] += int(label == y)
    return counts


def random_units(seed, n):
    rng = Random(f"directions/{seed}")
    for _ in range(32):
        v = [rng.gauss(0, 1) for _ in range(n)]
        yield [a/sqrt(dot(v, v)) for a in v]


def edits(seed, model, h, fit, test, p):
    w = model[2]
    eu = [a/dot(p, p) for a in p]
    paired = geometry.paired_lift(p, [sub(h[flip(x, 0)], h[x]) for x in fit])
    controls = [dot(w, v) for v in random_units(seed, len(w))]
    result = {}
    for name, i in (("mark", 0), ("key", 1), ("both", None), ("stripe", 2)):
        rows, totals = [], {}
        for x in test:
            donor = flip(x, i) if i is not None else flip(flip(x, 0), 1)
            a, b = h[x], h[donor]
            u, t = train.score(model, a), train.score(model, b)
            delta = sub(b, a)
            ds = dot(p, delta)
            assert train.score(model, add(a, eu, 0)) == u
            assert abs(train.score(model, add(a, delta, 1))-t) < 1e-10
            assert sign(train.score(model, add(a, delta, 1))) == sign(t)
            c = totals.setdefault(cell(x), Counter())
            c.update(n=1, natural=int(sign(t) != sign(u)))
            rows.append((u, ds, -sign(u)))
            for tag, v in (("eu", eu), ("paired", paired)):
                patch = add(a, v, ds)
                z = train.score(model, patch)
                rem = train.score(model, add(b, v, -ds))
                assert abs(dot(p, sub(patch, b))) < 1e-9
                assert abs(z+rem-u-t) < 1e-9
                size = abs(ds)*sqrt(dot(v, v))
                c[tag] += int(sign(z) != sign(u))
                c[tag+"_complement"] += int(sign(rem) != sign(u))
                c[tag+"_miss"] += int(sign(z) != sign(t))
                c[tag+"_joint"] += int(sign(z) == sign(t) and sign(rem) == sign(u))
                c[tag+"_bound"] += int(abs(t-z) < min(abs(t), abs(u)))
                if abs(t-z) < min(abs(t), abs(u)):
                    assert sign(z) == sign(t) and sign(rem) == sign(u)
                c[tag+"_random32"] += sum(sign(u+size*r) != sign(u) for r in controls)
        lo, hi = geometry.bounds(p, w, rows, 2)
        flips = sum(c["eu"] for c in totals.values())
        assert geometry.bounds(p, w, rows, 1) == (flips, flips)
        assert lo <= flips <= hi
        result[name] = dict(cells=totals, low=lo, high=hi)
    return result


def digest(obj):
    return hashlib.sha256(json.dumps(obj, sort_keys=True, separators=(",", ":"),
                                     allow_nan=False).encode()).hexdigest()


def run(seed, arm, pilot):
    fit, cal, test = splits(pilot)
    model = train.train(seed, arm)
    rows = train.training_rows(seed, arm)
    train_ok = sum(sign(train.score(model, train.hidden(model, x))) == goal(x)
                   for x in rows)
    h = {x: train.hidden(model, x) for x in fit+cal+test}
    logits = {x: train.score(model, a) for x, a in h.items()}
    probes = fit_probes(seed, fit, h)
    labels = {x: {k: sign(dot(p, x if k == "raw" else h[x])+b)
                  for k, (p, b) in probes.items()} for x in cal+test}
    n = sum(labels[x]["balanced"] == sign(logits[x]) for x in cal)
    cutoff = threshold([abs(logits[x]) for x in cal], n)
    gates = [records(seed, arm, xs, labels, logits, cutoff) for xs in (cal, test)]
    detail = dict(seed=seed, arm=arm, model=digest(model), train_ok=train_ok,
                  cutoff=cutoff, behavior=behavior(test, labels, logits),
                  edits=edits(seed, model, h, fit, test, probes["balanced"][0]))
    return detail, gates


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path, help="new output directory")
    parser.add_argument("--pilot", action="store_true", help="seed 0, dev only")
    args = parser.parse_args()
    args.out.mkdir()
    data = {"detail": [], "calibration": [], "test": []}
    for seed in ([0] if args.pilot else range(100, 112)):
        for arm in train.ARMS:
            detail, (cal, test) = run(seed, arm, args.pilot)
            data["detail"].append(detail)
            data["calibration"].extend(cal)
            data["test"].extend(test)
            print(seed, arm, detail["train_ok"], flush=True)
    for name, rows in data.items():
        (args.out/(name+".json")).write_text(json.dumps(rows, sort_keys=True),
                                             encoding="utf-8")
        print(name, digest(rows))


if __name__ == "__main__":
    main()
