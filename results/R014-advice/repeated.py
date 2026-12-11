"""Exact self-check for repeated.md. Python 3.10+, standard library only."""

from fractions import Fraction as F
from itertools import combinations, product
from math import prod


if not __debug__:
    raise SystemExit("Run without -O so the checks execute.")

D = F(3, 10)
BITS = (0, 1)


def cells(n):
    return list(product(BITS, product(BITS, repeat=n)))


def iid(n):
    return {(y, z): F(1, 2) * prod(F(4 if b == y else 1, 5) for b in z)
            for y, z in cells(n)}


def marginal(law, key):
    result = {}
    for cell, mass in law.items():
        k = key(*cell)
        result[k] = result.get(k, 0) + mass
    return result


def validate(law):
    assert min(law.values()) >= 0
    assert marginal(law, lambda y, z: y) == {0: F(1, 2), 1: F(1, 2)}


def stop(m0, m1):
    return min(m0, m1, D * (m0 + m1))


def bayes(law, cost):
    """Unnormalized dynamic program. Query costs accrue only on reached paths."""
    def visit(prefix):
        if (0, prefix) in law:
            a, b = law[0, prefix], law[1, prefix]
            return a, b, stop(a, b)
        l0, l1, left = visit(prefix + (0,))
        r0, r1, right = visit(prefix + (1,))
        a, b = l0 + r0, l1 + r1
        return a, b, min(stop(a, b), cost * (a + b) + left + right)

    return visit(())[2]


def panel(v):
    """Same observable triples and labeled pairs, varying labeled triples."""
    u = (1 - 4 * v) / 13
    law = {}
    for y, z in cells(3):
        unanimous = len(set(z)) == 1
        mass, error = (F(13, 50), u) if unanimous else (F(2, 25), v)
        law[y, z] = mass * (error if (sum(z) >= 2) != y else 1 - error)
    return law


def check_pairs():
    cost = F(3, 50)
    common = iid(3)
    assert panel(F(1, 5)) == common
    for i in range(26):
        v = F(i, 100)
        law = panel(v)
        validate(law)
        t = (v - F(1, 5)) * F(2, 25)
        assert all(m == common[y, z] + t * (-1) ** (y + sum(z))
                   for (y, z), m in law.items())
        keys = [lambda y, z: z]
        for j, k in combinations(range(3), 2):
            keys.append(lambda y, z, j=j, k=k: (y, z[j], z[k]))
        for key in keys:
            assert marginal(law, key) == marginal(common, key)
        split = {(y, z): m for (y, z), m in law.items() if z[0] != z[1]}
        assert sum(split.values()) == F(8, 25)
        assert sum(m for (y, z), m in split.items() if z[2] != y) == F(8, 25) * v
        assert bayes(law, cost) == 2 * cost + F(1, 25) + F(8, 25) * min(D, cost + v)
    silence = bayes(common, cost) + F(1, 100)
    assert bayes(common, cost) < silence == bayes(panel(F(37, 160)), cost)
    assert silence < bayes(panel(F(1, 4)), cost)
    print("Matched panels, optimal risks:", bayes(common, cost), bayes(panel(F(1, 4)), cost))


def terminal(law):
    return sum(stop(law[0, z], law[1, z]) for y, z in law if y == 0)


def check_fixed():
    # Add adverse mass until each formerly decisive posterior allows deferral.
    for n in range(9):
        law = iid(n)
        risk = terminal(law)
        extra = {}
        for y, z in law:
            a, b = law[y, z], law[1 - y, z]
            extra[y, z] = max(0, (D * (a + b) - a) / (1 - D))
        total = sum(extra.values(), F(0))
        assert total == (D - risk) / (1 - D)
        for scale in (0, F(1, 2), 1):
            h = scale * total / (1 + scale * total)
            witness = {k: (1 - h) * (law[k] + scale * extra[k]) for k in law}
            validate(witness)
            assert terminal(witness) == min(D, h + (1 - h) * risk)
    print("Fixed-panel lower witnesses checked for n = 0,...,8")


C = F(1, 25)
BASE = iid(3)
Q = F(35, 37)


def policy(q):
    """Take two. On a split, take the third with probability q, else defer."""
    return {(y, z): 2 * C + ((z[0] != y) if z[0] == z[1]
                              else q * (C + (z[2] != y)) + (1 - q) * D)
            for y, z in BASE}


def mean(loss):
    return sum(BASE[k] * loss[k] for k in BASE)


def worst(loss):
    # Nature chooses a transcript conditional on each label.
    return sum(max(loss[y, z] for yy, z in BASE if yy == y) for y in BITS) / F(2)


def line(loss, h):
    return (1 - h) * mean(loss) + h * worst(loss)


K = F(8, 25) * (D - C - F(1, 5)) / (1 + C - D)
H1 = K / (1 + K)
H2 = (D - mean(policy(Q))) / (worst(policy(Q)) - mean(policy(Q)))


def witness(h):
    split = min(h, K * (1 - h))
    law = {k: (1 - h) * p for k, p in BASE.items()}
    for y in BITS:
        b = 1 - y
        law[y, (0, 1, b)] += split / 4
        law[y, (1, 0, b)] += split / 4
        law[y, (b, b, b)] += (h - split) / 2
    validate(law)
    return law


def pure(n):
    """All deterministic trees as vectors of integer losses in hundredths.

    Vector order is lexicographic on (label, transcript). Stopping prunes
    unreachable descendants. A request combines arbitrary left/right trees.
    """
    size = 2 ** n
    yield (0,) * size + (100,) * size
    yield (100,) * size + (0,) * size
    yield (30,) * (2 * size)
    if n:
        half = size // 2
        for left, right in product(pure(n - 1), repeat=2):
            joined = left[:half] + right[:half] + left[half:] + right[half:]
            yield tuple(x + 4 for x in joined)


def check_adaptive():
    assert 0 < H1 < H2 < 1
    for h, options in [(F(0), [1]), (H1, [1, Q]), (H2, [Q])]:
        lower = bayes(witness(h), C)
        for q in options:
            assert line(policy(q), h) == lower
        print("h =", h, "saddle value =", lower)
    assert line(policy(Q), H2) == D
    h = (H1 + H2) / 2
    mixed = line(policy(Q), h)
    assert mixed == bayes(witness(h), C)
    # BASE probabilities are integer multiples of 1/250.
    weights = [int(250 * BASE[k]) for k in cells(3)]
    assert sum(weights) == 250
    values = []
    for loss in pure(3):
        clean = F(sum(a * b for a, b in zip(weights, loss)), 25000)
        bad = F(max(loss[:8]) + max(loss[8:]), 200)
        values.append((1 - h) * clean + h * bad)
    assert len(values) == 21612 and min(values) > mixed
    print("Interior h =", h, "mixed =", mixed, "best deterministic =", min(values))


if __name__ == "__main__":
    check_pairs()
    check_fixed()
    check_adaptive()
