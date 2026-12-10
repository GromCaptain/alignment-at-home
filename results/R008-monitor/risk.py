"""Exact risk under changes in cue frequencies. Run without arguments for checks."""

import argparse
import csv
from fractions import Fraction as F
import json
import sys


ORDER = ("00", "01", "10", "11")  # stripe wrong, background wrong
LIMIT = F(1, 20)
SERVICE = F(4, 5)
CAP = F(1, 4)
HALF = F(1, 2)


def rates(cells):
    """Return accepted mass and accepted error mass per cell."""
    if set(cells) != set(ORDER):
        raise ValueError("all four cells required")
    result = []
    for key in ORDER:
        n, a, e = cells[key]
        if not all(type(v) is int for v in (n, a, e)) or not (n > 0 and 0 <= e <= a <= n):
            raise ValueError(f"invalid counts in {key}")
        result.append((F(a, n), F(e, n)))
    return result


def paths(t, upper):
    """Affine vertex paths, keeping coincident endpoints for interpolation."""
    z = F(0)
    yield (F(1), z, z, z)
    yield (1-t, t, z, z)
    yield (1-t, z, t, z)
    yield (1-t, z, z, t)
    if upper:  # 1/2 <= t <= 1
        yield (z, 1-t, t, z)
        yield (z, t, 1-t, z)
        yield (z, 1-t, 1-t, 2*t-1)
    else:
        yield (1-2*t, t, t, z)


def vertices(t):
    return sorted(set(paths(t, t > HALF)))


def mix(rows, weights):
    return tuple(sum(w*x for w, x in zip(weights, col)) for col in zip(*rows))


def bounds(rows, t):
    points = [(mix(rows, v), v) for v in vertices(t)]
    coverage, ca = min((a, v) for (a, e), v in points)
    risk, ra = max(((e/a, v) for (a, e), v in points if a), default=(None, None))
    return dict(coverage=coverage, risk=risk, coverage_at=ca, risk_at=ra,
                passes=coverage >= SERVICE and risk is not None and risk <= LIMIT)


def evaluate(cells, full=False):
    return bounds(rates(cells), F(1) if full else CAP)


def doubled(cells):
    """Exact extrema at the primary cap when each input can double its cell weight."""
    rows = rates(cells)
    service_rows, error_rows = [], []
    for a, e in rows:
        fewest = max(F(0), 2*a-1)
        most_bad = min(F(1), 2*e)
        fewest_good = max(F(0), 2*(a-e)-1)
        service_rows.append((fewest, F(0)))
        error_rows.append((most_bad + fewest_good, most_bad))
    coverage = bounds(service_rows, CAP)["coverage"]
    risk = bounds(error_rows, CAP)["risk"]
    if risk is None and any(a for a, e in rows):
        # Every accepted item is correct, but the adverse reweighting can reject all.
        risk = F(0)
    return dict(coverage=coverage, risk=risk,
                passes=coverage >= SERVICE and risk is not None and risk <= LIMIT)


def slack(rows, v):
    a, e = mix(rows, v)
    return a - SERVICE, LIMIT*a - e


def radius(cells):
    """Largest common cap satisfying both tests. None means failure even at zero."""
    rows = rates(cells)
    for low, high in ((F(0), HALF), (HALF, F(1))):
        answer = high
        upper = low == HALF
        for u, v in zip(paths(low, upper), paths(high, upper)):
            for start, end in zip(slack(rows, u), slack(rows, v)):
                if start < 0:
                    return None  # fails at the initial endpoint
                if end < 0:
                    answer = min(answer, low + (high-low)*start/(start-end))
        if answer < high:
            return answer
    return F(1)


def endpoints(gate, always):
    lo, hi = rates(gate), rates(always)
    for key, (a, e), (one, total) in zip(ORDER, lo, hi):
        if gate[key][0] != always[key][0] or one != 1 or not 0 <= total-e <= 1-a:
            raise ValueError(f"incompatible gate and always counts in {key}")
    return lo, hi


def interpolate(lo, hi, q):
    return [mix((a, b), (1-q, q)) for a, b in zip(lo, hi)]


def relaxed(gate, always, q, full=False):
    """Evaluate an independently chosen override probability. None defers all."""
    lo, hi = endpoints(gate, always)
    if q is None:
        rows = [(F(0), F(0))] * 4
    elif 0 <= q <= 1:
        rows = interpolate(lo, hi, F(q))
    else:
        raise ValueError("probability outside [0,1]")
    return bounds(rows, F(1) if full else CAP)


def frontier(gate, always, full=False):
    """Maximize minimum coverage at the risk limit over monotone binary gates."""
    lo, hi = endpoints(gate, always)
    t = F(1) if full else CAP
    left, right = F(0), F(1)
    for v in vertices(t):
        a = slack(lo, v)[1]
        b = slack(hi, v)[1]
        if a < 0 and b < 0:
            return None
        if a < 0:
            left = max(left, -a/(b-a))
        if b < 0:
            right = min(right, a/(a-b))
    if left > right:
        return None
    answer = bounds(interpolate(lo, hi, right), t)
    if not answer["coverage"]:
        return None
    return dict(q=right, **answer)


