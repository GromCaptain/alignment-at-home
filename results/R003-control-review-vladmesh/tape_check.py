# SPDX-License-Identifier: Apache-2.0
"""Independent check of the two-slot hand calculation and the tape recurrence.

Does NOT import routes.py. Exact rational arithmetic throughout except where a
float grid is explicitly reported as a bracket.
"""
import random
import sys
import time
from fractions import Fraction as Q
from functools import lru_cache
from itertools import product

from common import simplex_max_sum, lower_hull, mink, union, min_ratio


# ---------------------------------------------------------------- tape game
# A design is a law on tapes x in {0,1}^n with sum(x) <= b. The caller sees bits
# 1..i-1, may stop at position i (before bit i) or continue; may abstain.
# Issuance = stopping; success = stopping on a one.


def tapes(n, b):
    return [x for x in product((0, 1), repeat=n) if sum(x) <= b]


def chain_for_design(n, P):
    """Lower chain of (P[issue], P[issue and hit]) over all caller rules."""
    @lru_cache(maxsize=None)
    def node(prefix):
        i = len(prefix)
        cons = [(x, w) for x, w in P.items() if x[:i] == prefix and w]
        W = sum((w for _, w in cons), Q(0))
        if i == n or W == 0:
            return ((Q(0), Q(0)),)
        W1 = sum((w for x, w in cons if x[i] == 1), Q(0))
        stop = [(W, W1)]
        cont = mink(node(prefix + (0,)), node(prefix + (1,)))
        return tuple(union(stop, cont, [(Q(0), Q(0))]))
    return node(())


def cond_value(n, P, lam):
    return min_ratio(chain_for_design(n, P), lam)


def rule_columns(n):
    """Payoff building blocks of every pure caller rule: tuple stop[x] in 0..n
    (n = never) for each full tape x (all 2^n tapes)."""
    allx = list(product((0, 1), repeat=n))

    def gen(prefix):
        i = len(prefix)
        if i == n:
            yield {}
            return
        # stop at position i for all tapes extending prefix
        yield {x: i for x in allx if x[:i] == prefix}
        for r0 in gen(prefix + (0,)):
            for r1 in gen(prefix + (1,)):
                d = {x: n for x in allx if x[:i] == prefix}
                d.update(r0)
                d.update(r1)
                yield d
    out = []
    for d in gen(()):
        out.append(tuple(d.get(x, n) for x in allx))
    return allx, out


RULES = {n: rule_columns(n) for n in range(1, 5)}


def gain(x, stop, u):
    return Q(0) if stop == len(x) else u - x[stop]


def D_lp(n, b, u):
    """min over designs of max over pure caller rules of E[u*issue - hit]."""
    allx, rules = RULES[n]
    X = tapes(n, b)
    idx = [allx.index(x) for x in X]
    cols = {tuple(gain(X[k], r[idx[k]], u) for k in range(len(X))) for r in rules}
    cols = sorted(cols)
    # packing orientation: rows = tapes, columns = caller rules, entries 2 - gain > 0
    M = [[2 - c[k] for c in cols] for k in range(len(X))]
    opt, z, w = simplex_max_sum(M)
    vM = 1 / opt                      # value of the M game (tapes maximize M)
    Qm = [zk * vM for zk in z]        # caller mixture over distinct columns
    P = {x: wk * vM for x, wk in zip(X, w)}
    v = 2 - vM                        # value for the gain u*issue - hit
    # exact certificate, independent of the solver's internals
    assert sum(P.values()) == 1 and min(P.values()) >= 0
    assert sum(Qm) == 1 and min(Qm) >= 0
    best_resp = max(sum(P[X[k]] * c[k] for k in range(len(X))) for c in cols)
    worst_tape = min(sum(q * c[k] for q, c in zip(Qm, cols)) for k in range(len(X)))
    assert best_resp == worst_tape == v, (best_resp, worst_tape, v)
    return v, P


@lru_cache(maxsize=None)
def D_rec(n, b, u):  # the recurrence as stated in the comment
    if b == 0:
        return u
    if b >= n:
        return Q(0)
    A, C = D_rec(n - 1, b, u), D_rec(n - 1, b - 1, u)
    q = (u - A) / (1 + C - A)
    return u - q


