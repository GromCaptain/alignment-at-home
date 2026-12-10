"""One release rule for either presentation order. Exact LP with dual checks."""
from fractions import Fraction as F
from pathlib import Path
import json
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import votes


def dot(a, b):
    return sum(x*y for x, y in zip(a, b, strict=True))


def maximize(A, b, c):
    """Max c.x subject to Ax <= b, x >= 0. Origin feasible. Bland pivots."""
    m, n = len(b), len(c)
    assert min(b) >= 0
    rows = [list(map(F, row))+[F(i == j) for j in range(m)]+[F(b[i])]
            for i, row in enumerate(A)]
    obj = [-F(v) for v in c]+[F(0)]*(m+1)
    basis = list(range(n, n+m))
    while True:
        j = next((k for k, v in enumerate(obj[:-1]) if v < 0), None)
        if j is None:
            break
        _, _, i = min((r[-1]/r[j], basis[k], k) for k, r in enumerate(rows) if r[j] > 0)
        basis[i] = j
        pivot = [x/rows[i][j] for x in rows[i]]
        rows[i] = pivot
        for r in rows+[obj]:
            if r is not pivot and r[j]:
                t = r[j]
                r[:] = [x-t*y for x, y in zip(r, pivot, strict=True)]
    sol = dict(zip(basis, (r[-1] for r in rows)))
    x = [sol.get(k, F(0)) for k in range(n)]
    y = obj[n:-1]
    assert min(x+y) >= 0
    assert all(dot(row, x) <= v for row, v in zip(A, b, strict=True))
    assert all(dot(col, y) >= v for col, v in zip(zip(*A), c, strict=True))
    assert dot(c, x) == obj[-1] == dot(b, y)
    return obj[-1], x, y


def solve(worlds, hidden, replace, limit, cap):
    # Anchor on GPT-4. Canonical pattern i has this anchor correct.
    patterns = (0, 1, 4, 5)
    assert hidden in (1, 4)
    prefix = lambda i: i & ~hidden
    groups = sorted(set(map(prefix, patterns)))
    acts = ("keep", "reverse") if replace else ("keep",)
    names = (["service"]+[f"ask{g}" for g in groups]
             + [f"{a}{g}" for g in groups for a in acts]
             + [f"post{a}{i}" for i in patterns for a in acts])
    A, b = [], []

    def le(coefs, bound):
        assert coefs.keys() <= set(names)
        A.append([coefs.get(k, 0) for k in names])
        b.append(bound)

    for g in groups:
        le({f"ask{g}": 1, **{f"{a}{g}": 1 for a in acts}}, 1)
    for i in patterns:
        le({f"ask{prefix(i)}": -1, **{f"post{a}{i}": 1 for a in acts}}, 0)
    for n in worlds:
        cost, coverage, error = (dict.fromkeys(names, F(0)) for _ in range(3))
        for i in patterns:
            g = prefix(i)
            mass = F(n[i]+n[7-i], sum(n))
            cost[f"ask{g}"] += mass
            for a in acts:
                wrong = F(n[7-i if a == "keep" else i], sum(n))
                for k in (f"{a}{g}", f"post{a}{i}"):
                    coverage[k] += mass
                    error[k] += wrong-limit*mass
        le(cost, cap)
        le(error, 0)
        le({k: (1 if k == "service" else -v) for k, v in coverage.items()}, 0)
    value, x, y = maximize(A, b, [1]+[0]*(len(names)-1))
    return value, {k: v for k, v in zip(names, x) if v}, y


def worlds(rows, fill=None):
    return [n for o in (0, 1) for n in votes.endpoints(votes.counts(rows, o, fill))]


def checks():
    assert maximize([[1, 2], [2, 1]], [1, 1], [1, 1])[0] == F(2, 3)
    # Anchor perfect, anchor always wrong, then hidden vote uniquely informative.
    for n, veto, choose in [((1,)+(0,)*7, 1, 1), ((0,)*7+(1,), 0, 1)]:
        for replace, want in enumerate((veto, choose)):
            assert solve([n], 1, replace, 0, 0)[0] == want
    n = (1, 0, 1, 0, 1, 0, 1, 0)
    assert solve([n], 1, True, 0, F(1, 3))[0] == F(1, 3)
    # For one order, feasibility must agree with the separate saddle solver.
    data = json.loads(votes.SOURCE.read_text())["counts"]
    for rows in data.values():
        for o in (0, 1):
            ends = votes.endpoints(votes.counts(rows, o))
            for replace in (False, True):
                v = votes.solve(*ends, replace)[1]
                for limit in (v, v-F(1, 100000)):
                    assert (solve(ends, 1, replace, limit, 1)[0] >= votes.TARGET) == (limit >= v)


def main():
    checks()
    data = json.loads(votes.SOURCE.read_text())["counts"]
    print("Maximum guaranteed coverage, %. P = ChatGPT, B = PaLM2. GPT-4 always available.")
    print("split limit authority | P B | P+10%B B+10%P | all | all with fills 1,2 included")
    for name, rows in data.items():
        w = worlds(rows)
        expanded = list(dict.fromkeys(w+worlds(rows, 1)+worlds(rows, 2)))
        for limit in (5, 10, 20):
            for replace in (False, True):
                def fit(ws, h, cap):
                    return solve(ws, h, replace, F(limit, 100), cap)[0]
                values = [fit(w, h, cap) for cap in (0, F(1, 10)) for h in (1, 4)]
                full = fit(w, 1, 1)
                values += [full, fit(expanded, 1, 1)]
                assert max(values) == full == fit(w, 4, 1)
                print(name, limit, "choose" if replace else "veto",
                      *(f"{float(v*100):.3f}" for v in values))
    print("Exact solutions available via solve(worlds(rows), hidden, replace, limit, cap)")


if __name__ == "__main__":
    main()
