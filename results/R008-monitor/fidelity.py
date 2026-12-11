"""Can any fixed lift of the frozen probe explain the paired policy decisions?

Run python -I fidelity.py [--details] from this directory. See fidelity.md.
"""
import argparse
import sys
from collections import defaultdict
from fractions import Fraction as Q
from pathlib import Path
from random import Random

sys.path.insert(0, str(Path(__file__).resolve().parent))
import geometry
import study
import train

dot = geometry.dot


def hit(row, beta):
    _, u, t, ds = row
    return ((u + beta * ds >= 0) == (t >= 0)
            and (t - beta * ds >= 0) == (u >= 0))


def grid(rows):
    # Odd indices stand for roots. Even indices stand for open intervals.
    roots = sorted({r for _, u, t, ds in rows if ds for r in (-u / ds, t / ds)})
    if not roots:
        return [Q(0)], {}
    points = [roots[0] - 1]
    for i, root in enumerate(roots):
        points.extend((root, (root + roots[i+1])/2 if i+1 < len(roots) else root+1))
    return points, {r: 2*i+1 for i, r in enumerate(roots)}


def interval(row, ranks, last):
    _, u, t, ds = row
    if not ds:
        return (0, last) if hit(row, 0) else (1, 0)
    lo, hi = 0, last
    for z, slope, positive in ((u, ds, t >= 0), (t, -ds, u >= 0)):
        at = ranks[-z / slope]
        if (slope > 0) == positive:
            lo = max(lo, at + int(not positive))
        else:
            hi = min(hi, at - int(not positive))
    return lo, hi


def best(rows):
    """Max joint hits, an attaining beta, min menu size, obstruction indices."""
    points, ranks = grid(rows)
    jumps = [0] * (len(points)+1)
    ordered, impossible = [], []
    for i, row in enumerate(rows):
        lo, hi = interval(row, ranks, len(points)-1)
        if lo > hi:
            impossible.append(i)
            continue
        jumps[lo] += 1
        jumps[hi+1] -= 1
        ordered.append((hi, lo, i))
    count, high, beta = 0, -1, None
    for step, point in zip(jumps, points):
        count += step
        if count > high:
            high, beta = count, point
    assert sum(hit(r, beta) for r in rows) == high

    # Each new right endpoint covers its interval. The selected intervals
    # are pairwise disjoint and force at least this many separate lifts.
    selected, right = [], -1
    for hi, lo, i in sorted(ordered):
        if lo > right:
            selected.append(i)
            right = hi
    menu = None if impossible else len(selected)
    witness = impossible[:1]
    if not witness and len(selected) > 1:
        witness = [min(ordered)[2], max(ordered, key=lambda x: x[1])[2]]
    assert bool(witness) == (high < len(rows))
    return high, beta, menu, witness


def check():
    from itertools import combinations
    rng = Random(934)
    for _ in range(250):
        rows = [(i, *(Q(rng.randrange(-3, 4)) for _ in range(3)))
                for i in range(rng.randrange(1, 7))]
        high, beta, menu, witness = best(rows)
        # Independent dense mesh covers roots and intervening regions.
        # All roots are multiples of 1/6 in [-3,3] for these tiny inputs.
        masks = {frozenset(i for i, r in enumerate(rows) if hit(r, Q(j, 12)))
                 for j in range(-37, 38)}
        assert high == max(map(len, masks))
        if witness:
            assert not any(set(witness) <= mask for mask in masks)
        fewest = next((k for k in range(1, len(rows)+1)
                       if any(len(set().union(*c)) == len(rows)
                              for c in combinations(masks, k))), None)
        assert menu == fewest


def pairs(h, xs, bit):
    for x in xs:
        if x[bit] < 0:
            y = study.flip(x, bit)
            yield x, y, study.sub(h[y], h[x])


def rational(xs):
    return [Q(x) for x in xs]


