# SPDX-License-Identifier: Apache-2.0
"""Exact rational rule and certificates for fast.md. Standard library only."""
from argparse import ArgumentParser
from fractions import Fraction as Q
from itertools import product
from math import floor
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from reserve import exp_bounds, rules

if not __debug__:
    raise SystemExit("Run without -O to enable the certificate checks.")

B, F = Q(".0408"), Q(".0013")*2/3  # whole-date probabilities
# Each row is i, x, y, tau, s, k, alpha, beta, Kx, Ky, delta, D, c, e.
rows = {
    "stable": [
        "38/1125 1/3 11/12 .875 .96 1.8 .026 .020 "
        ".3448405 1.6199093 .0044335 .0490131 3.6496588 3.9120231",
        "59/1500 .5 1.41 .354 .358 1.08 .024 .030 "
        ".1947991 .6914287 .0000634 .0104606 3.7297015 3.5065579",
    ],
    "pooled": [
        "29/4500 .08 137/300 1.577 1.62 1.7 .038 .033 "
        ".134858 1.2735492 .0003652 .0170529 3.2701692 3.4112478",
        "59/3000 .25 .705 .557 .562 1.04 .012 .017 "
        ".1499512 .4987077 .0000401 .0074471 4.4228487 4.0745420",
    ],
}


class Reading:
    def __init__(self, row):
        (i,x,y,t,s,k,alpha,beta,Kx,Ky,delta,D,c,e) = map(Q,row.split())
        assert min(x,y,t,s,k,alpha,beta,Kx,Ky)>0
        low = lambda z: exp_bounds(z)[0]
        high = lambda z: exp_bounds(z)[1]
        for cost, K in ((x,Kx),(y,Ky)):
            assert low(K)*(1-t*cost)>=1
        assert high(s/t-1-delta)<=s/t
        assert low(c)*alpha>=1 and low(e)*beta>=1
        assert 1+B*(high(k*Kx)-1)+F*(high(k*Ky)-1)<=low(D)
        self.alpha, self.beta = alpha,beta
        self.i, self.x, self.y = i,x,y
        self.plan = i-x*B-y*F
        self.g, self.C = i-(delta+D/k)/s,(c+e/k)/s
        assert self.plan>=self.g>0
        self.slope = i-delta/s
        self.first, self.second, self.fixed = Kx/s,Ky/s,c/s

    def value(self,n,X,Y):
        return self.slope*n-self.first*X-self.second*Y-self.fixed


def setup(mode):
    a,b = map(Reading,rows[mode])
    assert a.alpha+b.alpha==a.beta+b.beta==Q(".05")
    p,d,_,_,_,h,i,x,y = rules[mode]
    assert (b.i,b.x,b.y)==(i,x,3*y/2)
    return p,d,h,a,b


def read(mode,m,n,X,Y):
    if min(m,n,X,Y)<0 or X+Y>n:
        raise ValueError("impossible counts")
    p,d,h,a,b = setup(mode)
    funds = m*p+max(-n*d,a.value(n,X,Y))
    comparison = min(b.value(n,X,Y),b.plan*n)-h*m
    return "T" if funds>d else "P", funds, comparison


def progress(mode):
    p,d,h,a,b = setup(mode)
    m = 1+floor((d+d*a.C/(d+a.g))/p)
    n = 1+floor((b.C+h*m)/b.g)
    assert (m,m+n)=={"stable":(631,3160),"pooled":(701,6665)}[mode]
    assert b.g*n-b.C>h*m
    assert read(mode,0,0,0,0)[0]=="P"
    print(mode,"P cap",m,"comparison from",m+n)
    print("g,C for welfare and comparison",a.g,a.C,b.g,b.C)


def prices():
    a = setup("stable")[-2]
    b = setup("pooled")[-2]
    w, r, theta = Q(1,300)+Q(1,18), Q(".04"), Q(5,6)
    assert a.i==Q(".8")*w-r/3
    assert b.i==Q(".012")-theta*r/6
    for U,E,M,R in product((0,1),repeat=4):
        N,D = U*(1-E),U*max(M,R)
        L = U*((-Q(".05")+E*(Q(".25")-M))+2*(Q(".03")-R*Q(".25")))/3
        assert L>=w*U-a.x*N/6-a.y*D/3-Q(R,6)
        assert max(0,Q(".03")-L)<=(
            Q(".03")*(1-U)+b.x*N/3+2*b.y*D/3+theta*R/6)


def obstruction():
    # Independent clean histories can hide k adverse T laws.
    for mode,k,q,limit in [("stable",10,Q(".255"),225),
                           ("pooled",17,Q(".159"),254)]:
        p,d,*_ = setup(mode)
        f = 3*q/2
        assert Q(".04")<=f<=Q(".4")
        assert Q(".95")*(1-q)**k>Q(".05")
        # T loss on all faults and ordinary gain on clean admitted cases.
        bad = -Q(74,300)*f-Q(".04")/6
        good = Q(26,300)
        if mode=="stable":
            credit = 2*(bad+good*(Q(".4")-f))
            assert limit*p+k*credit-d<=0
        else:
            for m in range(limit+1):
                # Take all P returns, all earlier T faults and exclusions,
                # and the last T. Fill to half with P successes then clean T.
                need = Q(m+k+1,2)-m*Q(".04")-k*(f+Q(".1"))-1
                first = min(need,m*Q(".96"))
                assert 0<=first<=need<=first+k*(Q(".9")-f)
                total = (-Q(".22")*Q(".04")*m+k*bad
                         -Q(74,300)*Q(".9")-Q(".04")/6
                         +Q(".03")*first+good*(need-first))
                assert total<=0
        print(mode,"necessary P cap at least",limit+1)


if __name__=="__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("mode",nargs="?",choices=rows)
    parser.add_argument("counts",nargs="*",type=int,help="P dates, T dates, misses, faults")
    args = parser.parse_args()
    if args.mode is None:
        prices()
        obstruction()
        for mode in rows:
            progress(mode)
    elif len(args.counts)!=4:
        parser.error("supply four counts")
    else:
        print("next, welfare floor, comparison floor",*read(args.mode,*args.counts))
