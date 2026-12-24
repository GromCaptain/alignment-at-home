# SPDX-License-Identifier: Apache-2.0
"""Separate check of the R008 timing, answer and joint prices.

Part 1 (floating point, needs numpy and scipy): a linear program over
stopping rules on a uniform random order.  A state is (reads, hits).
x[r, f] is the average stop weight over the hit strings in that state,
c[r, f] the average weight that continues.  On a table with m errors the
chance to stop in (r, f) is x[r, f] times the hypergeometric mass.  The
program does not use the authors' variables, supports or certificates.

Part 2 (exact integers, standard library): conditional failure of given
rules for every total, every light state and every pattern of visible
answers.  It evaluates two hand rules from joint.md and, with `--witness`,
the authors' own stop counts imported from ../R008-timing/answers.py.

Usage:
    python -I check.py small      # N = 48 and 96, all patterns as constraints
    python -I check.py full       # N = 384 prices
    python -I check.py witness    # authors' answer rules inside the same program
    python -I check.py exact      # part 2, hand rules and authors' witnesses
"""
import sys
import time
from fractions import Fraction
from math import comb

LEVEL = Fraction(1, 20)
TIME_LIMIT = 900.0  # seconds per solver attempt
BAD = 4


# ---------------------------------------------------------------- part 1

def lp(N, k=0, budget=None, rho=None, all_patterns=False, truncate=True, given=None):
    """Minimum expected reads on the all-correct table.

    k        number of visible final answers (0 to 3)
    budget   deadline B of the light, None for no light
    rho      chance that the light comes on for a late run
    all_patterns   constrain every mix of a surviving and b repaired
                   named errors, a + b <= k; otherwise only a = k, b = 0
    truncate force a stop once three items are unread
    Returns value, worst violation of any pattern relative to the largest
    term of its row, and the clean stop law.
    """
    import numpy as np
    from scipy.optimize import linprog
    from scipy.sparse import coo_matrix
    from scipy.special import gammaln

    def lg(a, b):
        return gammaln(a + 1) - gammaln(b + 1) - gammaln(a - b + 1)

    top = N - 3 if truncate else N
    R, F = [], []
    for r in range(top + 1):
        for f in range(r + 1):
            R.append(r)
            F.append(f)
    R, F = np.array(R), np.array(F)
    S = len(R)
    index = {(int(r), int(f)): i for i, (r, f) in enumerate(zip(R, F))}

    rows, cols, vals = [], [], []
    beq = np.zeros(S)
    beq[0] = 1.0
    for i in range(S):
        r, f = int(R[i]), int(F[i])
        rows += [i, i]
        cols += [i, S + i]
        vals += [1.0, 1.0]
        if r:
            if f <= r - 1:
                rows.append(i); cols.append(S + index[r - 1, f]); vals.append(-(r - f) / r)
            if f >= 1:
                rows.append(i); cols.append(S + index[r - 1, f - 1]); vals.append(-f / r)
    aeq = coo_matrix((vals, (rows, cols)), shape=(S, 2 * S)).tocsr()
    upper = np.full(2 * S, np.inf)
    upper[S:][R == top] = 0.0

    if budget is None:
        lights = {"none": np.ones(S)}
    else:
        quick = (R <= budget).astype(float)
        lights = {"on": quick + rho * (1 - quick), "off": 1 - quick}
        if rho == 1:
            lights = {"none": np.ones(S)}
    patterns = [(a, b) for a in range(k + 1) for b in range(k + 1 - a)]

    def row(m, weight, a, b):
        """Coefficients of 20 Pr(F, E) - Pr(E) over the stop states, in probability units."""
        s = m - F
        ok = (s >= a) & (s <= N - R) & (F >= b) & (weight > 0)
        st = np.where(ok)[0]
        ss, ff, rr = s[st], F[st], R[st]
        logp = lg(rr, ff) + lg(N - rr, ss) - lg(N, m)
        # chance that a named errors survive and b named errors were found
        logp += lg(m - a - b, ss - a) - lg(m, ss)
        p = np.exp(logp) * weight[st]
        coef = p * (np.where(ss >= BAD, 1.0, 0.0) - float(LEVEL))
        return st, coef

    def matrix(wanted):
        rows, cols, vals = [], [], []
        n = 0
        for m in range(BAD, N + 1):
            for weight in lights.values():
                for a, b in wanted:
                    if a + b > m:
                        continue
                    st, coef = row(m, weight, a, b)
                    scale = np.abs(coef).max() if len(coef) else 0.0
                    if scale == 0.0:
                        continue
                    coef = coef / scale          # each row in units of its largest term
                    keep = np.abs(coef) > 1e-13
                    rows.append(np.full(keep.sum(), n)); cols.append(st[keep]); vals.append(coef[keep])
                    n += 1
        return coo_matrix((np.concatenate(vals), (np.concatenate(rows), np.concatenate(cols))),
                          shape=(n, 2 * S)).tocsr()

    aub = matrix(patterns if all_patterns else [(k, 0)])
    cost = np.zeros(2 * S)
    cost[:S][F == 0] = R[F == 0]
    if given is not None:
        # Evaluate a supplied rule (average stop weight per state) in this program.
        v = np.zeros(2 * S)
        alive = {(0, 0): 1.0}
        for r in range(top + 1):
            for f in range(r + 1):
                a = alive.get((r, f), 0.0)
                x = min(given.get((r, f), 0.0), a) if r < top else a
                v[index[r, f]] = x
                v[S + index[r, f]] = a - x
                if r < top:
                    alive[r + 1, f] = alive.get((r + 1, f), 0.0) + (a - x) * (r + 1 - f) / (r + 1)
                    alive[r + 1, f + 1] = alive.get((r + 1, f + 1), 0.0) + (a - x) * (f + 1) / (r + 1)
        return float(cost @ v), float((matrix(patterns) @ v).max()), float(np.abs(aeq @ v - beq).max())
    for method in ("highs-ipm", "highs-ds"):  # the second only if the first fails
        res = linprog(cost, A_ub=aub, b_ub=np.zeros(aub.shape[0]), A_eq=aeq, b_eq=beq,
                      bounds=np.column_stack([np.zeros(2 * S), upper]), method=method,
                      options={"time_limit": TIME_LIMIT})
        if res.status == 0:
            break
        print(f"  note: {method} stopped with status {res.status} '{res.message.strip()}', trying the next method")
    else:
        raise ArithmeticError(res.message)
    worst = float((matrix(patterns) @ res.x).max())
    clean = sorted(((float(res.x[i]), int(R[i])) for i in np.where(F == 0)[0] if res.x[i] > 5e-4), reverse=True)
    return res.fun, worst, [(r, round(w, 4)) for w, r in clean]