def main():
    t0 = time.time()
    print("python", sys.version.split()[0])
    # ------------------------------------------------- part 1: two slots by hand
    print("\n== Part 1: two singleton slots, one reliable read ==")


    def formula(lam, a):
        if a == 1:
            return Q(0)
        return max(lam - a, 0) * min(a, 1 - a) / (lam * (1 - a))


    def design2(a, a0=Q(0)):
        # tape (1,0): read spent in slot 1; (0,1): read in slot 2; (0,0): unused read
        return {(1, 0): a, (0, 1): 1 - a - a0, (0, 0): a0}


    # the five pure-rule points, from the chain construction
    for a in (Q(1, 4), Q(1, 2), Q(2, 3)):
        P = design2(a)
        pts = set()
        for stop1 in (True, False):
            if stop1:
                pts.add((Q(1), a))
                continue
            for f in product((0, 1), repeat=2):  # issue at slot 2 if f[bit1]
                R = sum(P[x] for x in P if f[x[0]])
                S = sum(P[x] for x in P if f[x[0]] and x[1] == 1)
                pts.add((R, S))
        exp = {(Q(1), a), (Q(0), Q(0)), (a, Q(0)), (1 - a, 1 - a), (Q(1), 1 - a)}
        assert pts == exp, (a, pts)
    print("pure-rule points (1,a),(0,0),(a,0),(1-a,1-a),(1,1-a): confirmed for a=1/4,1/2,2/3")

    N = 96
    lams = [Q(1), Q(7, 16), Q(1, 2), Q(3, 4), Q(1, 4), Q(1, 10)]
    mism = 0
    for lam in lams:
        for i in range(N + 1):
            a = Q(i, N)
            if cond_value(2, design2(a), lam) != formula(lam, a):
                mism += 1
    print(f"closed form vs exact chain on a=i/{N}, {len(lams)} lambdas: mismatches={mism}")

    from math import sqrt
    for lam in lams:
        a_star = min(0.5, 1 - sqrt(1 - float(lam)))
        best = max((cond_value(2, design2(Q(i, N), Q(j, N)), lam), i, j)
                   for i in range(N + 1) for j in range(N + 1 - i))
        print(f"lam={lam}: a*={a_star:.6f}, value(a*)~{float(formula(lam, Q(a_star).limit_denominator(10**9))):.6f}; "
              f"best over 2-D grid (a, unused-read mass) step 1/{N}: {best[0]} = {float(best[0]):.6f} at a={Q(best[1], N)}, unused={Q(best[2], N)}")

    print("claim (i)  lam=1, a=1/2:", cond_value(2, design2(Q(1, 2)), Q(1)))
    print("claim (ii) lam=7/16, a=1/2:", cond_value(2, design2(Q(1, 2)), Q(7, 16)),
          "| zero for every lam<=1/2:",
          all(cond_value(2, design2(Q(1, 2)), Q(k, 64)) == 0 for k in range(1, 33)))
    print("claim (iii) lam=7/16, a=1/4:", cond_value(2, design2(Q(1, 4)), Q(7, 16)))
    # price route for n=2,b=1: D = u^2/(1+u); u*=1/3
    print("D_rec(2,1,1/3) =", D_rec(2, 1, Q(1, 3)), "; u - D/lam at u=1/3:",
          Q(1, 3) - D_rec(2, 1, Q(1, 3)) / Q(7, 16))

    # Order of moves: if the caller had to fix its rule before the gate's a were
    # known, the minimax swap would matter. Report the caller-first value for lam=7/16
    # over the same grid: min over caller mixtures (rate>=lam for EVERY a? not
    # well-defined) -- skipped; see findings.

    # ---------------------------------------------------- part 2: the recurrence
    print("\n== Part 2: tape recurrence D(n,b,u) vs own exact LP (with certificates) ==")
    us = sorted({Q(k, 24) for k in range(25)} | {Q(1, 3), Q(2, 3), Q(1, 7), Q(5, 13)})
    cnt = bad = 0
    designs = {}
    for n in range(1, 5):
        for b in range(n + 1):
            for u in us:
                v, P = D_lp(n, b, u)
                designs[(n, b, u)] = P
                cnt += 1
                if v != D_rec(n, b, u):
                    bad += 1
                    print("MISMATCH", n, b, u, v, D_rec(n, b, u))
    print(f"compared {cnt} (n<=4, all b, {len(us)} prices): mismatches={bad}")
    print("pure caller rules per n:", {n: len(RULES[n][1]) for n in RULES})

    print("\n== Part 2b: conditional value directly (no price) vs max_u[u - D/lam] ==")


    def price_value(n, b, lam, grid=2000):
        best = max((Q(k, grid) - D_rec(n, b, Q(k, grid)) / lam, k) for k in range(grid + 1))
        # D is 1-Lipschitz in u, so the true max is within (1+1/lam)/(2*grid)
        return best[0], Q(best[1], grid), (1 + 1 / lam) / (2 * grid)


    rng = random.Random(20261211)
    worst_gap = 0
    for n, b in [(2, 1), (3, 1), (3, 2), (4, 1), (4, 2), (4, 3)]:
        for lam in (Q(1), Q(3, 4), Q(7, 16), Q(1, 4)):
            V, ustar, err = price_value(n, b, lam)
            _, Pstar = D_lp(n, b, ustar)
            direct = cond_value(n, Pstar, lam)
            # random designs must not beat V (+ grid error)
            X = tapes(n, b)
            maxrand = Q(0)
            for _ in range(150):
                w = [Q(rng.randint(0, 20)) for _ in X]
                s = sum(w)
                if not s:
                    continue
                P = {x: wi / s for x, wi in zip(X, w)}
                maxrand = max(maxrand, cond_value(n, P, lam))
            for (nn, bb, uu), P in designs.items():
                if (nn, bb) == (n, b):
                    maxrand = max(maxrand, cond_value(n, P, lam))
            ok_lower = direct >= V - 1e-12 or abs(float(direct - V)) < 1e-12
            print(f"n={n} b={b} lam={lam}: price value {float(V):.9f} (u*={ustar}, grid err<={float(err):.1e}); "
                  f"direct cond. value of LP design at u*: {float(direct):.9f}; best of other designs: {float(maxrand):.9f}"
                  f"{'' if maxrand <= V + err else '  <-- EXCEEDS'}")
            worst_gap = max(worst_gap, float(V - direct))
    print("max (price value - direct value of reconstructed design):", worst_gap)

    print(f"\nwall {time.time() - t0:.1f} s")


if __name__ == "__main__":
    main()
