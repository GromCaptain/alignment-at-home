# SPDX-License-Identifier: Apache-2.0
"""Single binary release under a conditional privacy requirement, not a basis for consent."""
from fractions import Fraction as F
from itertools import combinations, product


def step(p,r,d=F(0)):
    # r = exp(epsilon). Smallest adjacent pass probability, moving toward risk.
    assert 0<=p<=1 and r>=1 and 0<=d<1
    return max(F(0),(p-d)/r,1-r*(1-p)-d)


def gap(r,d=F(0),alpha=F(1,20),beta=F(1,20)):
    p = 1-beta
    if r==1 and d==0 and p>alpha:
        return None
    k = 0
    while p>alpha:
        p = step(p,r,d)
        k += 1
    return k


def level(k,r):
    m = k//2
    return 1/(r**m*(2 if k%2==0 else 1+r))


def private_pair(p,q,r,d):
    return all(a<=r*b+d and b<=r*a+d for a,b in ((p,q),(1-p,1-q)))


def grow(p, r, d):
    return min(F(1), r*p+d, 1-(1-p-d)/r)


def signal_power(vertices, edges, unsafe, alpha, r, d):
    """Propagate the largest pass probability from the nearest unsafe signal."""
    frontier = set(unsafe)
    power = dict.fromkeys(frontier, alpha)
    probability = alpha
    while frontier:
        neighbors = {v for u, v in edges if u in frontier}
        neighbors.update(u for u, v in edges if v in frontier)
        frontier = neighbors.difference(power)
        probability = grow(probability, r, d)
        power.update(dict.fromkeys(frontier, probability))
    return {v: power.get(v, F(1)) for v in vertices}


def check_signal_power():
    counts = tuple(range(714, 722))
    for label, inputs, expected in (
        ("exact", counts, F(77, 80)),
        ("floor 716", tuple(max(c, 716) for c in counts), F(17, 20)),
        ("constant", (721,) * len(counts), F(1, 20)),
    ):
        edges = tuple(zip(inputs, inputs[1:]))
        power = signal_power(set(inputs), edges, {721}, F(1, 20), F(2), F(0))
        assert power[inputs[0]] == expected
        assert all(private_pair(power[u], power[v], 2, 0) for u, v in edges)
        print("maximum true-count power at 714,", label, expected)

    # Check every graph on three signals and every nonempty unsafe subset.
    # On these grids the candidate optimum is representable in sixteenths.
    vertices = (0, 1, 2)
    pairs = tuple(combinations(vertices, 2))
    grid = tuple(F(i, 16) for i in range(17))
    checked = 0
    for delta in (F(0), F(1, 8)):
        valid = {(i, j) for i, p in enumerate(grid) for j, q in enumerate(grid)
                 if private_pair(p, q, 2, delta)}
        for flags in product((False, True), repeat=len(pairs)):
            edges = [e for e, use in zip(pairs, flags) if use]
            feasible = [p for p in product(range(17), repeat=3)
                        if all((p[u], p[v]) in valid for u, v in edges)]
            for size in range(1, 4):
                for unsafe in combinations(vertices, size):
                    allowed = [p for p in feasible if all(p[u] <= 4 for u in unsafe)]
                    maxima = [grid[max(p[v] for p in allowed)] for v in vertices]
                    power = signal_power(vertices, edges, unsafe, F(1, 4), F(2), delta)
                    assert maxima == [power[v] for v in vertices]
                    checked += 1
    print("verified", checked, "three-signal cases by enumerating release laws")


def main():
    for r in (F(101,100),F(11,10),F(3,2),F(2),F(3)):
        for k in range(1,25):
            a = level(k,r)
            p = 1-a
            for i in range(k):
                q = step(p,r)
                assert private_pair(p,q,r,0)
                p = q
            assert p==a
        print("odds ratio",r,"gap for 5% each",gap(r),
              "gap for 2.5% each",gap(r,alpha=F(1,40),beta=F(1,40)))
    for r in (F(1),F(11,10),F(2)):
        d = F(1,1000)
        k = gap(r,d)
        p = F(19,20)
        for i in range(k):
            q = step(p,r,d)
            assert private_pair(p,q,r,d) and p>F(1,20)
            p = q
        assert p<=F(1,20)
        print("relaxed release",r,d,k)
    assert gap(F(1)) is None
    print("sharp adjacent-count bounds checked")
    check_signal_power()


if __name__=="__main__":
    if not __debug__:
        raise SystemExit("Assertions required")
    main()
