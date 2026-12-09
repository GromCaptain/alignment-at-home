# SPDX-License-Identifier: Apache-2.0
"""All-or-none early feedback. Directed bounds for any causal reviewer."""
from fractions import Fraction as F
from math import comb, floor, ceil

GRID = 10**17


def immediate(n,k,c):
    """Optimal value when every past bit is visible, including the skip option."""
    if not k or not c:
        return F(0)
    if n==k:
        return c
    x,y = c.numerator,c.denominator-c.numerator
    term = total = 1
    for j in range(1,k+1):
        term = term*(n+1-j)*x//j
        total = y*total+term
    return c*(1-F(comb(n-1,k)*x**k,total))


def balance(yes,no):
    """Max over x of min(x, x*yes+(1-x)*no), with an attaining x."""
    if yes>=no:
        return yes,F(1)
    x = no/(1+no-yes)
    return x,x


def band(n,k,blocks,a,s,q99,q100,uniform=False):
    """q99 and q100 are normal-tail survival lower bounds after checking or skipping first."""
    assert 1<k<n-1 and 0<=a<=1
    lo = hi = F(k,n)
    for _ in range(1,blocks):
        lower = []
        for j,q in ((k-1,q99),(k,q100)):
            quiet = min(lo,s)*q
            mixed = (1-a)*quiet+a*immediate(n-1,j,lo)
            lower.append(min(quiet,mixed) if uniform else mixed)
        upper = [(1-a)*hi+a*immediate(n-1,j,hi) for j in (k-1,k)]
        lo = F(floor(GRID*balance(*lower)[0]),GRID)
        hi = F(ceil(GRID*balance(*upper)[0]),GRID)
        assert lo<=hi
    return lo,hi
