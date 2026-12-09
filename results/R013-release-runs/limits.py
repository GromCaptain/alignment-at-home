# SPDX-License-Identifier: Apache-2.0
"""A prefix obstruction for arbitrary causal reviewers."""
from fractions import Fraction as F
from math import ceil
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from runs import PI,S,TARGET,plan,rho
from bursts import immediate

GRID = 10**18


def ceiling(d,prob,k=100,n=5000,blocks=100):
    assert k<d<=n and 0<=prob<=1
    c = F(k,n)
    for _ in range(blocks-1):
        c = F(ceil(GRID*((1-prob)*c+prob*immediate(d,k,c))),GRID)
    return c


def prefix(mean,d):
    # Downward grid rounding prevents enormous rational continuation inputs.
    p = PI+(1-PI)*rho(mean)
    return F((PI*p**(d-2)*GRID)//1,GRID)


def first(lo,hi,predicate):
    assert not predicate(lo) and predicate(hi)
    while hi-lo>1:
        mid = (lo+hi)//2
        if predicate(mid):
            hi = mid
        else:
            lo = mid
    return hi


def report():
    rate = first(23000,25000,lambda i:ceiling(5000,F(i,10**6))<TARGET)
    d = first(4500,5000,lambda i:ceiling(i,PI)<TARGET)
    m = first(10000,50000,lambda i:ceiling(5000,prefix(i,5000))<TARGET)
    print('sufficient uninterrupted prefix mass (millionths)',rate)
    print('prefix decisions at 3 percent',d,'upper',float(ceiling(d,PI)))
    print('Markov mean from',m,'upper',float(ceiling(5000,prefix(m,5000))))
    assert (rate,d,m)==(23865,4897,21844)
    for mean in ('5.2','6'):
        slow = 10**6
        weight = rho(mean)/rho(slow)
        p = weight*prefix(slow,5000)
        v = ceiling(5000,p)
        print('mixture mean',mean,'slow weight',float(weight),'prefix lower',float(p),'upper',float(v))
        assert v<TARGET
    # Even adjacent independence can conceal long episodes. Mix the slow
    # chain with one forbidding adjacent releases. On the full prefix the
    # fixed policy spends one check every I positions until exhaustion.
    weight = PI/(1-F(1,slow))
    expected = sum(i*x for i,x in enumerate(plan(48,S,1,100),1))
    bad = weight*prefix(slow,5000)*(1-100*expected/5000)
    upper = S*(1-bad)**99
    print('independent adjacent pairs, fixed policy upper',float(upper))
    assert upper<TARGET


if __name__=='__main__':
    report()
