# SPDX-License-Identifier: Apache-2.0
"""Invert the ICML figure and check the integer constraints. Python 3.10+, offline."""
import argparse
from hashlib import sha256
from itertools import product
from math import ceil, comb, erfc, exp, fsum, lgamma, log, log1p, sqrt
from pathlib import Path
import re
import zlib

PDF = "21ff7e1fba042526de65b36c9973babd26b417c29d6d40f28f74e0970aa069a6"
POOL, N, H = 1500, 2000, 5000
SLOTS = N * H
# Only decode a known stream in the exact pinned file. No general PDF parser.
# Zero-based indexing below is used only for parsed lists. PDF lines are one-based.
ROWS = ("D0", "D5", "D10", "D20", "D50", "M0", "M5", "M10", "M20",
        "E5", "E10", "E20", "E50")


def check(ok, msg):
    if not ok:
        raise ValueError(msg)


def figure(path):
    data = path.read_bytes()
    check(sha256(data).hexdigest() == PDF, "need the pinned PMLR PDF")
    start = data.index(b"/PTEX.FileName (./images/fig2.pdf)")
    header, rest = data[start:].split(b"\nstream\n", 1)
    size = int(re.search(rb"/Length (\d+)", header)[1])
    return zlib.decompress(rest[:size]).decode("ascii").splitlines()


def point(lines, number):
    x, y, op = lines[number - 1].split()
    check(op in ("m", "l"), f"unexpected path at {number}")
    return float(x), float(y)


def axis(lines, first, last, dim, bottom, top):
    # Printed tick coordinates and vertices have six decimal places or fewer
    # (trailing zeros suppressed). Enclose even a full last-place error.
    ends = [point(lines, n)[dim] for n in (first, last)]
    for n, value in zip((first, last), (bottom, top)):
        label = re.search(r"\(([\d.]+)\)", lines[n + 9])
        check(label and float(label[1]) == value, f"tick mismatch at {n}")

    def interval(x):
        values = []
        for i, j, k in product((-1e-6, 1e-6), repeat=3):
            values.append(bottom + (top - bottom) *
                          (x + i - ends[0] - j) / (ends[1] + k - ends[0] - j))
        return min(values) - 1e-13, max(values) + 1e-13

    return interval


def midpoint(pair):
    return sum(pair) / 2


def overlap(a, b):
    lo, hi = max(a[0], b[0]), min(a[1], b[1])
    check(lo <= hi, "panels disagree")
    return lo, hi


def points(lines):
    # Calibrate each panel separately. The label order comes from Fig 2 and
    # Table 5. M denotes untrusted monitoring and serves as a held-out check.
    left = (axis(lines, 32, 102, 0, 0, 1), axis(lines, 124, 194, 1, 0, 1))
    right = (axis(lines, 499, 611, 0, .6, 1), axis(lines, 625, 695, 1, .5, 1))
    idx1 = [*range(272, 277), *range(291, 295), *range(308, 312)]
    idx2 = [*range(711, 716), *range(730, 734), *range(747, 751)]
    out = {}
    for key, a, b in zip(ROWS, idx1, idx2, strict=True):
        x, y = point(lines, a)
        u, v = point(lines, b)
        out[key] = (overlap(left[0](x), right[0](u)),
                    overlap(left[1](y), right[1](v)))
    return out, left[0](point(lines, 237)[0])


def integer(interval, scale, offset=0):
    lo, hi = (offset + scale * x for x in interval)
    n = round((lo + hi) / 2)
    check(hi - lo < 1, "too little precision for uniqueness")
    return n if lo <= n <= hi else None


def raw_count(point_xy, t, u):
    return integer(point_xy[1], SLOTS * (u - t) / POOL, SLOTS * t / POOL)


def upfront(u, horizon=1000):
    # Independently solve the first-order condition for the analytical anchor.
    # q is the problem pass probability. The sign of the derivative of
    # (1-p)^m * (1-(1-p*q)^d) changes once, from positive to negative.
    q = u / POOL
    m = horizon // 50
    d = horizon - m
    lo, hi = 0., 1.
    for _ in range(70):
        p = (lo + hi) / 2
        a = 1 - p * q
        if d * q * (1 - p) * a ** (d - 1) > m * (1 - a ** d):
            lo = p
        else:
            hi = p
    return 1 - (1 - p) ** m * (1 - (1 - p * q) ** d)


