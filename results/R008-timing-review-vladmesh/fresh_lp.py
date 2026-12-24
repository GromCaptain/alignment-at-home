"""Fresh attempt at R008-timing question 2: exact LP over symmetric stopping rules.

State (r, f): r distinct reads, f errors found.  x[r,f] is the average stop
weight over outcome strings in the state, c[r,f] the average weight that
continues.  On a table with e errors the chance to stop in (r, f) is
x[r,f] * hypergeometric(e; r, f).
"""
import sys
import time
from math import comb

import numpy as np
from scipy.optimize import linprog
from scipy.sparse import coo_matrix


def solve(N=384, budget=280, bad=4, level=1 / 20, extra=1 / 10, tol=1e-13,
          only_clean=False, verbose=True):
    idx = {}
    for r in range(N + 1):
        for f in range(r + 1):
            idx[r, f] = len(idx)
    S = len(idx)
    nx = S  # x variables 0..S-1, c variables S..2S-1
    # flow: x + c - inflow = [r == 0]
    rows, cols, vals, beq = [], [], [], np.zeros(S)
    for (r, f), i in idx.items():
        rows += [i, i]
        cols += [i, nx + i]
        vals += [1.0, 1.0]
        if r == 0:
            beq[i] = 1.0
        else:
            if f <= r - 1:
                rows.append(i); cols.append(nx + idx[r - 1, f]); vals.append(-(r - f) / r)
            if f >= 1:
                rows.append(i); cols.append(nx + idx[r - 1, f - 1]); vals.append(-f / r)
    Aeq = coo_matrix((vals, (rows, cols)), shape=(S, 2 * S)).tocsr()
    ub = np.full(2 * S, np.inf)
    for f in range(N + 1):
        ub[nx + idx[N, f]] = 0.0  # must stop when everything is read
    if only_clean:
        for (r, f), i in idx.items():
            if f > 0 and r < N:
                ub[i] = 0.0
    rows, cols, vals, bub = [], [], [], []
    k = 0
    for e in range(bad, N + 1):
        ce = comb(N, e)
        on_r, on_c, on_v, off_r, off_c, off_v = [], [], [], [], [], []
        for f in range(0, e + 1):
            for r in range(f, N - e + f + 1):
                h = comb(r, f) * comb(N - r, e - f) / ce
                if h < tol:
                    continue
                short = r <= budget
                fail = e - f >= bad
                w = 1.0 if short else extra
                coef = w * ((1.0 if fail else 0.0) - level)
                on_c.append(idx[r, f]); on_v.append(coef * h)
                if not short:
                    off_c.append(idx[r, f]); off_v.append(((1.0 if fail else 0.0) - level) * h)
        rows += [k] * len(on_c); cols += on_c; vals += on_v; bub.append(0.0); k += 1
        rows += [k] * len(off_c); cols += off_c; vals += off_v; bub.append(0.0); k += 1
    Aub = coo_matrix((vals, (rows, cols)), shape=(k, 2 * S)).tocsr()
    cost = np.zeros(2 * S)
    for r in range(N + 1):
        cost[idx[r, 0]] = r
    t = time.time()
    res = linprog(cost, A_ub=Aub, b_ub=np.array(bub), A_eq=Aeq, b_eq=beq,
                  bounds=list(zip(np.zeros(2 * S), ub)), method="highs-ipm" if N > 120 else "highs")
    if verbose:
        print(f"N={N} budget={budget} only_clean={only_clean} status={res.status} "
              f"value={res.fun:.6f} nnz={Aub.nnz} time={time.time() - t:.1f}s")
        x = res.x[:S]
        stops = [(r, f, x[i]) for (r, f), i in idx.items() if x[i] > 1e-7 and r < N]
        stops.sort(key=lambda s: -s[2])
        print("  stops before the end (r, f, weight), largest first:", [(r, f, round(v, 5)) for r, f, v in stops[:14]], len(stops))
    res.Aub, res.Aeq, res.beq, res.ubnd = Aub, Aeq, beq, ub
    return res


if __name__ == "__main__":
    N = int(sys.argv[1]); budget = int(sys.argv[2])
    solve(N, budget, only_clean=True)
    solve(N, budget)
