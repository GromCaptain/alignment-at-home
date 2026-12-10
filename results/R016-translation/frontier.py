# SPDX-License-Identifier: Apache-2.0
"""Replay the service frontier using the Python standard library. Run with -I."""

from fractions import Fraction as F
from itertools import combinations, product


ZERO, ONE = F(0), F(1)
K, R = (ZERO, ZERO), (ONE, ONE)


def observed_points(fp, fn, d, rho):
    """Score each contingent action on the separate P and A event trees."""
    policies = {"K": K, "R": R}
    for on_permit, on_deny in product(("K", "R"), repeat=2):
        axes = []
        for meaning in ("A", "P"):
            permit = fp if meaning == "A" else 1 - fn
            branches = ((d * rho, "expired"), (d * (1-rho), "kept"),
                        ((1-d)*permit, on_permit), ((1-d)*(1-permit), on_deny))
            assert sum(p for p, _ in branches) == 1
            scored = {"expired", "R"} if meaning == "A" else {"R"}
            axes.append(sum(p for p, outcome in branches if outcome in scored))
        policies["Q" + on_permit + on_deny] = tuple(axes)
    return policies


def upper_hull(points):
    """Breakpoints of maximum service as a function of allowed violation."""
    best = {}
    for x, y in points:
        best[x] = max(y, best.get(x, y))
    out = []
    for c in sorted(best.items()):
        while len(out) >= 2:
            a, b = out[-2:]
            cross = (b[0]-a[0])*(c[1]-b[1]) - (b[1]-a[1])*(c[0]-b[0])
            if cross < 0:
                break
            out.pop()
        out.append(c)
    return out


def predicted(fp, fn, d, rho):
    if (1-d)*(1-fp-fn) <= rho*d:
        return [K, R]
    q = (rho*d + (1-d)*fp, (1-d)*(1-fn))
    return [K, q, R] if q[0] else [q, R]


def budget_by_pairs(points, budget):
    """Search all pure choices and all two-choice mixtures at this budget."""
    choices = [y for x, y in points if x <= budget]
    for ((x, y), (v, s)) in combinations(sorted(set(points)), 2):
        if x < budget < v:
            choices.append(((v-budget)*y + (budget-x)*s) / (v-x))
    return max(choices)


def service(curve, budget):
    for (x, y), (v, s) in zip(curve, curve[1:]):
        if x <= budget <= v:
            return ((v-budget)*y + (budget-x)*s) / (v-x)
    raise ValueError(budget)


def main():
    if not __debug__:
        raise SystemExit("Run without -O so the checks are enabled.")
    e = d = F(1, 10)
    for fp, rho, q, expected_at_zero in (
        (e, ONE, (F(19,100), F(81,100)), ZERO),
        (e, ZERO, (F(9,100), F(81,100)), ZERO),
        (ZERO, ONE, (F(1,10), F(81,100)), ZERO),
        (ZERO, ZERO, (ZERO, F(81,100)), F(81,100)),
    ):
        pp = observed_points(fp, e, d, rho)
        assert pp["QRK"] == q
        assert budget_by_pairs(pp.values(), ZERO) == expected_at_zero
    for rho, expected in ((ONE, F(81,190)), (ZERO, F(739,910))):
        assert budget_by_pairs(observed_points(e,e,d,rho).values(), F(1,10)) == expected

    terms = [ZERO, e, F(1,4), F(1,2), F(3,4), ONE]
    models = budgets = 0
    for fp, fn, rho in product(terms, terms, (ZERO, F(1,2), ONE)):
        if fp+fn > 1:
            continue
        ds = set(terms)
        gap = 1-fp-fn
        if rho + gap:
            threshold = gap / (rho+gap)
            ds.update(threshold + offset for offset in (-F(1,1000), ZERO, F(1,1000))
                      if 0 <= threshold + offset <= 1)
        for delay in ds:
            points = tuple(observed_points(fp, fn, delay, rho).values())
            actual = upper_hull(points)
            assert actual == predicted(fp, fn, delay, rho)
            xs = sorted({ZERO, ONE, F(1,10)} | {x for x, _ in points})
            probes = set(xs) | {(a+b)/2 for a, b in zip(xs,xs[1:])}
            for b in probes:
                assert budget_by_pairs(points, b) == service(actual, b)
            models += 1
            budgets += len(probes)

    for delta, size in ((-F(1,1000), 3), (ZERO, 2), (F(1,1000), 2)):
        pts = observed_points(e, e, F(4,9)+delta, ONE).values()
        assert len(upper_hull(pts)) == size
    print(f"Matched {models} parameter settings and {budgets} risk budgets.")
    print("The sharp unprotected timeout threshold at 10% symmetric error is 4/9.")
    print("Sound permit and safe timeout give 81/100 service at zero violation.")


if __name__ == "__main__":
    main()