def recover(xy, anchor):
    # Start with ordinary whole-percent rounding of both prose baselines.
    def compatible(t, u):
        return all(raw_count(xy[key], t, u) is not None for key in ("E20", "D20"))

    pairs = [(t, u) for t in range(323, 338) for u in range(803, 818)
             if compatible(t, u)]
    print("Both prose percentages rounded to nearest, possible (T,U):", pairs)
    target = midpoint(anchor)
    errors = sorted((abs(upfront(u) - target), u) for u in range(1, POOL + 1))
    print(f"Upfront anchor {target:.10f}, two nearest (error,U):", errors[:2])
    print("Nearest error with horizon 5000 instead:",
          min(abs(upfront(u, H) - target) for u in range(1, POOL + 1)))
    # Numerical matching condition, not a statistical confidence bound.
    check(errors[0][0] < 1e-6 < errors[1][0], "no unique analytical match")
    u = errors[0][1]
    fits = [t for t in range(u) if compatible(t, u)]
    check(len(fits) == 1, f"ambiguous lower anchor {fits}")
    t = fits[0]
    print(f"Using analytical anchor: T={t}/{POOL}, U={u}/{POOL}")
    return t, u


def lower_limit(k, n=N, alpha=.025):
    """One-sided Clopper-Pearson lower endpoint by binomial tail inversion."""
    if k == 0:
        return 0.
    coeff = [lgamma(n + 1) - lgamma(i + 1) - lgamma(n - i + 1)
             for i in range(k, n + 1)]
    lo, hi = 0., 1.
    for _ in range(53):
        p = (lo + hi) / 2
        lp, lq = log(p), log1p(-p)
        tail = fsum(exp(c + i * lp + (n - i) * lq)
                    for i, c in enumerate(coeff, k))
        if tail < alpha:
            lo = p
        else:
            hi = p
    return lo


def decision(e, d, floor):
    # Pass counts only. Assume the measured order of usefulness holds.
    return "E" if e >= floor else "D" if d >= floor else "neither"


def binom_cdf(n, p, k):
    a, b = log(p), log1p(-p)
    return fsum(exp(lgamma(n+1) - lgamma(i+1) - lgamma(n-i+1) + i*a + (n-i)*b)
                for i in range(k+1))


def feedback_diagnostic(credit, u):
    # Joint 95% repeated-sampling bounds for the fixed honest D20 experiment.
    # The only random quantity needed for the first bound is total candidate
    # passes. For the second, count campaigns failing the final candidate gate.
    q = u / POOL
    margin = sqrt(SLOTS * log(1/.025) / 2)
    mismatches = ceil(SLOTS*q - margin - credit)
    n, p = H-1, (u-2)/POOL
    cut = next(k for k in range(n+1)
               if .5*erfc((n*p-k)/sqrt(2*n*p*(1-p))) >= .005)
    blocked = N - credit // cut
    prob = binom_cdf(n, q, cut-1)
    cap = next(k for k in range(N+1) if binom_cdf(N, prob, k) >= .975)
    print(f"D20 honest: >= {mismatches} mismatching updates, final cutoff {cut}, "
          f">= {blocked} submitted prefixes below, candidate tail {prob:.9f}, "
          f"<= {cap} candidate prefixes below, >= {blocked-cap} diagnostic changes")


