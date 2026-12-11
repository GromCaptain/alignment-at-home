# SPDX-License-Identifier: Apache-2.0
"""Exact two-point lower test, finite upper test and policy checks for the one-bit model."""
from fractions import Fraction as F
from math import comb
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
import decide as d


def budget(e):
    return (2-1/(2+5*e))/3


def width(b):
    return (1/(2-3*b)-2)/5


def majority_error(n,h):
    """Minimum equal-prior decision error for the centered pair. Exact integers."""
    if not n:
        return F(1,2)
    if n%2==0:
        n -= 1  # a fair tie on the last vote leaves the same error
    p = F(1,2)-h
    a,b = p.numerator,p.denominator-p.numerator
    i = n//2+1
    term = comb(n,i) * a**i * b**(n-i)
    total = term
    while i<n:
        term,rem = divmod(term*(n-i)*a,(i+1)*b)
        assert not rem
        total += term
        i += 1
    return F(total,p.denominator**n)


def threshold(h):
    # log(40)<3.689. A simple rational check uses exp's positive series.
    alpha = F(1,20)
    n = F(3689,2000)/h**2
    hi = upper = -(-n.numerator//n.denominator)
    lo = 0
    while hi>lo+1:
        mid = (hi+lo)//2
        if majority_error(mid,h) > alpha:
            lo = mid
        else:
            hi = mid
    assert majority_error(lo,h)>alpha>=majority_error(hi,h)
    return hi,upper


def answer(z,e):
    lo = max(F(0), (z-e-F(1,10))*F(5,4))
    hi = min(F(1), (z+e-F(1,10))*F(5,4))
    if lo>hi:
        return None
    def cap(p):
        return F(1) if 4*p<=1 else F(1,4)/p
    q0 = cap(1-lo)
    q1 = min(cap(hi),1-q0)
    n = (1-q0-q1)/3
    assert n+max(q0,q1)<=1
    assert 4*hi*q1<=1 and 4*(1-lo)*q0<=1 and 3*n+q0+q1==1
    # Compare against a separately optimized polytope.
    optimum,_,_ = d.maximize([((1,1,0),1),((1,0,1),1),((3,1,1),1),
                              ((0,4*(1-lo),0),1),((0,0,4*hi),1)], [1,F(1,2),F(1,2)])
    assert optimum==n+(q0+q1)/2
    return 1-optimum


def main():
    for value,target in zip(("3.689","6.11"),(40,448),strict=True):
        s = term = F(1)
        for i in range(1,40):
            term *= F(value)/i
            s += term
        assert s>target
    for e in map(F,("0","1/100","1/25","1/10","2/5")):
        costs = [v for i in range(101) if (v:=answer(F(i,100),e)) is not None]
        assert max(costs)==budget(e)
        print("bias",e,"feasible points",len(costs),"worst cost",max(costs))
    e = F(1,25)
    for b in map(F,("0.52","0.53","0.55")):
        h = width(b)-e
        assert budget(e+h)==b
        print("forms",b,"extra bias",h,"necessary / sufficient",*threshold(h))


if __name__=="__main__":
    if not __debug__:
        raise SystemExit("Assertions required")
    main()
