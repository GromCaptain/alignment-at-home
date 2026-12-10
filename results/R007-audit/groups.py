# SPDX-License-Identifier: Apache-2.0
"""Exact audit lotteries for a partition with shared and isolated errors."""
import argparse
from fractions import Fraction as Q
from itertools import accumulate, combinations, product
from math import floor, comb


def region(sizes, k):
    """Inequalities a*g+b*d<=c. g is group coverage, d is item coverage."""
    if not sizes or any(type(n) != int or n <= 0 for n in sizes):
        raise ValueError("use positive integer group sizes")
    if type(k) != int or not 0 <= k <= sum(sizes):
        raise ValueError("read count out of range")
    cons = [(-1,0,0), (0,-1,0), (1,0,1), (0,1,1)]
    tail = sum(sizes)
    for j,n in enumerate(sorted(sizes)+[0]):
        cons.append((j,tail,k))
        tail -= n
    return cons


def frontier(sizes,k):
    constraints = region(sizes,k)
    vertices = set()
    for (a,b,c),(e,f,h) in combinations(constraints,2):
        det = a*f-b*e
        if det:
            g,d = Q(c*f-b*h,det), Q(a*h-c*e,det)
            if all(x*g+y*d <= z for x,y,z in constraints):
                vertices.add((g,d))
    return sorted(p for p in vertices if not any(
        q!=p and q[0]>=p[0] and q[1]>=p[1] for q in vertices))


def lottery(sizes,k,g,d):
    """Mass on count vectors. Within each group sample that many uniformly."""
    if not all(a*g+b*d<=c for a,b,c in region(sizes,k)):
        raise ValueError("unattainable coverage")
    mu = [max(Q(g),n*Q(d)) for n in sizes]
    spare = k-sum(mu)
    for i,n in enumerate(sizes):
        delta = min(spare,n-mu[i])
        mu[i] += delta
        spare -= delta
    ends = list(accumulate(mu,initial=Q()))
    cuts = sorted({Q(),Q(1)} | {(-x)%1 for x in ends})
    out = {}
    for lo,hi in zip(cuts,cuts[1:]):
        counts = tuple(floor(b+lo)-floor(a+lo) for a,b in zip(ends,ends[1:]))
        out[counts] = out.get(counts,Q())+hi-lo
    assert sum(out.values())==1
    assert all(sum(x)==k and all(0<=a<=n for a,n in zip(x,sizes)) for x in out)
    for i,n in enumerate(sizes):
        assert sum(p for x,p in out.items() if x[i]) >= g
        assert sum(p*x[i] for x,p in out.items()) == mu[i] >= n*d
    return out


def checks():
    sizes = [1,3,8]
    points = frontier(sizes,2)
    assert points == [(Q(1,6),Q(1,6)),(Q(3,7),Q(1,7)),(Q(2,3),Q(1,12))]
    # Expand the lotteries to audit pairs and check every location directly.
    blocks = [range(1),range(1,4),range(4,12)]
    for g,d in points:
        pairs = {}
        for counts,p in lottery(sizes,2,g,d).items():
            choices = list(product(*(combinations(b,j) for b,j in zip(blocks,counts))))
            for sample in choices:
                pair = frozenset().union(*sample)
                pairs[pair] = pairs.get(pair,0)+p/len(choices)
        assert sum(pairs.values()) == 1
        hit = lambda S:sum(p for pair,p in pairs.items() if pair.intersection(S))
        assert min(map(hit,blocks))==g and min(hit([i]) for i in range(12))==d
    for eta, expected in [(Q(4,5),points[1:]),(Q(11,12),points[:2])]:
        scores = [(1-eta)*g+eta*d for g,d in points]
        assert [p for p,v in zip(points,scores) if v==max(scores)]==expected
    tested = 0
    for length in range(1,5):
        from itertools import combinations_with_replacement
        for ns in combinations_with_replacement(range(1,6),length):
            for k in range(sum(ns)+1):
                pts = frontier(ns,k)
                assert max(g for g,d in pts)==min(1,Q(k,length))
                assert max(d for g,d in pts)==Q(k,sum(ns))
                for g,d in pts:
                    lottery(ns,k,g,d)
                tested += 1
    print("Exact group, item and budget checks passed for",tested,"partition/budget pairs.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('sizes',nargs='*',type=int,default=[1,3,8])
    parser.add_argument('--reads',type=int,default=2)
    parser.add_argument('--isolated',type=Q,default=Q(5,6))
    parser.add_argument('--check',action='store_true')
    a = parser.parse_args()
    if a.check:
        checks()
    if not 0<=a.isolated<=1:
        parser.error("isolated probability must be in [0,1]")
    pts = frontier(a.sizes,a.reads)
    score = lambda p:(1-a.isolated)*p[0]+a.isolated*p[1]
    best = max(map(score,pts))
    for g,d in pts:
        print("group",g,"item",d,"detection",score((g,d)),
              "*" if score((g,d))==best else "")
        for counts,p in sorted(lottery(a.sizes,a.reads,g,d).items()):
            print("  ",counts,"with probability",p)
    print("Minimum worst false clearance if all clean batches pass:",1-best)


if __name__ == '__main__':
    main()