def show(label, expected, **kw):
    t = time.time()
    value, worst, clean = lp(**kw)
    note = "" if expected is None else f" authors {expected}"
    print(f"{label}: {value:.5f}{note}; worst slack over all patterns {worst:.1e}; "
          f"clean stops {clean}; {time.time() - t:.0f}s", flush=True)
    return value


def small():
    print("Small sizes: is the all-survive family enough?")
    for N, B in ((48, 40), (96, 84)):
        for k in (1, 2, 3):
            for budget in (None, B):
                kw = dict(N=N, k=k, budget=budget, rho=0.1)
                one, slack, _ = lp(**kw)
                try:
                    every, _, _ = lp(all_patterns=True, **kw)
                except ArithmeticError:
                    print(f"N={N} k={k} light={budget}: all-survive only {one:.6f}, every pattern: solver failed, "
                          f"slack of the first on every pattern {slack:.1e}", flush=True)
                    assert slack < 1e-6
                    continue
                line = f"N={N} k={k} light={budget}: all-survive only {one:.6f}, every pattern {every:.6f}"
                if N == 48:  # reading past three unread items, small size only
                    loose, _, _ = lp(all_patterns=True, truncate=False, **kw)
                    line += f", every pattern without truncation {loose:.6f}"
                    assert abs(one - loose) < 2e-5
                print(line + f", slack of the first on every pattern {slack:.1e}", flush=True)
                assert abs(one - every) < 2e-5 and slack < 1e-6
    print("Small sizes: exact bit")
    for N, B in ((24, 12), (48, 30), (48, 44)):
        value, _, _ = lp(N=N, budget=B, rho=0.0)
        free, _, _ = lp(N=N)
        print(f"N={N} B={B}: exact bit {value:.6f}, no light {free:.6f}")
        assert abs(value - max(B + 1, free)) < 1e-5


