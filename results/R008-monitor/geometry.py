"""Linear probe interchange under a change of coordinates. See geometry.md.

Run with python -I geometry.py. Only bounds() forces exact rational arithmetic.
"""

from fractions import Fraction as Q
from itertools import product
from random import Random


def dot(u, v):
    return sum(a * b for a, b in zip(u, v, strict=True))


def paired_lift(p, differences):
    """Fit the direction per unit probe change on donor minus recipient vectors."""
    numer = [0] * len(p)
    denom = 0
    for vector in differences:
        ds = dot(p, vector)
        numer = [a + ds * b for a, b in zip(numer, vector, strict=True)]
        denom += ds * ds
    if not denom:
        raise ValueError("no probe variation within pairs")
    return [a / denom for a in numer]


def bounds(p, w, rows, kappa):
    """Sharp min/max target hits over one recoding with condition number <= kappa.

    p is the fixed probe normal, w the linear policy normal. Each row contains
    (recipient logit, donor minus recipient probe score, target sign). Ties
    predict +1. Floats are interpreted as their exact stored values.
    """
    p, w, k = tuple(map(Q, p)), tuple(map(Q, w)), Q(kappa)
    pp = dot(p, p)
    if not pp or k < 1:
        raise ValueError("need a nonzero probe and kappa >= 1")
    center = dot(w, p) / pp
    radius2 = (dot(w, w) / pp - center**2) * ((k - 1 / k) / 2)**2

    # Sweep the scalar logit response from left to right. At a shared root
    # all crossing rows predict +1 simultaneously, including opposite slopes.
    hits = 0
    jumps = {}
    for logit, delta, target in rows:
        z, ds = Q(logit), Q(delta)
        if target not in (-1, 1):
            raise ValueError("target must be -1 or +1")
        if not ds:
            hits += (z >= 0) == (target == 1)
            continue
        left = int((ds < 0) == (target == 1))
        hits += left
        at, after = jumps.get(-z / ds, (0, 0))
        jumps[-z / ds] = at + int(target == 1) - left, after + 1 - 2 * left

    candidates = []
    for root, (at, after) in sorted(jumps.items()):
        gap = root - center
        # Compare with possibly irrational endpoints without extracting roots.
        if gap < 0 and gap**2 > radius2:
            hits += after
            continue
        if gap > 0 and gap**2 > radius2:
            break
        if gap > 0 or gap**2 < radius2:  # an interval before this root
            candidates.append(hits)
        candidates.append(hits + at)
        if gap >= 0 and gap**2 == radius2:  # closed right endpoint
            return min(candidates), max(candidates)
        hits += after
    candidates.append(hits)
    return min(candidates), max(candidates)


def _witnesses():
    def mv(matrix, x):
        return tuple(dot(row, x) for row in matrix)

    def transport(matrix, x):
        (a, b), (c, d) = matrix
        det = a * d - b * c
        return mv(((d / det, -c / det), (-b / det, a / det)), x)

    p, w = (Q(1), Q(0)), (Q(0), Q(1))
    for t in (1, -1):
        shear = ((Q(1), 0), (-t, Q(1)))
        # A = I - uu^T / 10 for u=(1,2t). Eigenvalues 1 and 1/2.
        edge = ((Q(9, 10), Q(-t, 5)), (Q(-t, 5), Q(3, 5)))
        for matrix, expected in ((shear, t), (edge, Q(3 * t, 4))):
            probe, head = transport(matrix, p), transport(matrix, w)
            beta = dot(probe, head) / dot(probe, probe)
            assert beta == expected
            diffs = []
            for g, c in product((-1, 1), repeat=2):
                h, donor = mv(matrix, (g, c)), mv(matrix, (-g, c))
                assert dot(probe, h) == g and dot(head, h) == dot(head, donor) == c
                ds = dot(probe, donor) - dot(probe, h)
                patch = tuple(a + ds * b / dot(probe, probe) for a, b in zip(h, probe))
                assert dot(probe, patch) == -g and dot(head, patch) == c - 2 * g * beta
                if g == c:
                    assert ((dot(head, patch) > 0) != (c > 0)) == (t == 1)
                diffs.append(tuple(a - b for a, b in zip(donor, h)))
            lift = paired_lift(probe, diffs)
            assert tuple(lift) == mv(matrix, (1, 0))
            assert dot(head, lift) == 0
            # Confounded calibration pairs instead move both signs together.
            wrong = paired_lift(probe, [mv(matrix, (2, 2))])
            assert dot(head, wrong) == 1


def _sweep_checks():
    p, w = (1, 0), (0, 1)
    assert bounds(p, w, [(1, -2, -1), (-1, 2, 1)], 2) == (0, 2)
    # The only simultaneous hit occurs at the shared root on the right endpoint.
    pair = [(-3, 4, 1), (3, -4, 1)]
    assert bounds(p, w, pair, 2) == (1, 2)
    assert bounds(p, w, pair, Q(1999, 1000)) == (1, 1)
    assert bounds(p, (1, 0), pair, 100) == (1, 1)
    # Irrational radius 3 sqrt(2)/4. Two roots straddle the upper endpoint.
    assert bounds((1, 0, 0), (0, 1, 1), [(-1060, 1000, 1), (-1061, 1000, 1)], 2) == (0, 1)
    rng = Random(21)
    for _ in range(500):
        # In 2D with p=e1 both endpoints are rational. Independently score
        # each breakpoint and midpoint, including degenerate intervals.
        a, b = rng.randrange(-3, 4), rng.randrange(-3, 4)
        k = Q(rng.randrange(1, 6))
        r = abs(b) * (k - 1 / k) / 2
        rows = [(rng.randrange(-5, 6), rng.randrange(-4, 5), rng.choice((-1, 1)))
                for _ in range(rng.randrange(20))]
        roots = {Q(-z, s) for z, s, _ in rows if s}
        cuts = sorted({a - r, a + r} | {x for x in roots if abs(x - a) <= r})
        grid = cuts + [(x + y) / 2 for x, y in zip(cuts, cuts[1:])]
        hits = [sum((z + s * x >= 0) == (y == 1) for z, s, y in rows) for x in grid]
        assert bounds(p, (a, b), rows, k) == (min(hits), max(hits))


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("run without -O to enable checks")
    _witnesses()
    _sweep_checks()
    print("Geometry checks passed (recodings, paired lifts, endpoints, 500 sweeps).")
