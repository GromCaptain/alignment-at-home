# SPDX-License-Identifier: Apache-2.0
"""Exact uniform payment separation for fixed finite releases."""
from fractions import Fraction as F
from math import comb


def optimum(n,k,b):
    if not 0<=k<n or not 0<=b<=n:
        raise ValueError("use 0 <= allowed errors < answers and a valid cap")
    # Probability of the count under k and k+1, common denominator.
    den=comb(n,b)
    good=bad=0
    for j in range(min(b,k+1)+1):
        a=comb(k,j)*comb(n-k,b-j)
        d=comb(k+1,j)*comb(n-k-1,b-j)
        if good+bad+a+d>=den:
            coin=F(den-good-bad,a+d)
            margin=2*(good+coin*a)/den-1
            assert margin==1-2*(bad+coin*d)/den
            return margin,j,coin
        good+=a
        bad+=d
    raise AssertionError("probabilities did not sum")


def minimum(n,k,target):
    lo,hi=-1,n
    while hi-lo>1:
        m=(lo+hi)//2
        if optimum(n,k,m)[0]>=target:
            hi=m
        else:
            lo=m
    return hi


def check():
    for n in range(1,15):
        for k in range(n):
            last=0
            for b in range(n+1):
                margin,j,p=optimum(n,k,b)
                assert last<=margin<=1 and 0<=p<=1
                last=margin
                # Check both requirements beyond the adjacent pair too.
                for e in range(n+1):
                    accept=sum(comb(e,i)*comb(n-e,b-i)*(1 if i<j else p)
                               for i in range(j+1))/F(comb(n,b))
                    assert (2*accept-1 if e<=k else 1-2*accept)>=margin
            assert last==1
    n,k=384,3
    assert optimum(n,k,1)[0]==F(1,2*(n-k)-1)
    for goal in [F(".01"),F(".1"),F(".5"),F(".90")]:
        b=minimum(n,k,goal)
        assert optimum(n,k,b-1)[0]<goal<=optimum(n,k,b)[0]
        print("target, cap, margin, tie count and probability",goal,b,*optimum(n,k,b))
    # Uniform mean bound using the earlier of the two decisive counts.
    print("mean interval at .90",F(".90")*(n-k),
          F(".90")*(n+1)*max(F(n-k,n-k+1),F(k+1,k+2)))


if __name__=="__main__":
    if not __debug__:
        raise SystemExit("enable assertions")
    check()