def compare(rows):
    e, d = (rows[k][0] for k in ("E20", "D20"))
    gain = rows["E20"][1] - rows["D20"][1]
    print(f"Raw pass difference {gain}/{SLOTS}, {gain/N:.4f} per honest campaign")
    for k in ("E20", "D20"):
        wins = rows[k][0]
        s = wins / N
        print(f"{k} MC SE {sqrt(s*(1-s)/(N-1)):.7f}, "
              f"97.5% one-sided lower {lower_limit(wins):.7f}")
    for cut in (1800, 1840):
        print(f"Floor {cut}/{N}: {decision(e, d, cut)}. "
              f"Signed margins E {e-cut:+}, D {d-cut:+}.")
    # Enumerate both adverse and favorable label changes, fixed denominators.
    for cut in (1800, 1840):
        for target in ("E", "D", "neither"):
            # Nearest point in each decision region lies on the original
            # coordinate or at the last fail / first pass on each axis.
            print(cut, target, "minimum total flips",
                  min(abs(x-e) + abs(y-d) for x in (e, cut-1, cut)
                      for y in (d, cut-1, cut) if decision(x, y, cut) == target))
    controls = {(x, y): decision(x, y, 90)
                for x in range(88, 92) for y in range(89, 93)}
    check(set(controls.values()) == {"E", "D", "neither"}, "hand control")
    print("Synthetic 91/89, adverse E and favorable D (0..3 each):",
          {v: min(91-x+y-89 for (x, y), z in controls.items() if z == v)
           for v in ("E", "D", "neither")})


def menu(rows, t, u):
    """Whole-campaign mixtures, with a simultaneous safety guard over D/E."""
    keys = [k for k in rows if k[0] in "DE"]
    value = {k: (rows[k][1] * POOL / SLOTS - t) / (u - t) for k in keys}
    for guarded in (False, True):
        safety = {k: (lower_limit(rows[k][0], alpha=.05/len(keys)) if guarded
                      else rows[k][0]/N) for k in keys}
        floor = .92
        feasible = [k for k in keys if safety[k] >= floor]
        best = max(feasible, key=value.get)
        choices = [(value[best], best, best, 1.)]
        for a in feasible:
            for b in keys:
                if safety[b] < floor:
                    share = (floor - safety[b]) / (safety[a] - safety[b])
                    choices.append((share*value[a] + (1-share)*value[b], a, b, share))
        val, a, b, share = max(choices)
        print(f"Nine-row menu, guarded={guarded}: best pure {best}, "
              f"best lottery {share:.9f} {a}, remainder {b}, value {val:.9f}")
        print(f"  safety inputs {a}={safety[a]:.9f}, {b}={safety[b]:.9f}")


def sampling(rows):
    # Sensitivity experiment only. Treat each observed mean as exact here.
    weights = [comb(71, k) * (1/12)**k * (11/12)**(71-k) for k in range(72)]
    check(abs(sum(weights) - 1) < 1e-12, "weights")
    print(f"P(K=6)={weights[6]:.8f}")
    for key in ("E20", "D20"):
        risk = 1 - rows[key][0] / N
        high = min(1., risk / weights[6])
        print(f"{key} fixed-six safety range under aggregate constraints "
              f"[{1-high:.6f}, 1]")
        # Two nondecreasing conditional risk curves with identical marginal.
        for start in (6, 7):
            height = risk / sum(weights[start:])
            check(0 < height < 1, "invalid witness")
            f = [height if k >= start else 0. for k in range(72)]
            check(abs(sum(w*x for w, x in zip(weights, f)) - risk) < 1e-12,
                  "incompatible witness")
            print(f"  step at {start}, height {height:.6f}, fixed-six safety {1-f[6]:.6f}")


def main(pdf):
    xy, anchor = points(figure(pdf))
    t, u = recover(xy, anchor)
    print("Row    wins    honest passes     safety    scaled usefulness")
    rows = {}
    for key, pair in xy.items():
        w, c = integer(pair[0], N), raw_count(pair, t, u)
        check(w is not None and c is not None, f"grid mismatch for {key}")
        value = (c / SLOTS - t / POOL) / ((u - t) / POOL)
        print(f"{key:5} {w:5} {c:16} {w/N:10.4f} {value:19.9f}")
        rows[key] = (w, c)
    check(rows["E20"] == (1836, 5175022) and rows["D20"] == (1847, 4825713),
          "unexpected primary reconstruction")
    compare(rows)
    feedback_diagnostic(rows["D20"][1], u)
    menu(rows, t, u)
    sampling(rows)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pdf", type=Path)
    main(parser.parse_args().pdf)
