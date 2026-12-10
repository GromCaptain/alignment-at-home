# SPDX-License-Identifier: Apache-2.0
"""Hard budget when the split is randomized before seeing either stream."""

from fractions import Fraction as F
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from minimum import ALPHA, PLAN, BAD, LIMIT, SCALE, boundary, rounded


if not __debug__:
    raise SystemExit("Run without -O so the certificate checks execute.")

CAP = 7252
# Weight in thousandths, first budget, extra-pass first cutoff, base trial cutoff.
RULE = [(749, 6459, 4, 48), (184, 6444, 2, 49), (67, 6443, 3, 49)]


def rates(f, b, up):
    """Try at K <= 13. Certify at J <= j or (J == j+1 and K <= k)."""
    attempts = passes = 0
    for w, n, k, j in RULE:
        p = rounded(n, f, 13, up)
        q = rounded(CAP-n, b, j+1, up)
        attempts += w*sum(p)
        passes += w*(sum(p)*sum(q[:-1]) + sum(p[:k+1])*q[-1])
    return F(attempts, 1000*SCALE), F(passes, 1000*SCALE*SCALE)


def cover(lo, hi, depth=0):
    # Each factor increases as its own bit rate falls (including the trial
    # point mass throughout this range). Use opposite ends of the interval.
    assert depth < 40
    assert all(boundary(hi) > F(j+1, CAP-n) for _, n, _, j in RULE)
    cap = rates(lo, boundary(hi), True)[1]
    if cap <= ALPHA:
        return 1, cap
    mid = (lo+hi)/2
    left, x = cover(lo, mid, depth+1)
    right, y = cover(mid, hi, depth+1)
    return left+right, max(x, y)


def feasible():
    assert sum(w for w, *_ in RULE) == 1000
    size = rates(LIMIT, 0, True)[0]
    power = rates(PLAN, BAD, False)[1]
    intervals, upper = cover(F(0), LIMIT)
    assert size <= ALPHA and power >= 1-ALPHA and upper <= ALPHA
    assert size < F(".04999653") and power > F(".95000413")
    assert intervals == 331 and upper < F(".04999998")
    print("Try upper, power lower", float(size), float(power))
    print("Boundary intervals, maximum upper", intervals, float(upper))


# Prices X/D for trying at LIMIT and Y/D for certification at the post null.
X, Y, D = 105000, 9425, 100000
POST = F(".00138")


def envelope(n, m, free_trial=False):
    """Upper bound on planning power after charging the two errors.

    Both multipliers are shared by every split. The optional shortcut for
    small n lets every attempt certify with no second price.
    """
    k = min(n, 48)
    p = rounded(n, PLAN, k, True)
    a = rounded(n, LIMIT, k, False)
    omitted = SCALE - sum(rounded(n, PLAN, k, False))
    credit = ALPHA*(X+Y)/D
    if free_trial:
        value = sum(max(0, D*u-X*v) for u, v in zip(p, a))
        return credit + F(value, D*SCALE) + F(omitted, SCALE)
    t = rounded(n, POST, k, False)
    j = min(m, 320)
    q = rounded(m, BAD, j, True)
    z = rounded(m, boundary(POST), j, False)
    omitted += SCALE - sum(rounded(m, BAD, j, False))
    # Given the pre-trial count, take every profitable post count.
    # A decision not to try has value zero.
    value = 0
    for u, v, w in zip(p, a, t):
        trial = sum(max(0, D*u*r-Y*w*s) for r, s in zip(q, z))
        value += max(0, trial-X*v*SCALE)
    return credit + F(value, D*SCALE*SCALE) + F(omitted, SCALE)


def exclude(lo, hi):
    # Relax all n in [lo, hi] by supplying the largest allowance of each kind.
    upper = envelope(hi, CAP-1-lo)
    if upper < 1-ALPHA:
        return 1, upper
    assert lo < hi, (lo, float(upper))
    mid = (lo+hi)//2
    left, x = exclude(lo, mid)
    right, y = exclude(mid+1, hi)
    return left+right, max(x, y)


def necessary():
    # The post-boundary witness fits the starting protected return ceiling.
    y = 3*boundary(POST)
    assert 0 < POST < LIMIT and y >= 0 and POST+y <= F(".4")
    assert F(26, 300)*F(".4")-F(".015")-y/12-F(".47")*POST == 0
    small = envelope(4600, 0, free_trial=True)
    assert small < 1-ALPHA
    blocks, upper = exclude(4601, CAP-1)
    print("Small-n upper, remaining rectangles, maximum upper",
          float(small), blocks, float(upper))
    assert max(small, upper) < 1-ALPHA
    assert small < F(".892") and blocks == 56 and upper < F(".94999944")


if __name__ == "__main__":
    feasible()
    necessary()
