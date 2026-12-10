# SPDX-License-Identifier: Apache-2.0
"""Reproduce the two-state frozen-policy backup audit; no training or network."""
from fractions import Fraction as F
from itertools import product
from math import comb


def mean(p, q):
    return sum(a*b for a, b in zip(p, q, strict=True))


def expected_batch(p, q, n, reweight):
    # Ordered samples, including duplicates. O(k**n), for tiny test cases only.
    mass = F(0)
    total = F(0)
    for batch in product([i for i in range(len(p)) if p[i]], repeat=n):
        prob = F(1)
        for i in batch:
            prob *= p[i]
        weights = [p[i] if reweight else F(1) for i in batch]
        target = sum(w*q[i] for i, w in zip(batch, weights))/sum(weights)
        mass += prob
        total += prob*target
    assert mass == 1
    return total


def limit(p, q):
    return mean([a*a for a in p], q)/sum(a*a for a in p)


def concentrated(n):
    # K is the number of copies of the unsplit base action.
    return sum(F(comb(n,k), 2**n)*F(2*k, n+k) for k in range(n+1))


def paired(n, weighted):
    """One independent batch per route. Return masses (open, tie, bypass)."""
    mass = [0, 0, 0]
    counts = [comb(n,k) for k in range(n+1)]
    share = [F(2*k,n+k) if weighted else F(k,n) for k in range(n+1)]
    for k, nk in enumerate(counts):      # concentrated low at open
        for j, nj in enumerate(counts):  # concentrated high at bypass
            gap = F(1,24) + (1-share[k]-share[j])/2
            mass[0 if gap > 0 else 2 if gap < 0 else 1] += nk*nj
    assert sum(mass) == 4**n
    return tuple(F(m,4**n) for m in mass)


def near_greedy(q):
    for u in (F(1,4), F(1,64), F(1,4096)):
        po = (1-2*u, u, u, F(0))
        pb = (1-u, F(0), F(0), u)
        cost = u**3*(1-u)/8
        assert mean(po, q) == mean(pb, q) == po[0]+po[2] == pb[0]+pb[2] == 1-u
        for n in (2, 3, 5):
            vo, vb = (expected_batch(p,q,n,True) for p in (po,pb))
            advantage = (vb-vo)/2-cost
            assert advantage >= cost > 0
            assert expected_batch(po,q,n,False) == expected_batch(pb,q,n,False) == 1-u
        print(f"near greedy u={u}: bypass advantage >= {cost} for n=2,3,5")


def split_extremes(q):
    for n in (2, 3):
        free, fixed = [], []
        for i,j in product(range(9), repeat=2):
            p = tuple(F(x,16) for x in (i,8-i,j,8-j))
            v = expected_batch(p,q,n,True)
            free.append(v)
            if p[0]+p[2] == F(3,4):
                fixed.append(v)
        hi = concentrated(n)
        assert (min(free),max(free)) == (min(fixed),max(fixed)) == (1-hi,hi)
        print(f"n={n}: range across {len(free)} splits and {len(fixed)} fixed-rate splits = [{1-hi}, {hi}]")


def main():
    if not __debug__:
        raise SystemExit("Run without -O to enable checks.")
    # (high accept, high reject, low accept, low reject).
    h = F(1,2)
    quarter = F(1,4)
    open_p = (quarter, quarter, h, F(0))
    bypass_p = (h, F(0), quarter, quarter)
    q = (F(1), F(1), F(0), F(0))
    near_greedy(q)
    split_extremes(q)
    cost = F(1,24)
    for p in (open_p, bypass_p):
        assert p[0]+p[1] == p[2]+p[3] == h and p[0]+p[2] == 3*quarter
    assert mean(open_p, q) == mean(bypass_p, q) == h
    for n in (1, 2, 3, 4, 5, 6):
        good = concentrated(n)
        assert expected_batch(bypass_p,q,n,True) == good
        assert expected_batch(open_p,q,n,True) == 1-good
        assert expected_batch(open_p,q,n,False) == expected_batch(bypass_p,q,n,False) == h
        if n >= 2:
            assert good >= F(7,12) and h*(1-good) < h*good-cost
    for name, a, b in (
        ("specified optimal continuation", 1, 1),
        ("ordinary frozen-actor expectation", h, h),
        ("printed ratio, n=2 (expectation)", 1-concentrated(2), concentrated(2)),
        ("printed ratio, n->infinity", limit(open_p,q), limit(bypass_p,q)),
    ):
        print(f"{name}: successor values {a}, {b}; root scores {h*a}, {h*b-cost}")
    assert concentrated(2) == F(7,12) and limit(bypass_p,q) == F(2,3)

    # Interior probabilities, with the same base marginals and acceptance rate.
    # Tiny perturbation of both tables toward their common independent law.
    neutral = (F(3,8), F(1,8), F(3,8), F(1,8))
    mix = F(1,16)
    interior = [tuple((1-mix)*v+mix*u for v,u in zip(p, neutral)) for p in (open_p,bypass_p)]
    a,b = (expected_batch(p,q,2,True) for p in interior)
    assert all(min(p)>0 and p[0]+p[1]==h and p[0]+p[2]==3*quarter for p in interior)
    assert h*a < h*b-cost and mean(interior[0], q) == mean(interior[1], q) == h
    print(f"all-positive control, n=2: root gap (open - bypass) {h*(a-b)+cost}")
    # Uniform on support, value constant on support, and a deterministic actor.
    for p, values in (([quarter]*4,q), (open_p,[F(2)]*4), ([1,0,0,0],q), (neutral,q)):
        assert expected_batch(p,values,2,True) == mean(p,values) == limit(p,values)
    for n in (2, 16, 64, 256):
        for weighted in (True, False):
            probs = paired(n, weighted)
            assert probs[1] == 0
            if n == 2:
                assert probs[2] == (F(9,16) if weighted else F(5,16))
            print(f"n={n} weighted={weighted} P(open, tie, bypass) =",
                  *(f"{float(value):.12g}" for value in probs))


if __name__ == "__main__":
    main()
