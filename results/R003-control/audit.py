# SPDX-License-Identifier: Apache-2.0
"""Cross-check routing, leakage, fallback, and sharp topology examples."""
from fractions import Fraction as Q
from itertools import combinations, product
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import routes as r


def small():
    graphs = decisions = examined = 0
    for n in range(1, 5):
        sets = list(r.subsets(range(n)))
        for graph in r.subsets(r.clique(n)):
            edges = sorted(graph)
            graphs += 1
            for b, pulse in product(range(len(edges)+1), (False, True)):
                decisions += 1
                actual = set()
                for primary, backup in r.plans(n, edges, b, pulse):
                    examined += 1
                    # A second endpoint always works under one outage.
                    unsafe = {x for i, x in enumerate(primary) if i not in backup}
                    actual.add(frozenset(range(n)) - unsafe)
                family = {U for U in sets if any(U <= V for V in actual)}
                assert family == {U for U in sets if r.feasible(edges, U, b, pulse)}
                v, policy, dual = r.solve(n, edges, b, pulse)
                assert all(sum(dual[i] for i in U) <= 1-v for U in actual)
                for U in family:
                    plan = r.realize(edges, U, b, pulse)
                    assert U <= r.check_plan(n, edges, plan, b, pulse)
    print("graphs, designs, literal plans", graphs, decisions, examined)


def kmax(n, b, pulse):
    if pulse:
        return min(n, 2*b+1)
    return max(k for k in range(1, n+1) if k*(k-1) <= 2*b)


def prediction(n, b, pulse, q):
    """Noisy disclosure of the first edge's primary on a clique, n >= 3."""
    k = kmax(n, b, pulse)
    if k == 1:
        return 1 - (1-q)/(1+(n-2)*(1-q))
    if k == n-1 and (pulse or b == k*(k-1)//2):
        return q/(1+(n-2)*q)
    return 1-Q(k, n)


def graph_examples():
    for n in range(3, 9):
        edges = r.clique(n)
        for pulse in (False, True):
            for b in sorted({0, 1, n//2, (n-1)*(n-2)//2, len(edges)}):
                v = r.solve(n, edges, b, pulse)[0]
                assert v == 1-Q(kmax(n, b, pulse), n)
    for m in range(1, 5):
        for pulse in (False, True):
            for b in range(m*m+1):
                k = max(i+j for i in range(m+1) for j in range(m+1)
                        if i*j <= (b*(i+j) if pulse else b))
                assert r.solve(2*m, r.bipartite(m), b, pulse)[0] == 1-Q(k, 2*m)
    print("clique and biclique curves agree")


def noise():
    total = 0
    for n in (3, 4):
        edges = r.clique(n)
        for b, pulse in product(range(len(edges)+1), (False, True)):
            for q in (Q(1,2), Q(3,5), Q(3,4), Q(1)):
                v, policy, dual = r.leakage(n, edges, b, pulse, q)
                assert v == prediction(n, b, pulse, q), (n, b, pulse, q, v)
                total += 1
    print("literal noisy games", total)


def certificate(n, b, pulse, q):
    """Project to witness types by edge symmetry. Check each signal response."""
    k = kmax(n, b, pulse)
    R = n-2
    tight = pulse or b == k*(k-1)//2
    # (own primary safe, opposite safe, number of other safe vertices)
    # Represent a uniform choice among the remaining R vertices at each count.
    if k == n:
        design = {(1,1,R): Q(1)}
        adverse = (Q(1), Q(0), Q(0))
    elif k == 1:
        p = 1/(1+R*(1-q))
        design = {(0,1,0): p, (0,0,1): 1-p}
        adverse = (p, Q(0), 1-p)
    elif k == n-1 and tight:
        p = 1/(1+R*q)
        design = {(0,1,R): p, (1,1,R-1): 1-p}
        adverse = (p, Q(0), 1-p)
    elif k == n-1:
        design = {(0,1,R): Q(1,n), (1,0,R): Q(1,n), (1,1,R-1): Q(R,n)}
        adverse = (Q(1,n), Q(1,n), Q(R,n))
    else:
        design = {(1,1,k-2): Q(k,n), (0,0,k): 1-Q(k,n)}
        adverse = (Q(1,n), Q(1,n), Q(R,n))

    def risks(a, c, t):
        return (1-q*a-(1-q)*c, 1-(1-q)*a-q*c, 1-Q(t,R))

    def possible(a, c, t):
        s = a+c+t
        if pulse:
            # At the maximum odd size all internal capacity is used.
            return s <= k and not (a > c and s == 2*b+1)
        return s*(s-1)//2 + (a > c) <= b

    assert sum(design.values()) == sum(adverse) == 1
    assert min(*design.values(), *adverse) >= 0
    assert all(0 <= key[2] <= R and possible(*key) for key in design)
    high = max(sum(w*risks(*key)[z] for key, w in design.items()) for z in range(3))
    low = min(sum(p*x for p, x in zip(adverse, risks(a,c,t)))
              for a,c in product(range(2),repeat=2) for t in range(R+1)
              if possible(a,c,t))
    assert high == low == prediction(n,b,pulse,q), (n,b,pulse,q,high,low)


def curves():
    cases = 0
    for n in range(3, 25):
        points = {k*(k-1)//2 for k in range(1, n+1)}
        for b, pulse, q in product(sorted(points | {p+1 for p in points} | set(range(n//2+1))),
                                   (False, True), (Q(1,2), Q(7,11), Q(3,4), Q(1))):
            certificate(n, b, pulse, q)
            cases += 1
    print("symmetry certificates", cases)


def fallback():
    # Bounds are on denominator d probabilities. For silence, use d^2 units.
    checked = 0
    for d in range(1, 7):
        for h in range(1, d+1):
            for a, x, y in product(range(d+1), repeat=3):
                for passive in (False, True):
                    # Check all subset inequalities after clearing denominators.
                    cap = h*a if passive else h
                    scale = d if passive else 1
                    errors = (x,y) if passive else (a,x,y)
                    price = sum(max(0,(h-e)*scale) for e in errors)
                    inequalities = all(sum((h-e)*scale for e in S) <= cap
                                       for k in range(1,len(errors)+1)
                                       for S in combinations(errors,k))
                    # Construct the fallback and check every target separately.
                    if price <= cap:
                        mass = [max(0,(h-e)*scale) for e in errors]
                        probs = [Q(z,h*scale) for z in mass]
                        assert sum(probs) <= (Q(a,d) if passive else 1)
                        assert all(Q(h,d)*(1-p) <= Q(e,d) for e,p in zip(errors,probs))
                    assert inequalities == (price <= cap)
                    checked += 1
    print("three-target cap vectors", checked)


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O.")
    small()
    graph_examples()
    noise()
    curves()
    fallback()
