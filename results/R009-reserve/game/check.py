# SPDX-License-Identifier: Apache-2.0
"""Exact author checks for R009 C. Run with python -I and assertions enabled."""

from fractions import Fraction as Q
from itertools import combinations, product
from math import comb


def dot(a, b):
    return sum(x * y for x, y in zip(a, b, strict=True))


def solve(rows):
    """Solve a square full-rank system of tight inequalities, skipping singular ones."""
    m = [list(map(Q, (*a, b))) for a, b in rows]
    for i in range(len(m)):
        pivot = next((j for j in range(i, len(m)) if m[j][i]), None)
        if pivot is None:
            return None
        m[i], m[pivot] = m[pivot], m[i]
        m[i] = [v / m[i][i] for v in m[i]]
        for j in range(len(m)):
            if j != i and m[j][i]:
                m[j] = [v - m[j][i] * w for v, w in zip(m[j], m[i])]
    return tuple(row[-1] for row in m)


def minimum(rows):
    # All polytopes below are bounded. A nonempty one attains a minimum
    # of its last coordinate at a vertex with dim independent tight rows.
    vertices = (solve(s) for s in combinations(rows, len(rows[0][0])))
    feasible = (v for v in vertices if v and all(dot(a, v) <= b for a, b in rows))
    return min(feasible, key=lambda v: v[-1], default=None)


D, A, B = [tuple(Q(n, 10) for n in row)
           for row in ((7, 1, 1, 1), (1, 5, 4, 0), (1, 5, 0, 4))]


def box():
    # Coordinates are four signal weights followed by the objective.
    for i in range(5):
        unit = tuple(int(j == i) for j in range(5))
        yield tuple(-v for v in unit), 0
        yield unit, 1


def audit(modes, share=15, margin=1, cap=100):
    # Drop redundant upper bounds on weights. Optimize expected fine
    # directly from incentive constraints, without using the dual formula.
    rows = list(box())[::2] + [((0, 0, 0, 0, 1), 1)]
    for i in range(4):
        rows.append((tuple(int(j == i) for j in range(4)) + (-1,), 0))
    rows.append((tuple(cap * p for p in D) + (0,), 16 - margin))
    for mode in modes:
        rows.append((tuple(-cap * p for p in mode) + (0,), share - 64 - margin))
    solution = minimum(rows)
    return solution[-1] if solution else None


def risk(service):
    # Admission probability by signal. Minimize worst live acceptance.
    rows = list(box()) + [(tuple(-p for p in D) + (0,), -service)]
    rows += [(mode + (-1,), 0) for mode in (A, B)]
    return minimum(rows)[-1]


def hard(k):
    return 1 - 2 * Q(9, 10)**k + Q(4, 5)**k


def histories(k):
    # Group words by whether A, B can still explain them. Allow a switch
    # on every reading as a separate adversarial model.
    states = {(True, True, True): Q(1)}
    for _ in range(k):
        new = {}
        for (a, b, switch), mass in states.items():
            for d, x, y in zip(D, A, B):
                key = (a and x > 0, b and y > 0, switch and max(x, y) > 0)
                new[key] = new.get(key, 0) + d * mass
        states = new
    assert sum(states.values()) == 1
    assert all(s for _, _, s in states)
    return sum(m for (a, b, _), m in states.items() if not (a or b))


def service(k, switches):
    # Condition on m diagnostic readings. For m > 0 exactly two words
    # of x/y have each specified pattern of alternations.
    numerator = sum(
        comb(k, m) * 8**(k-m) * 2
        * (2**(m-1) - sum(comb(m-1, j) for j in range(switches+1)))
        for m in range(1, k+1)
    )
    return Q(numerator, 10**k)


def check_switches():
    # Enumerate feasible live mode paths on short words, without counting
    # observed alternations, and compare their union with the formula.
    for k in range(1, 7):
        support = {}
        for path in product((A, B), repeat=k):
            cost = sum(a != b for a, b in zip(path, path[1:]))
            choices = [[j for j, p in enumerate(row) if p] for row in path]
            for word in product(*choices):
                support[word] = min(cost, support.get(word, k))
        assert len(support) == 4**k
        for budget in range(k):
            safe = sum(7**word.count(0) for word, c in support.items() if c > budget)
            assert Q(safe, 10**k) == service(k, budget)
    # A longer budget permits ignoring later readings, so service is monotone.
    for budget in (0, 1, 2, 5):
        first = next(k for k in range(1, 301) if service(k, budget) >= Q(9, 10))
        print(f"Live switches <= {budget}: first k for 90% service = {first}")


def equilibria(loss):
    # 1 = claim. Both claimants pay the expected penalty of 3 in a collision.
    def utility(i, own, other):
        return own * (4 - other * (loss[i] + 3))

    return {s for s in product((0, 1), repeat=2)
            if all(utility(i, s[i], s[1-i]) >= utility(i, 1-s[i], s[1-i])
                   for i in range(2))}


def main():
    if not __debug__:
        raise RuntimeError("Enable assertions")
    assert equilibria((0, 0)) == {(1, 1)}
    assert equilibria((1, 1)) == {(1, 0), (0, 1), (1, 1)}
    assert equilibria((5, 5)) == {(1, 0), (0, 1)}
    assert equilibria((10, 0)) == {(0, 1)}
    assert [v - Q(1, 2) * 8 for v in (3, 4, 5)] == [-1, 0, 1]
    print("Claim checks passed")
    assert audit((A,)) == audit((B,)) == Q(67, 122)
    assert audit((A, B)) == Q(2, 3)
    z = (0, Q(2, 3), Q(5, 12), Q(5, 12))
    assert min(z) == 0 and max(z) == Q(2, 3)
    assert [100 * dot(p, z) for p in (D, A, B)] == [15, 50, 50]
    assert audit((A, B), 0) is None
    assert audit((A, B), 0, 0) is None
    assert audit((A, B), 0, cap=Q(350, 3)) == 1
    print("Audit minima 67/122 separately, 2/3 jointly. Externalized loss fails at cap 100")
    for i in range(11):
        s = Q(i, 10)
        predicted = max(s / 7, 2*s - Q(13, 10), 5*s - 4)
        assert risk(s) == predicted
    for k in range(61):
        assert histories(k) == hard(k)
    first = next(k for k in range(61) if hard(k) >= Q(9, 10))
    assert first == 29 and hard(2) == Q(1, 50)
    print("One-reading frontier passed at tenths. Hard service reaches 90% at k=29")
    check_switches()


if __name__ == "__main__":
    main()