FULL = [
    ("no light", "201.62618", dict()),
    ("light at 202, rho 1/10", "201.62617 to 203", dict(budget=202, rho=0.1)),
    ("light at 280, rho 1/10", "263.22820 to 263.22821", dict(budget=280, rho=0.1)),
    ("light at 360, rho 1/10", "201.62618", dict(budget=360, rho=0.1)),
    ("light at 380, rho 1/10", "201.62618", dict(budget=380, rho=0.1)),
    ("light at 280, exact", "281", dict(budget=280, rho=0.0)),
    ("light at 380, exact", "381", dict(budget=380, rho=0.0)),
    ("two lights at 280 (rho 1/100)", "279.18278 to 279.18280", dict(budget=280, rho=0.01)),
    ("three lights at 280 (rho 1/1000)", "280.81784 to 280.81786", dict(budget=280, rho=0.001)),
    ("light at 309, rho 99/100", "above 201.62618", dict(budget=309, rho=0.99)),
    ("light at 310, rho 99/100", "201.62618", dict(budget=310, rho=0.99)),
    ("1 answer + light at 280", "280.37509", dict(k=1, budget=280, rho=0.1)),
    ("2 answers + exact bit at 332", "333", dict(k=2, budget=332, rho=0.0)),
    ("3 answers", "372.97676", dict(k=3)),
    ("3 answers + light at 280", "372.97676", dict(k=3, budget=280, rho=0.1)),
]


def one(job):
    label, expected, kw = job
    t = time.time()
    try:
        value, worst, clean = lp(N=384, **kw)
    except ArithmeticError as error:
        return f"{label}: no solution within the limit ({error}); authors {expected}; {time.time() - t:.0f}s"
    return (f"{label}: {value:.5f}; authors {expected}; worst slack over all patterns {worst:.1e}; "
            f"clean stops {clean}; {time.time() - t:.0f}s")


def full(workers):
    from multiprocessing import Pool
    print("N = 384, floating point, all-survive family as constraints, every pattern checked afterwards")
    print("Lines appear as jobs finish.")
    with Pool(workers) as pool:
        for line in pool.imap_unordered(one, FULL):
            print(line, flush=True)


def witness():
    """The authors' answer rules, evaluated in the program above."""
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "R008-timing"))
    import answers
    print("Authors' stop counts as average stop weights in this program: clean reads, "
          "worst row value over all patterns, flow residual")
    for k in (1, 2, 3):
        den, stops, *_ = answers.propose(k)
        given = {(384 - u, i): x / den / comb(384 - u, i) for (i, u), x in stops.items()}
        for label, kw in (("answers alone", {}), ("light at 280", dict(budget=280, rho=0.1)),
                          ("light at 332", dict(budget=332, rho=0.1))):
            reads, worst, flow = lp(N=384, k=k, given=given, **kw)
            print(f"  k={k} {label}: {reads:.5f}, {worst:.1e}, {flow:.1e}", flush=True)


# ---------------------------------------------------------------- part 2

N = 384


def risks(stops, k, budget=None, rho=None):
    """Worst conditional failure of a rule given as prefix counts.

    stops maps (hits, unread) to a nonnegative integer count of stopped
    prefixes on a common scale.  Returns, for each light state, the largest
    Pr(F | E) over totals and patterns with a + b = 0..k, with its total,
    pattern and Pr(E).
    """
    scale = sum(x for (i, u), x in stops.items() if i == 0)
    if budget is None:
        lights = {"none": lambda u: 1}
    else:
        lights = {"on": lambda u: 1 if N - u <= budget else rho,
                  "off": lambda u: 0 if N - u <= budget else 1 - rho}
    best = {name: (Fraction(-1), None) for name in lights}
    for m in range(N + 1):
        total = 0
        cells = {}
        for (i, u), x in stops.items():
            s = m - i
            if x and 0 <= s <= u:
                w = x * comb(u, s)
                total += w
                key = (s, u)
                cells[key] = cells.get(key, 0) + w
        assert total == scale * comb(N, m), m
        for name, light in lights.items():
            for a in range(k + 1):
                for b in range(k + 1 - a):
                    if a + b > m:
                        continue
                    good = bad = Fraction(0)
                    for (s, u), w in cells.items():
                        v = w * light(u) * comb(s, a) * comb(m - s, b)
                        if s >= BAD:
                            bad += v
                        else:
                            good += v
                    if bad + good:
                        risk = bad / (bad + good)
                        if risk > best[name][0]:
                            named = comb(m, a) * comb(m - a, b)
                            mass = (bad + good) / (scale * comb(N, m) * named)
                            best[name] = (risk, (m, a, b, mass))
    return best


