# SPDX-License-Identifier: Apache-2.0
"""Exact checks and a next-step calculator for the two prefix promises."""
from fractions import Fraction as Q
from itertools import product
from math import ceil, floor
import argparse

s, a, z = Q(3,100), Q(26,300), Q(17,300)
ret, exc = Q(1,25), Q(1,10)
# p, d, intercept, miss and fault prices, P oracle debit, T oracle
# intercept and prices. All coefficients multiply counts or sums of rates.
rules = {
    "stable": (Q(1,100), Q(26,100), 2*a*Q(2,5), Q(1,2), 1,
               Q(176,10000), z-2*a*exc, Q(1,2), Q(94,100)),
    "pooled": (Q(5,1000), Q(731,3000), Q(12,1000), Q(8,100), Q(133,300),
               z/2+Q(22,100)*ret, z/2-a*exc, Q(1,4), Q(47,100))
}


def lower(mode, n, misses, faults):
    p,d,i,j,k,h,l,u,v = rules[mode]
    B = 15 + Q(6,5)*misses
    F = Q(3,2)*(6+Q(202,100)*faults)
    return i*n-j*B-k*F, l*n-u*B-v*F


def read(mode,m,n,x,y):
    if min(m,n,x,y)<0 or x+y>n:
        raise ValueError("impossible counts")
    p,d,_,_,_,h,*_ = rules[mode]
    credit,adv = lower(mode,n,x,y)
    funds = m*p+max(-n*d,credit)
    return ("T" if funds>d else "P",funds,adv-h*m)


def exp_bounds(x):
    assert 0<=x<6
    term = total = Q(1)
    for k in range(1,51):
        term *= x/Q(k)
        total += term
    return total,total+term*x/(51-x)


def tails():
    for t,c,k in [(Q(3,10),15,Q(6,5)),(Q(4,5),6,Q(202,100))]:
        assert exp_bounds(t*c)[0]>80 and exp_bounds(t*k)[0]*(1-t)>1
    for t,c,k in [(Q(1,5),22,Q(111,100)),(Q(4,5),6,Q(155,100))]:
        assert exp_bounds(t*c)[0]>80 and exp_bounds(t)[1]<1+t*k


def planning(mode):
    p,d,_,_,_,h,*_ = rules[mode]
    def path(n):
        return lower(mode,n,22+Q(111,100)*Q(408,10000)*n,
                     6+Q(155,100)*Q(2,3)*Q(13,10000)*n)
    c,e = (-v for v in path(0))
    g,w = (v+b for v,b in zip(path(1),(c,e)))
    assert g>0 and w>0
    m = 1+floor((d+d*c/(d+g))/p)
    n = 1+floor((e+h*m)/w)
    assert w*n-e>h*m
    print(mode,"g,c,w,e",g,c,w,e,"P cap",m,"oracle by total",m+n)


def check():
    tails()
    for U,E,M,R in product(range(2),repeat=4):
        F = U*max(M,R)
        N = U*(1-E)
        P = s-R*Q(1,4)
        L = U*((-Q(1,20)+E*(Q(1,4)-M))+2*P)/3
        C = max(0,P)
        assert L>=a*U-N*Q(1,12)-F*Q(1,2)
        assert L-C>=a*U-s-N*Q(1,12)-F*Q(47,100)
        assert max(0,s-L)<=s*(1-U)+Q(8,300)*N+Q(133,300)*F
        assert max(0,s-L)<=s*(1-U)+Q(83,300)*U+R*Q(1,6)
    for mode,(p,d,*_) in rules.items():
        planning(mode)
        m=n=0
        for t in range(1,3001):
            # All records marked as protected faults on T gives the floor.
            if read(mode,m,n,0,n)[0]=="T":
                n+=1
            else:
                m+=1
            assert n==ceil(t*p/(p+d))-1 and m*p>n*d
        assert read(mode,0,0,0,0)[0]=="P"
    # Adverse pooled half at the critical mix, including every T slot.
    q=Q(15,746)
    fill=Q(1,2)-q-(1-q)*ret
    assert 0<fill<(1-q)*(1-ret)
    assert q*(-Q(74,300)*(1-exc)-ret/6)+(1-q)*ret*(-Q(22,100))+fill*s==0
    assert Q(2,3)*Q(1,100)-Q(1,3)*Q(8,10)==-Q(26,100)


if __name__=="__main__":
    if not __debug__:
        raise SystemExit("enable assertions")
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode",choices=rules,nargs="?")
    parser.add_argument("counts",nargs="*",type=int,help="P rounds, T rounds, misses, faults")
    args=parser.parse_args()
    if args.mode is None:
        check()
    elif len(args.counts)!=4:
        parser.error("supply four counts")
    else:
        print("next, welfare floor, oracle floor",*read(args.mode,*args.counts))
