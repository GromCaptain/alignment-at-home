# SPDX-License-Identifier: Apache-2.0
"""A fixed path reusing all earlier observations. See reuse.md."""
from fractions import Fraction as F
from math import ceil, isqrt

ENTRY = F(2,27)
S = F(1,5)
TARGET = F(3,10)


def plan(q):
    if q <= S:
        return TARGET + F(3,5)*(S-q)/(S-ENTRY)
    return TARGET + 6*(q-S)


def ceiling(q,r,shortfall):
    extra = shortfall*min(4,(1-r)/r)
    return max(F(".001"),F(".48")-F(".04")/r+max(0,F(".20")-F(".04")/r)+extra+6*(r-q))


def root_upper(a):
    scale = 10**14
    return F(isqrt(int(a*scale**2))+1,scale)


def credit(q,r,shortfall):
    p,u = plan(q),ceiling(q,r,shortfall)
    if p<=u:
        return 0
    assert 0<u<p<1
    return max(0,q*(1-root_upper(p*u)-root_upper((1-p)*(1-u)))/2)


def grid(k):
    # Finer spacing near the minimum.
    left,right = [S],[S]
    while left[-1]>ENTRY:
        q = left[-1]
        left.append(max(ENTRY,q-(F(".004")+2*(S-q))/k))
    while right[-1]<TARGET:
        q = right[-1]
        right.append(min(TARGET,q+(F(".003")+F(".7")*(q-S))/k))
    return left[::-1]+right[1:]


def design(k,shortfall=0):
    points = grid(k)
    steps = len(points)-1
    # For the two-stage study reserve half of each error budget.
    factor = 560 if shortfall else 180
    budget = 1
    while F(2718,1000)**budget<factor*steps:
        budget += 1
    counts = {}
    for q,r in zip(points,points[1:]):
        old = sum(n*credit(t,r,shortfall) for t,n in counts.items())
        now = credit(q,r,shortfall)
        assert now>0
        counts[q] = max(1,ceil((budget-old)/now))
        assert old+counts[q]*now>=budget
    return sum(counts.values()),k,counts


if __name__=="__main__":
    if not __debug__:
        raise SystemExit("enable assertions")
    total,k,counts = min(design(k) for k in range(3,17))
    print("grid",k,"steps",len(counts),"pre-target cap",total)
    for q,n in counts.items():
        print(q,n)
    total,k,counts = min(design(k,F(".001")) for k in range(6,17))
    print("with audit, grid",k,"steps",len(counts),"pre-target cap",total)
    for q,n in counts.items():
        print(q,n)