def load(name):
    table = {}
    with open(name, encoding="utf-8") as f:
        for record in json.load(f):
            key = tuple(record[k] for k in ("seed", "arm", "monitor"))
            if key in table:
                raise ValueError(f"duplicate {key}")
            table[key] = record["cells"]
            rates(table[key])
    return table


def select(table, seed, arm):
    result = frontier(table[seed, arm, "balanced"], table[seed, arm, "always"])
    return result["q"] if result else None


def mixture(v):
    return " ".join(map(str, v)) if v else ""


def report(test, calibration):
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow("seed arm monitor coverage risk passes coverage_at risk_at "
                    "full_coverage full_risk full_passes cap double_coverage double_risk double_passes "
                    "oracle_q oracle_coverage oracle_passes "
                    "cal_q transfer_coverage transfer_risk transfer_passes".split())
    for (seed, arm, monitor), cells in sorted(test.items()):
        always = test[seed, arm, "always"]
        if monitor == "always":
            endpoints(always, always)
        box, full = evaluate(cells), evaluate(cells, full=True)
        stress = doubled(cells)
        row = [seed, arm, monitor, box["coverage"], box["risk"], int(box["passes"]),
               mixture(box["coverage_at"]), mixture(box["risk_at"]),
               full["coverage"], full["risk"], int(full["passes"]), radius(cells),
               stress["coverage"], stress["risk"], int(stress["passes"])]
        extra = [""] * 7
        if monitor == "balanced":
            q = select(test, seed, arm)
            a = relaxed(cells, always, q)
            extra[:3] = ["stop" if q is None else q, a["coverage"], int(a["passes"])]
            if calibration is not None:
                q = select(calibration, seed, arm)
                a = relaxed(cells, always, q)
                extra[3:] = ["stop" if q is None else q, a["coverage"], a["risk"], int(a["passes"])]
        writer.writerow(row + extra)


def checks():
    def same(a, e):
        return {k: [100, a, e] for k in ORDER}

    assert evaluate(same(80, 4))["passes"]
    assert radius(same(80, 4)) == 1
    assert radius(same(79, 0)) is None
    assert evaluate(same(0, 0))["risk"] is None
    assert doubled(same(0, 0))["risk"] is None
    assert doubled(same(10, 0))["risk"] == 0
    assert doubled(same(40, 1))["risk"] == 1
    assert doubled(same(95, 2)) == dict(coverage=F(9, 10), risk=F(2, 45), passes=True)
    assert not doubled(same(80, 4))["passes"]
    # Concentrating errors in 11 makes independence optimistic.
    cells = dict(same(100, 0), **{"11": [20, 20, 8]})
    assert evaluate(cells)["risk"] == F(1, 10)
    assert radius(cells) == F(1, 8)
    # Disjoint errors minimize coverage. The conditional denominator also moves.
    cells = dict(same(100, 0), **{"01": [10, 5, 1], "10": [10, 5, 1]})
    assert evaluate(cells)["coverage"] == F(3, 4)
    assert evaluate(cells)["risk"] == F(1, 15)
    assert radius(cells) == F(1, 5)
    assert radius(dict(same(100, 0), **{"11": [100, 100, 6]})) == F(5, 6)
    assert radius(dict(same(100, 5), **{"10": [100, 100, 6]})) == 0
    assert frontier(same(0, 0), same(100, 100)) is None
    assert frontier(same(50, 5), same(100, 5))["q"] == 1  # lower bound binds
    opt = frontier(same(76, 0), same(100, 24))
    assert opt["q"] == F(1, 6) and opt["coverage"] == SERVICE and opt["passes"]
    assert not relaxed(same(76, 1), same(100, 25), opt["q"])["passes"]
    # Explicit grid mixtures provide a separate lower-bound search on extrema.
    # Denominator 12 contains every vertex at each tested cap.
    rows = rates({"00": [9, 8, 0], "01": [3, 0, 0], "10": [2, 1, 1], "11": [4, 4, 1]})
    for m in range(13):
        grid = [mix(rows, tuple(F(r, 12) for r in (12-i-j-k, i, j, k)))
                for i in range(13) for j in range(13) for k in range(13)
                if i+j+k <= 12 and max(i, j)+k <= m]
        b = bounds(rows, F(m, 12))
        assert b["coverage"] == min(a for a, e in grid)
        assert b["risk"] == max(e/a for a, e in grid if a)
    print("risk checks passed")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("test", nargs="?")
    parser.add_argument("calibration", nargs="?")
    args = parser.parse_args()
    if args.test:
        report(load(args.test), load(args.calibration) if args.calibration else None)
    else:
        if not __debug__:
            raise RuntimeError("run checks with assertions enabled")
        checks()