def text(best):
    out = []
    for name, (risk, where) in best.items():
        m, a, b, mass = where
        shown = f"{risk} = " if risk.denominator < 10**15 else ""
        out.append(f"light {name}: {shown}{float(risk):.6f} at total {m}, {a} surviving and {b} repaired, "
                   f"Pr(E) {float(mass):.3e}")
    return "; ".join(out)


def markov(stop):
    """Prefix counts of a rule that stops in state (reads, hits) with chance stop(r, f)."""
    alive = {0: Fraction(1)}
    stops = {}
    for r in range(N + 1):
        nxt = {}
        for f, w in alive.items():
            p = Fraction(1) if r == N else Fraction(stop(r, f))
            if p:
                stops[f, N - r] = w * p
            rest = w * (1 - p)
            if rest:
                nxt[f] = nxt.get(f, 0) + rest
                nxt[f + 1] = nxt.get(f + 1, 0) + rest
        alive = nxt
    den = 1
    for x in stops.values():
        den = den * x.denominator // __import__("math").gcd(den, x.denominator)
    return {key: int(x * den) for key, x in stops.items()}


def exact(witness):
    print("Hand rule A (joint.md): uniform sample, 280 reads with chance p = 3/(19 C(104,2) + 3), otherwise 381")
    p = Fraction(3, 19 * comb(104, 2) + 3)
    rule = markov(lambda r, f: p if r == 280 else (1 if r == 381 else 0))
    print("  light alone:", text(risks(rule, 0, 280, Fraction(1, 10))))
    print("  two answers alone:", text(risks(rule, 2)))
    print("  both:", text(risks(rule, 2, 280, Fraction(1, 10))))

    print("Hand rule B (joint.md): one hit at 280 stops with 1/10000, no hit at 281 with 1/40000, "
          "then 381 with at least three hits, else 384")

    def b(r, f):
        if (r, f) == (280, 1):
            return Fraction(1, 10000)
        if (r, f) == (281, 0):
            return Fraction(1, 40000)
        return 1 if r == 381 and f >= 3 else 0
    rule = markov(b)
    print("  light alone:", text(risks(rule, 0, 280, Fraction(1, 10))))
    print("  two answers alone:", text(risks(rule, 2)))
    print("  both:", text(risks(rule, 2, 280, Fraction(1, 10))))

    if not witness:
        return
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "R008-timing"))
    import answers
    print("Authors' answer rules (stop counts from answers.propose), evaluated here")
    for k in (1, 2, 3):
        den, stops, *_ = answers.propose(k)
        print(f"  k={k} answers alone:", text(risks(stops, k)))
        print(f"  k={k} one more answer:", text(risks(stops, k + 1)))
        for budget in {1: (280,), 2: (280, 331, 332, 340, 346, 347), 3: (280,)}[k]:
            print(f"  k={k} with light at {budget}:", text(risks(stops, k, budget, Fraction(1, 10))))
            print(f"  k={k} light at {budget} alone:", text(risks(stops, 0, budget, Fraction(1, 10))))


if __name__ == "__main__":
    mode = sys.argv[1]
    if mode == "small":
        small()
    elif mode == "full":
        full(int(sys.argv[2]) if len(sys.argv) > 2 else 4)
    elif mode == "witness":
        witness()
    elif mode == "exact":
        exact("--no-witness" not in sys.argv)
