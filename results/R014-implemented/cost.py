# SPDX-License-Identifier: Apache-2.0
"""Information lower bound and one finite path through the linked example."""
from fractions import Fraction as F
from math import ceil, isqrt
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
from linked import ENTRY, TARGET, rates

S = F(1,5)
DROP = F(1,48)


def log_bounds(x):
    """Rational enclosure by the odd-power series, with geometric remainder."""
    if x < 1:
        a,b = log_bounds(1/x)
        return -b,-a
    t = (x-1)/(x+1)
    n = 160
    a = 2*sum(t**(2*i+1)/(2*i+1) for i in range(n))
    return a, a+2*t**(2*n+1)/((2*n+1)*(1-t*t))


def information():
    p = F(".30")
    q = p-DROP
    # Lower the matching-cell execution rate for group A to reach zero.
    assert F(".001")==S*F(".96")*F(".25")*DROP
    left = S-DROP/(6-F(".60")/(S-ENTRY))
    assert ENTRY<left and rates(left)<F(".5")
    need = [F(".9")*a for a in log_bounds(F(19))]
    per = [S*F(".48")*(p*a+(1-p)*b)
           for a,b in zip(log_bounds(p/q),log_bounds((1-p)/(1-q)))]
    lo,hi = need[0]/per[1],need[1]/per[0]
    assert int(lo)==int(hi)
    print("KL bound",float(lo),"to",float(hi),"left endpoint",float(left))


def edge(q,r):
    # Sufficient lower rate at r, plus worst drift since q.
    null = F(".48")-F(".04")/r+max(0,F(".20")-F(".04")/r)+6*(r-q)
    gap = rates(q)-null
    if gap<=0:
        return None
    # Hoeffding exponent at least 4 for false pass and 8 for false fail.
    # Split the separation 5:7 and verify both exponents exactly.
    threshold = null+gap*F(5,12)
    n = ceil(F(12)/gap**2)
    assert 2*n*(threshold-null)**2>=4
    assert 2*n*(rates(q)-threshold)**2>=8
    # Each group's enrollment is binomial with probability q/2.
    # Ensure (mean-n)^2/(2 mean) >= 8 via mean >= n+16+4 sqrt(n).
    cap = ceil(2*(n+16+isqrt(16*n)+1)/q)
    mean = cap*q/2
    assert mean>=n and (mean-n)**2>=16*mean
    return cap,n,ceil(n*threshold)


def path():
    # Minimize the sum of these particular sufficient stage caps on a grid.
    grid = [ENTRY]+[F(i,1000) for i in range(75,301)]
    best = {ENTRY:(0,[])}
    for j,r in enumerate(grid[1:],1):
        for q in grid[:j]:
            if q not in best:
                continue
            plan = edge(q,r)
            if plan is None:
                continue
            cost,steps = best[q]
            new = cost+plan[0]
            if r not in best or new<best[r][0]:
                best[r] = new,steps+[(q,r,*plan)]
    total,steps = best[TARGET]
    # exp(-4)<.05 and 4*steps*exp(-8)<.05 by a rational lower bound on exp(1).
    assert F(2718,1000)**4>20 and F(2718,1000)**8>80*len(steps)
    print("from to cap per_group_n minimum_executions")
    for step in steps:
        print(*step)
    print(len(steps),"transitions, total cap",total)


if __name__=="__main__":
    if not __debug__:
        raise SystemExit("enable assertions")
    information()
    path()
