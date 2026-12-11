# SPDX-License-Identifier: Apache-2.0
"""Transfer check: tape designs played in the real timing game with retries.

Real game (windows.md 'scarce checks with strategic failures' + the comment's
caller): windows [t, t+g], t = 1..T; one gate attempt per slot; perfect ordinary
service; up to F failures chosen adaptively after seeing each attempt (also
before issuance); the caller sees all earlier attempts and failures and may issue
at the start of slot s (window [s, s+g]) before slot s's attempt, or abstain.
Success = a successful read in [s, s+g] after issuance. Caller and obstruction
act as one team (worst case). The gate draws a tape over the greedy points and
applies the retry rule of #75 (check groups queued, retry until success).

For each instance we compute EXACTLY the lower boundary of achievable
(issuance prob., joint success prob.) by a hull DP over public histories, and
the conditional value at lambda, and compare with the same design's tape value.
Does NOT import routes.py.
"""
import sys
import time
from fractions import Fraction as Q
from functools import lru_cache
from itertools import product

from common import lower_hull, mink, union, min_ratio
from tape_check import chain_for_design, D_rec, D_lp, tapes  # own code



def greedy(windows, F):
    short = sorted((t, d - F) for t, d in windows)
    assert all(t <= e for t, e in short)
    pts = []
    rest = short
    while rest:
        p = min(e for _, e in rest)
        pts.append(p)
        rest = [(t, e) for t, e in rest if not (t <= p <= e)]
    return pts


def design_rec(n, b, u):
    """Minimizing tape law suggested by the recurrence (first-bit prob q)."""
    if b == 0:
        return {(0,) * n: Q(1)}
    if b >= n:
        return {(1,) * n: Q(1)}
    A, C = D_rec(n - 1, b, u), D_rec(n - 1, b - 1, u)
    q = (u - A) / (1 + C - A)
    out = {}
    for x, w in design_rec(n - 1, b, u).items():
        out[(0,) + x] = out.get((0,) + x, 0) + (1 - q) * w
    for x, w in design_rec(n - 1, b - 1, u).items():
        out[(1,) + x] = out.get((1,) + x, 0) + q * w
    return {x: w for x, w in out.items() if w}


def real_chain(T, g, F, pts, P, pre_fail=True):
    H = T + g
    groups = {x: [p for p, bit in zip(pts, x) if bit] for x in P}

    def att(x, k, tau):
        gs = groups[x]
        return k < len(gs) and gs[k] <= tau

    @lru_cache(maxsize=None)
    def post(tau, s, fl, items):
        if tau > s + g or not items:
            return Q(0)
        yes = tuple(i for i in items if att(*i, tau))
        no = tuple(i for i in items if not att(*i, tau))
        val = post(tau + 1, s, fl, no)
        if yes:
            opts = [sum(P[x] for x, _ in yes)]               # read succeeds in time
            if fl:
                opts.append(post(tau + 1, s, fl - 1, yes))   # fail it
            val += min(opts)
        return val

    @lru_cache(maxsize=None)
    def pre(tau, fl, items):
        zero = [(Q(0), Q(0))]
        if tau > T or not items:
            return tuple(zero)
        W = sum(P[x] for x, _ in items)
        issue = [(W, post(tau, tau, fl, items))]
        yes = tuple(i for i in items if att(*i, tau))
        no = tuple(i for i in items if not att(*i, tau))
        parts = []
        if no:
            parts.append(pre(tau + 1, fl, no))
        if yes:
            ok = tuple((x, k + 1) for x, k in yes)
            br = [pre(tau + 1, fl, ok)]
            if fl and pre_fail:
                br.append(pre(tau + 1, fl - 1, yes))
            parts.append(tuple(union(*br)))
        cont = parts[0] if len(parts) == 1 else mink(parts[0], parts[1])
        return tuple(union(zero, issue, cont))

    items = tuple(sorted((x, 0) for x in P))
    return pre(1, F, items)


def price_u(n, b, lam, grid=2000):
    return max((Q(k, grid) - D_rec(n, b, Q(k, grid)) / lam, Q(k, grid))
               for k in range(grid + 1))


def main():
    t0 = time.time()
    print("python", sys.version.split()[0])
    cases = [(6, 2, 1, B) for B in (2, 3, 4)] + [(4, 1, 1, B) for B in (2, 3, 4)] \
        + [(5, 2, 2, B) for B in (3, 4)] + [(12, 2, 1, 4)]
    lams = (Q(1), Q(3, 4), Q(7, 16), Q(1, 4))
    worse = better = 0
    for T, g, F, B in cases:
        windows = [(t, t + g) for t in range(1, T + 1)]
        pts = greedy(windows, F)
        n, b = len(pts), min(len(pts), max(0, B - F))
        print(f"\nT={T} g={g} F={F} B={B}: greedy points {pts}, n=K_F={n}, b={b}")
        for lam in lams:
            V, u = price_u(n, b, lam)
            srcs = [("recurrence design", design_rec(n, b, u))]
            if n <= 4:
                srcs.append(("own-LP design", D_lp(n, b, u)[1]))
            for name, P in srcs:
                assert sum(P.values()) == 1 and all(sum(x) <= b for x in P)
                tape_v = min_ratio(chain_for_design(n, P), lam)
                real_v = min_ratio(real_chain(T, g, F, pts, P), lam)
                real_nf = min_ratio(real_chain(T, g, F, pts, P, pre_fail=False), lam)
                flag = "" if real_v == tape_v else ("  REAL>TAPE" if real_v > tape_v else "  REAL<TAPE")
                worse += real_v < tape_v
                better += real_v > tape_v
                print(f"  lam={lam}: price value {float(V):.9f} | {name}: tape {float(tape_v):.9f}, "
                      f"real {float(real_v):.9f} (no pre-issuance failures: {float(real_nf):.9f}){flag}")
    print(f"\nreal<tape cases: {worse}; real>tape cases: {better}")
    print(f"wall {time.time() - t0:.1f} s")


if __name__ == "__main__":
    main()
