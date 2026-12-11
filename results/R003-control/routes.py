# SPDX-License-Identifier: Apache-2.0
"""Exact routing distributions and matching outage certificates. Standard library."""
from fractions import Fraction as Q
from itertools import combinations, product


def subsets(items):
    items = list(items)
    for k in range(len(items) + 1):
        for row in combinations(items, k):
            yield frozenset(row)


def packing(matrix):
    """Max sum(x) with matrix*x <= 1, x >= 0. Return x and covering dual.

    Adapted from the Bland tableau in R014-advice/robust.py (same project).
    """
    m, n = len(matrix), len(matrix[0])
    rows = [[*map(Q, row), *(Q(i == j) for j in range(m)), Q(1)]
            for i, row in enumerate(matrix)]
    z = [Q(-1)] * n + [Q(0)] * (m + 1)
    basis = list(range(n, n + m))
    while True:
        j = next((j for j, v in enumerate(z[:-1]) if v < 0), None)
        if j is None:
            break
        _, _, i = min((r[-1] / r[j], basis[i], i)
                      for i, r in enumerate(rows) if r[j] > 0)
        basis[i] = j
        rows[i] = [v / rows[i][j] for v in rows[i]]
        for k, r in enumerate(rows + [z]):
            if k != i and r[j]:
                scale = r[j]
                for h, v in enumerate(rows[i]):
                    if v:
                        r[h] -= scale * v
    x = [Q(0)] * (m + n)
    for i, row in zip(basis, rows):
        x[i] = row[-1]
    x, y = x[:n], z[n:-1]
    assert min(x + y) >= 0 and sum(x) == sum(y) == z[-1]
    assert all(sum(a*b for a, b in zip(row, x, strict=True)) <= 1 for row in matrix)
    assert all(sum(a*b for a, b in zip(col, y, strict=True)) >= 1 for col in zip(*matrix))
    return z[-1], x, y


def feasible(edges, U, budget, pulse):
    internal = [e for e in edges if U.issuperset(e)]
    if not pulse:
        return len(internal) <= budget
    return all(sum(W.issuperset(e) for e in internal) <= budget * len(W)
               for W in subsets(U))


def realize(edges, U, budget, pulse):
    """Orient protected internal edges by augmenting paths into relay slots."""
    owner = {}
    primary = [None] * len(edges)
    backup = set()

    def place(i, seen):
        for v in edges[i]:
            for j in range(budget):
                slot = v, j
                if slot in seen:
                    continue
                seen.add(slot)
                if slot not in owner or place(owner[slot], seen):
                    owner[slot] = i
                    primary[i] = v
                    return True
        return False

    for i, (a, b) in enumerate(edges):
        if a in U and b in U:
            backup.add(i)
            if pulse:
                if not place(i, set()):
                    raise ValueError("insufficient primary capacity for requested protection")
            else:
                primary[i] = a
        else:
            primary[i] = b if a in U else a
    return tuple(primary), frozenset(backup)


def check_plan(n, edges, plan, budget, pulse):
    primary, backup = plan
    assert len(primary) == len(edges) and backup <= set(range(len(edges)))
    assert all(v in e for v, e in zip(primary, edges))
    if not pulse:
        assert len(backup) <= budget
    safe = set()
    for f in range(n):
        waiting = {i for i, v in enumerate(primary) if v == f}
        assert len(waiting & backup) <= budget
        if waiting <= backup:
            safe.add(f)
    return frozenset(safe)


def solve(n, edges, budget, pulse):
    """One unavailable relay, no side signal. Small graphs only."""
    validate(n, edges, budget)
    family = [U for U in subsets(range(n)) if feasible(edges, U, budget, pulse)]
    maximal = [U for U in family if not any(U < V for V in family)]
    value, y, x = packing([[int(v in U) for v in range(n)] for U in maximal])
    distribution = [(w / value, realize(edges, U, budget, pulse))
                    for U, w in zip(maximal, x) if w]
    adversary = tuple(w / value for w in y)
    v = 1 - 1 / value
    checks = [(w, check_plan(n, edges, plan, budget, pulse))
              for w, plan in distribution]
    assert sum(w for w, _ in checks) == sum(adversary) == 1
    assert max(sum(w for w, U in checks if f not in U) for f in range(n)) == v
    assert min(sum(adversary[f] for f in range(n) if f not in U) for U in family) == v
    return v, distribution, adversary


def validate(n, edges, budget):
    if not (n > 0 and budget >= 0 and all(0 <= a < b < n for a, b in edges)
            and len(edges) == len(set(edges))):
        raise ValueError("use a nonempty vertex set and distinct increasing endpoint pairs")


def plans(n, edges, budget, pulse):
    """Separate brute force oracle. No orientation criterion or LP here."""
    for primary in product(*edges):
        for backup in subsets(range(len(edges))):
            if pulse:
                if any(sum(primary[i] == f for i in backup) > budget for f in range(n)):
                    continue
            elif len(backup) > budget:
                continue
            yield primary, backup


def leakage(n, edges, budget, pulse, q):
    """Binary signal about first worker. Matrix columns are undominated plans."""
    validate(n, edges, budget)
    assert edges and Q(1, 2) <= q <= 1
    arms = {}
    for plan in plans(n, edges, budget, pulse):
        U = check_plan(n, edges, plan, budget, pulse)
        arms[(plan[0][0], U)] = plan
    keep = [(a, U) for a, U in arms if not any(a == b and U < V for b, V in arms)]
    replies = list(product(range(n), repeat=2))
    def cost(pair, arm):
        a, U = arm
        return sum((q if a == z else 1 - q) * (f not in U)
                   for z, f in zip(edges[0], pair))
    matrix = [[1 + cost(pair, arm) for arm in keep] for pair in replies]
    value, x, y = packing(matrix)
    risk = 1 / value - 1
    policy = [(p/value, arms[key]) for p, key in zip(x, keep) if p]
    response = [(p/value, pair) for p, pair in zip(y, replies) if p]
    assert sum(p for p, _ in policy) == sum(p for p, _ in response) == 1
    assert min(sum(p * cost(pair, arm) for p, pair in response) for arm in arms) == risk
    assert max(sum(p * cost(pair, key) for p, key in zip(x, keep))
               for pair in replies) == risk * value
    return risk, policy, response


def clique(n):
    return list(combinations(range(n), 2))


def bipartite(m):
    return list(product(range(m), range(m, 2*m)))


def main():
    for n, edges, name in [(6, clique(6), "K6"), (8, bipartite(4), "K4,4"),
                           (6, [(0,1),(0,2),(1,2),(2,3),(3,4),(3,5),(4,5)], "bridge")]:
        for pulse in (False, True):
            curve = [solve(n, edges, b, pulse)[0] for b in range(len(edges) + 1)]
            print(name, "pulse" if pulse else "silent", *curve)
    q = Q(3, 4)
    for pulse in (False, True):
        for b in range(3):
            v, policy, response = leakage(4, clique(4), b, pulse, q)
            print("K4 noisy", "pulse" if pulse else "silent", b, v)
    v, policy, response = leakage(4, clique(4), 1, True, q)
    print("K4 pulse b=1", v, "edges", clique(4))
    for p, (primary, backup) in policy:
        print("route", p, primary, sorted(backup))
    for p, pair in response:
        print("outages", p, pair)


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O.")
    main()
