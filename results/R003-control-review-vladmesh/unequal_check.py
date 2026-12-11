# SPDX-License-Identifier: Apache-2.0
"""Unequal windows: [1,2], [2,3], [3,5] with F = 1 failure and B = 3 attempts.

The nonzero unequal-window test suggested in the maintainer review of #79. The
shortened windows are [1,1], [2,2], [3,4], so the greedy points are 1, 2, 4 and
the tape has n = 3 positions with b = B - F = 2 checks. A failure at slot 1 can
leave its retry pending when the second selected group is due.

Part 1 plays each tape design in the real timing game (same model as
timing_check.py, but with a deadline per issuance slot) and compares the exact
conditional value with the tape value at four issuance floors. Part 2 solves the
real game over ALL pure gate and adversary strategies (as in
bruteforce_transfer.py) at the 15 tested prices and compares with D(3, 2, u).
Part 2 is an exact comparison at those prices only, not a proof of equality of
conditional values (see the docstring of bruteforce_transfer.py).

Also records that the zero control [1,2], [2,4], [3,3] with F = 1 has an empty
third shortened window [3,2], so greedy() rejects it (no value is computed for it).

Part 2 removes adversary columns that are weakly dominated for every price in
[0, 1] before solving; on smaller instances this gives the same value as the
unpruned solve.
Does NOT import routes.py.
"""
import sys
import time
from fractions import Fraction as Q
from functools import lru_cache

from common import mink, union, min_ratio, simplex_max_sum
from tape_check import chain_for_design, D_rec, D_lp
from timing_check import greedy, design_rec, price_u

WINDOWS = [(1, 2), (2, 3), (3, 5)]
F, B = 1, 3
LAMS = (Q(1), Q(3, 4), Q(7, 16), Q(1, 4))
PRICES = sorted({Q(k, 12) for k in range(13)} | {Q(1, 7), Q(5, 13)})


def real_chain_w(windows, F, pts, P, pre_fail=True):
    """timing_check.real_chain with deadline dl[s] for issuance at slot s."""
    dl = dict(windows)
    T = max(dl)
    groups = {x: [p for p, bit in zip(pts, x) if bit] for x in P}

    def att(x, k, tau):
        gs = groups[x]
        return k < len(gs) and gs[k] <= tau

    @lru_cache(maxsize=None)
    def post(tau, s, fl, items):
        if tau > dl[s] or not items:
            return Q(0)
        yes = tuple(i for i in items if att(*i, tau))
        no = tuple(i for i in items if not att(*i, tau))
        val = post(tau + 1, s, fl, no)
        if yes:
            opts = [sum(P[x] for x, _ in yes)]
            if fl:
                opts.append(post(tau + 1, s, fl - 1, yes))
            val += min(opts)
        return val

    @lru_cache(maxsize=None)
    def pre(tau, fl, items):
        zero = [(Q(0), Q(0))]
        if tau > T or not items:
            return tuple(zero)
        W = sum(P[x] for x, _ in items)
        issue = [(W, post(tau, tau, fl, items))] if tau in dl else []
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


def gate_strats(H, B, F):
    def rec(tau, hist, used, fails):
        if tau > H:
            return [{}]
        out = [{hist: False, **d} for d in rec(tau + 1, hist + ('-',), used, fails)]
        if used < B:
            ok = rec(tau + 1, hist + ('o',), used + 1, fails)
            bad = rec(tau + 1, hist + ('x',), used + 1, fails + 1) if fails < F else [{}]
            out += [{hist: True, **d1, **d2} for d1 in ok for d2 in bad]
        return out
    return rec(1, (), 0, 0)


def adv_strats(dl, H, F):
    T = max(dl)

    def rec(tau, hist, s, fl):
        if tau > H or (s is None and tau > T) or (s is not None and tau > dl[s]):
            return [{}]
        out = []
        for issue in ((False, True) if s is None else (False,)):
            s2 = tau if issue else s
            no = rec(tau + 1, hist + ('-',), s2, fl)
            ok = [{}] if s2 is not None else rec(tau + 1, hist + ('o',), s2, fl)
            opts = [(False, ok)]
            if fl:
                opts.append((True, rec(tau + 1, hist + ('x',), s2, fl - 1)))
            for fail, sub in opts:
                for d1 in no:
                    for d2 in sub:
                        d = {('i', hist): issue, ('f', hist, s2): fail}
                        d.update(d1)
                        d.update(d2)
                        out.append(d)
        return out
    return rec(1, (), None, F)


def play(gate, adv, dl, H):
    T = max(dl)
    hist, s = (), None
    for tau in range(1, H + 1):
        if s is None and tau <= T and adv.get(('i', hist), False):
            s = tau
        if s is not None and tau > dl[s]:
            return 1, 0
        if s is None and tau > T:
            return 0, 0
        if gate.get(hist, False):
            if adv.get(('f', hist, s), False):
                hist += ('x',)
            elif s is not None:
                return 1, 1
            else:
                hist += ('o',)
        else:
            hist += ('-',)
    return (0, 0) if s is None else (1, 0)


