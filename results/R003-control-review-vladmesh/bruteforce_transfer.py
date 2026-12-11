# SPDX-License-Identifier: Apache-2.0
"""Both directions of the timing transfer on tiny instances, by brute force.

Enumerate ALL pure adaptive gate strategies (attempt or not in each slot as a
function of the gate's own read outcomes, budget B on every admissible path) and
ALL pure adversary strategies (caller issue time + obstruction failures, as
functions of the public history of attempts and failures). For prices u solve
min over gate mixtures of max over adversary of E[u*issue - success] exactly and
compare with the tape recurrence D(K_F, b, u). Equality at a price grid plus LP
duality (value = max_u [u - D(u)/lambda]) gives equality of the conditional
values, so this tests the upper bound (no real design beats the tape) and the
construction together. Does NOT import routes.py.
"""
import sys
import time
from fractions import Fraction as Q
from itertools import product

from common import simplex_max_sum
from tape_check import D_rec
from timing_check import greedy

t0 = time.time()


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


def adv_strats(T, g, H, F):
    def rec(tau, hist, s, fl):
        if tau > H or (s is None and tau > T) or (s is not None and tau > s + g):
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


def play(gate, adv, T, g, H):
    """Return (issued, success) for a deterministic pair."""
    hist, s = (), None
    for tau in range(1, H + 1):
        if s is None and tau <= T and adv.get(('i', hist), False):
            s = tau
        if s is not None and tau > s + g:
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


print("python", sys.version.split()[0])
total_bad = 0
for T, g, F, B in [(2, 1, 1, 2), (2, 1, 1, 3), (3, 1, 1, 2), (2, 2, 1, 2), (3, 2, 1, 2)]:
    H = T + g
    pts = greedy([(t, t + g) for t in range(1, T + 1)], F)
    n, b = len(pts), min(len(pts), max(0, B - F))
    G = gate_strats(H, B, F)
    A = adv_strats(T, g, H, F)
    outcome = [[play(gs, ad, T, g, H) for ad in A] for gs in G]
    pairs = sorted({tuple(row) for row in outcome})          # distinct gate rows
    print(f"T={T} g={g} F={F} B={B}: K_F={n}, b={b}; gate pure strategies {len(G)} "
          f"({len(pairs)} distinct), adversary pure strategies {len(A)}")
    bad = 0
    for u in [Q(k, 12) for k in range(13)] + [Q(1, 3), Q(1, 7), Q(5, 13)]:
        rows = sorted({tuple(u * i - s for i, s in r) for r in pairs})
        cols = sorted(set(zip(*rows)))
        rows = [list(c) for c in zip(*cols)]
        # gate rows maximize M = 2 - gain; adversary columns minimize M
        M = [[2 - v for v in r] for r in rows]
        opt, z, w = simplex_max_sum(M)
        vM = 1 / opt
        P = [x * vM for x in w]
        Qa = [x * vM for x in z]
        # exact saddle-point certificate
        assert max(sum(p * M[i][j] for i, p in enumerate(P)) for j in range(len(cols))) >= vM
        assert min(sum(p * M[i][j] for i, p in enumerate(P)) for j in range(len(cols))) == vM
        assert max(sum(q * M[i][j] for j, q in enumerate(Qa)) for i in range(len(rows))) == vM
        Dreal = 2 - vM
        if Dreal != D_rec(n, b, u):
            bad += 1
            print("   MISMATCH u =", u, "real", Dreal, "tape", D_rec(n, b, u))
    print(f"   D_real(u) == D(K_F,b,u) at 16 prices: {'yes' if not bad else 'NO'}")
    total_bad += bad
print("total mismatches:", total_bad)
print(f"wall {time.time() - t0:.1f} s")
