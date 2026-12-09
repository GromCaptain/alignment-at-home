# SPDX-License-Identifier: Apache-2.0
"""Small-game falsification tests and a separate full-size counting check."""
from collections import defaultdict
from fractions import Fraction as Q
from itertools import combinations
from math import comb
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
import bounds as b


def expand(n,k,w,d,c):
    """Enumerate bit strings. Merge identical schedules before evaluating."""
    if not k:
        return {(0,)*n:Q(1)}
    law = defaultdict(Q)
    for i,length,p in b.choices(w,min(d,n-k*w),c):
        prefix = tuple(int(j==i) for j in range(1,length+1))
        for tail,v in expand(n-length,k-1,w,d,c).items():
            law[prefix+tail] += p*v
    return law


def tree(law,w,c):
    """Partition only by actual bits visible at each decision."""
    n = len(next(iter(law)))
    assert sum(law.values())==1 and min(law.values())>0
    exposed = Q()
    def go(t,rows):
        nonlocal exposed
        mass = sum(rows.values())
        if t==n:
            return c*mass
        act = sum(v*x[t] for x,v in rows.items())
        if act==0:
            exposed += mass
            return Q()
        assert act>=c*mass
        children = defaultdict(dict)
        for x,v in rows.items():
            children[x[:max(0,t+2-w)]][x] = v
        return min(act,sum(go(t+1,part) for part in children.values()))
    value = go(0,law)
    return value,exposed


def pointwise(n,k,w,c):
    loss,rows,z = b.dual(n,k,w,c,scale=10**30,keep=True)
    assert loss>0
    count = 0
    for s in combinations(range(n),k):
        weights = [rows[sum(j<=i-w for j in s)][i] for i in range(n)]
        assert min(weights)>=0 and sum(weights)<=z
        gain = c*sum(weights)-sum(weights[i] for i in s)
        assert gain>=loss*z
        count += 1
    return count,loss


def count_by_tail(m,k,d,c):
    """Sum over the number j of length-d increments.

    For the other k-j increments count bounded weak compositions with
    sum at most m-1-j*d by inclusion-exclusion and one slack variable.
    """
    total = Q()
    for j in range(min(k,(m-1)//d)+1):
        cap,r = m-1-j*d,k-j
        ways = sum((-1)**i*comb(r,i)*comb(cap-i*d+r,r)
                   for i in range(min(r,cap//d)+1))
        assert ways>=0
        total += comb(k,j)*(1-d*c)**j*c**r*ways
    return total


def main():
    if not __debug__:
        raise RuntimeError("enable assertions")
    cases = tested = plans = 0
    for n in range(2,11):
        for k in range(1,n):
            for w in range(1,n):
                m = n-k*w
                if m<=0:
                    continue
                for c in (Q(1,n+1),Q(1,w+1),Q(1,w)):
                    num,loss = pointwise(n,k,w,c)
                    plans += num
                    cases += 1
                    for d in range(m+1):
                        try:
                            for h in range(d+1):
                                b.choices(w,h,c)
                        except ValueError:
                            continue
                        law = expand(n,k,w,d,c)
                        assert all(len(x)==n and sum(x)==k for x in law)
                        value,exposed = tree(law,w,c)
                        p = b.bad(m,k,d,c)
                        assert exposed==p==b.polynomial(m,k,d,c)
                        assert value==c*(1-p)<=c-loss
                        if d==m:
                            assert p==comb(m+k-1,k)*c**k
                        tested += 1
    print("dual tables, schedule inequalities, disclosure trees",cases,plans,tested)
    for d,c in ((7,Q(18019,10**6)),(2,Q(981,50000))):
        assert count_by_tail(100,100,d,c)==b.bad(100,100,d,c)
        # Reconstruct the no-visible-check cell at every root position.
        for h in range(d+1):
            branches = b.choices(49,h,c)
            assert sum(p for _,_,p in branches)==1 and min(p for _,_,p in branches)>0
            for t in range(1,h+50):
                mass = sum(p for i,_,p in branches if i>t-49)
                checked = sum(p for i,_,p in branches if i==t)
                assert checked>=c*mass
        print("full-size count and local coverage passed for strip",d)
    # A nearby invalid extension fails the probability budget.
    try:
        b.choices(49,8,Q(18019,10**6))
    except ValueError:
        pass
    else:
        raise AssertionError("an infeasible strip was accepted")


if __name__=="__main__":
    main()