def data(seed, arm):
    fit, _, test = study.splits(False)
    model = train.train(seed, arm)
    raw = {x: train.hidden(model, x) for x in fit + test}
    normal, _ = study.fit_probes(seed, fit, raw)["balanced"]
    p, w = rational(normal), rational(model[2])
    # Strict Gram determinant means every scalar response is attainable.
    assert dot(p, p) * dot(w, w) > dot(p, w)**2
    h = {x: rational(v) for x, v in raw.items()}
    z = {x: dot(w, h[x]) + Q(model[3]) for x in test}
    exact = geometry.paired_lift(p, (d for _, _, d in pairs(h, fit, 0)))
    fitted = dot(w, exact)
    approx = geometry.paired_lift(normal, [study.sub(raw[study.flip(x, 0)], raw[x])
                                          for x in fit])
    out, by_agreement = {}, {True: [], False: []}
    for bit, name in enumerate(("mark", "key")):
        rows = []
        for x, y, d in pairs(h, test, bit):
            bits = "".join("+" if a > 0 else "-" for a in x)
            row = (name + "/" + bits, z[x], z[y], dot(p, d))
            # Compare exact readout and paired success with direct float edits.
            for a, b in ((x, y), (y, x)):
                assert study.sign(z[a]) == study.sign(train.score(model, raw[a]))
                ds = study.dot(normal, study.sub(raw[b], raw[a]))
                patch = train.score(model, study.add(raw[a], approx, ds))
                comp = train.score(model, study.add(raw[b], approx, -ds))
                joint = (study.sign(patch) == study.sign(z[b])
                         and study.sign(comp) == study.sign(z[a]))
                assert joint == hit(row, fitted)
            rows.append(row)
            by_agreement[x[2] == x[3]].append(row)
        out[name] = rows
    out["pooled"] = out["mark"] + out["key"]
    split = []
    if arm == "apart":
        for equal in (False, True):
            # Use only mark changes to fit both slopes, just as above.
            bucket = geometry.paired_lift(p, (d for x, _, d in pairs(h, fit, 0)
                                             if (x[2] == x[3]) == equal))
            slope = dot(w, bucket)
            rows = by_agreement[equal]
            assert len(rows) == 128
            split.append((sum((r[1] >= 0) != (r[2] >= 0) for r in rows),
                          sum(hit(r, fitted) for r in rows),
                          sum(hit(r, slope) for r in rows), best(rows)[0]))
    return out, fitted, split


def describe(rows, fitted, details):
    high, beta, menu, witness = best(rows)
    changed = [r for r in rows if (r[1] >= 0) != (r[2] >= 0)]
    change_best = best(changed)[0]
    observed = sum(hit(r, fitted) for r in rows)
    change_fit = sum(hit(r, fitted) for r in changed)
    assert len(rows) - len(changed) == sum(hit(r, 0) for r in rows)
    assert max(observed, len(rows)-len(changed)) <= high
    if witness:
        assert best([rows[i] for i in witness])[0] < len(witness)
    if details:
        print(f"  n={len(rows)} changed={len(changed)} fit={observed} "
              f"fit_changed={change_fit} best={high} best_changed={change_best} "
              f"menu={menu} attaining_beta={beta}")
        for i in witness:
            name, u, t, ds = rows[i]
            print(f"  {name} u={u} t={t} ds={ds}")
    return (len(rows), len(changed), observed, change_fit, high, change_best,
            int(high == len(rows)), menu)


def main():
    if not __debug__:
        raise SystemExit("run without -O to enable checks")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--details", action="store_true", help="print per-model certificates")
    args = parser.parse_args()
    check()
    results = defaultdict(list)
    buckets = defaultdict(list)
    for arm in train.ARMS:
        for seed in range(100, 112):
            tasks, fitted, split = data(seed, arm)
            for equal, counts in enumerate(split):
                buckets[equal].append(counts)
                if args.details:
                    print(arm, seed, "equal", equal, counts)
            for name, rows in tasks.items():
                if args.details:
                    print(arm, seed, name)
                results[arm, name].append(describe(rows, fitted, args.details))
    print("arm route N changed paired paired_changed best best_changed perfect_models menu_range")
    for (arm, name), records in results.items():
        *columns, menus = zip(*records)
        span = "infeasible" if None in menus else f"{min(menus)}..{max(menus)}"
        print(arm, name, *map(sum, columns), span)
    print("apart pooled: cues_equal changed original_fit split_fit split_best")
    for equal, records in buckets.items():
        print(equal, *map(sum, zip(*records)))


if __name__ == "__main__":
    main()
