# SPDX-License-Identifier: Apache-2.0
"""Directed integer bounds. No simulated rare events or floating-point decisions."""
from fractions import Fraction as F
from math import ceil, floor

UNIT = 10**95


def kernels(w,p,a,b):
    """Arrays indexed by deficit relative to L-1 useful skips per group."""
    if not 0 <= b <= a <= 1:
        raise ValueError("need 0 <= missed <= exceptional <= 1")
    a,b = F(a),F(b)
    length = len(p)
    live,dead = [F(0)]*length,[F(0)]*length
    for i,prob in enumerate(p,1):
        end = min(i+w-1,length)
        live[length-end] += prob*(1-a)
        live[length-i] += prob*(a-b)
        (dead if i<end else live)[length-i] += prob*b
    assert sum(live)+sum(dead)==1
    return live,dead


def directed(n,k,w,p,a,b,up,unit):
    """Bound probability of reaching n-k skips before an uncovered position."""
    u = n-k
    length = len(p)
    budget = k*(length-1)-u
    if budget<0:
        return 0
    live,dead = kernels(w,p,a,b)
    rnd = ceil if up else floor
    carry = [(j,rnd(x*unit)) for j,x in enumerate(live) if x]
    kill = [(j,rnd(x*unit)) for j,x in enumerate(dead) if x]
    def div(x):
        return (x+unit-1 if up else x)//unit
    # After j cycles, a deficit above budget cannot succeed even at max length.
    row = [unit]
    stopped = 0
    for j in range(1,k+1):
        out = [0]*min(budget+1,len(row)+length-1)
        for t,h in enumerate(row):
            if not h:
                continue
            for z,weight in carry:
                if t+z>=len(out):
                    break
                out[t+z] += h*weight
        cap = j*(length-1)-u
        if cap>=0 and kill:
            # Even a terminal mark suffices if its own pre-check skips reach u.
            prefix = []
            acc = 0
            for h in row:
                acc += h
                prefix.append(acc)
            stopped += div(sum(weight*prefix[min(cap-z,len(row)-1)]
                               for z,weight in kill if z<=cap))
        row = list(map(div,out))
    return min(unit,stopped+sum(row))


def survival(n,k,w,p,a,b,unit=UNIT):
    if not 0 < k <= n or w<2 or unit<1:
        raise ValueError("invalid instance")
    lo,hi = [directed(n,k,w,p,a,b,up,unit) for up in (False,True)]
    assert 0<=lo<=hi<=unit
    return F(lo,unit),F(hi,unit)


def power(x,n,up,unit=UNIT):
    if n<0 or not 0<=x<=1:
        raise ValueError("invalid probability power")
    a = (ceil if up else floor)(x*unit)
    z = unit
    def div(t):
        return (t+unit-1 if up else t)//unit
    while n:
        if n%2:
            z = div(z*a)
        n //= 2
        a = div(a*a)
    return F(z,unit)


def value(q,s,blocks):
    """Guaranteed lower endpoint and matching-model upper endpoint."""
    return s*power(q[0],blocks,False),s*power(q[1],blocks-1,True)


def horizon(q,s,target):
    """Enclose the last qualifying horizon. For the witness channel only."""
    if not (0<target<s and 0<q[0]<=q[1]<1):
        raise ValueError("need an interior crossing")
    lo,hi = 0,1
    while s*power(q[0],hi,False)>=target:
        lo,hi = hi,2*hi
    while hi-lo>1:
        mid = (lo+hi)//2
        if s*power(q[0],mid,False)>=target:
            lo = mid
        else:
            hi = mid
    if s*power(q[1],hi,True)>=target:
        raise ArithmeticError("increase power precision")
    return lo,hi


def original(n,k,w,d,c,e,immediate=False,unit=UNIT):
    """Old #38 schedule. An independent flag reveals a bit one slot early
    (or reveals a checked bit immediately, if immediate=True)."""
    m = n-k*w
    assert 0<d<w and m>0 and w>=2
    # Scaled integer recursion rounded down and up separately.
    def calc(up):
        levels = [unit]+[0]*m
        transitions = []
        for j in range(m+1):
            h = min(d,j)
            weights = [(j-i,c*(1-e)) for i in range(h)]
            # Long branch. A one-early confirmation matters only for its
            # first possible check. Immediate confirmation matters except last.
            exposed = (sum(c*(1-c*max(0,t-w)) for t in range(h+1,h+w))
                       if immediate else c)
            weights.append((j-h,1-h*c-e*exposed))
            assert min(v for _,v in weights)>=0
            transitions.append(weights)
        for _ in range(k):
            levels = [(ceil if up else floor)(sum(levels[j]*v for j,v in row))
                      for row in transitions]
        return F(levels[m],unit)
    return calc(False),calc(True)