RANK = {(1, 1): 0, (0, 0): 1, (1, 0): 2}


def undominated(cols):
    """Drop adversary columns that are weakly dominated for EVERY price u in [0, 1].

    The adversary maximizes u*issue - success. For 0 <= u <= 1 the outcomes are
    totally ordered: (1,0) gives u >= (0,0) gives 0 >= (1,1) gives u - 1. A
    column whose ranks are <= another column's ranks in every gate row can be
    removed without changing the game value at any tested price (identical
    columns were already merged).
    """
    masks = []
    for c in cols:
        m1 = m2 = 0
        for i, o in enumerate(c):
            r = RANK[o]
            if r >= 1:
                m1 |= 1 << i
            if r >= 2:
                m2 |= 1 << i
        masks.append((m1, m2))
    weight = [bin(m1).count("1") + bin(m2).count("1") for m1, m2 in masks]
    front = []
    for j in sorted(range(len(cols)), key=lambda j: -weight[j]):
        a1, a2 = masks[j]
        if not any((a1 & ~f1) == 0 and (a2 & ~f2) == 0 for f1, f2, _ in front):
            front.append((a1, a2, j))
    return [cols[j] for _, _, j in sorted(front, key=lambda t: t[2])]


def main():
    t0 = time.time()
    print("python", sys.version.split()[0])
    pts = greedy(WINDOWS, F)
    n, b = len(pts), min(len(pts), max(0, B - F))
    print(f"windows {WINDOWS}, F={F}, B={B}: greedy points {pts}, n=K_F={n}, b={b}")
    try:
        greedy([(1, 2), (2, 4), (3, 3)], 1)
        print("zero control [1,2],[2,4],[3,3]: greedy accepted (unexpected)")
    except AssertionError:
        print("zero control [1,2],[2,4],[3,3] F=1: greedy rejects it (empty shortened window [3,2])")

    print("\n== Part 1: tape designs in the real game ==")
    worse = better = 0
    for lam in LAMS:
        V, u = price_u(n, b, lam)
        for name, P in [("recurrence design", design_rec(n, b, u)), ("own-LP design", D_lp(n, b, u)[1])]:
            tape_v = min_ratio(chain_for_design(n, P), lam)
            real_v = min_ratio(real_chain_w(WINDOWS, F, pts, P), lam)
            real_nf = min_ratio(real_chain_w(WINDOWS, F, pts, P, pre_fail=False), lam)
            worse += real_v < tape_v
            better += real_v > tape_v
            flag = "" if real_v == tape_v else ("  REAL>TAPE" if real_v > tape_v else "  REAL<TAPE")
            print(f"  lam={lam}: price value {float(V):.9f} | {name}: tape {float(tape_v):.9f}, "
                  f"real {float(real_v):.9f} (no pre-issuance failures: {float(real_nf):.9f}){flag}")
    print(f"real<tape cases: {worse}; real>tape cases: {better}")

    print("\n== Part 2: all pure strategies at the tested prices ==")
    dl = dict(WINDOWS)
    H = max(dl.values())
    G = gate_strats(H, B, F)
    A = adv_strats(dl, H, F)
    outcome = [[play(gs, ad, dl, H) for ad in A] for gs in G]
    pairs = sorted({tuple(row) for row in outcome})
    cols = sorted(set(zip(*pairs)))
    kept = undominated(cols)
    pairs = [list(r) for r in zip(*kept)]
    print(f"gate pure strategies {len(G)} ({len(pairs)} distinct), adversary pure strategies {len(A)} "
          f"({len(cols)} distinct, {len(kept)} undominated)")
    bad = 0
    for u in PRICES:
        rows = sorted({tuple(u * i - s for i, s in r) for r in pairs})
        cols = sorted(set(zip(*rows)))
        rows = [list(c) for c in zip(*cols)]
        M = [[2 - v for v in r] for r in rows]
        opt, z, w = simplex_max_sum(M)
        vM = 1 / opt
        P = [x * vM for x in w]
        Qa = [x * vM for x in z]
        assert min(sum(p * M[i][j] for i, p in enumerate(P)) for j in range(len(cols))) == vM
        assert max(sum(q * M[i][j] for j, q in enumerate(Qa)) for i in range(len(rows))) == vM
        Dreal = 2 - vM
        ok = Dreal == D_rec(n, b, u)
        bad += not ok
        print(f"   u={u}: real {Dreal}, tape {D_rec(n, b, u)}{'' if ok else '  MISMATCH'}")
    print(f"D_real(u) == D({n},{b},u) at {len(PRICES)} distinct prices: {'yes' if not bad else 'NO'}")
    print(f"wall {time.time() - t0:.1f} s")


if __name__ == "__main__":
    main()
