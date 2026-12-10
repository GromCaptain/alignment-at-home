# SPDX-License-Identifier: Apache-2.0
"""Exact tests and a four-inspection payment for correlated evaluation."""
from fractions import Fraction as F
from itertools import product
from math import factorial

A=F(6,25)
B=F(1,2)
ALPHA=F(1,20)
SHIFT=F(1,100)
TAIL=F(1,10000)
N=200000
PLAN=[(A,F(".98")),(-A,F(".02"))]


def adverse():
    # Normalized support -3, 0, 99/97. Match mean .96 and second moment 1.
    z=F(99,97)
    neg=(1-F(".96")*z)/(3*(3+z))
    pos=(F(".96")+3*neg)/z
    return [(-3*A,neg),(F(0),1-pos-neg),(z*A,pos)]


def score(xpowers,ypowers):
    # p(z) = 1/2 - 3z/4 + z^3/4 + (z^2-1)^2/2
    _,x,x2,x3,x4=xpowers
    _,y,y2=ypowers[:3]
    return ALPHA-TAIL-(1-F(3,4)*x-x2+x3/4+x4/2)-(1-2*y+y2)


def products(values):
    out=[F(1)]
    for v in values:
        out.append(out[-1]*v)
    return out


def pay(records):
    """Four independent uniform indices with replacement in a sealed file."""
    if len(records)!=4 or any(len(row)!=2 or max(map(abs,row))>1 for row in records):
        raise ValueError("use four bounded pairs")
    x,y=zip(*records)
    return score(products([(F(u)-SHIFT)/A for u in x]),
                 products([(F(u)-SHIFT)/B for u in y]))/300


def moments(mu,scale):
    # Raw moments of the empirical mean of shifted, scaled iid signs.
    def one(j):
        return sum((1+s*mu)/2*((s-SHIFT)/scale)**j for s in (-1,1))
    # Enumerate equality patterns of at most four indices.
    def extend(sizes,remaining):
        if not remaining:
            weight=F(1)
            for i,size in enumerate(sizes):
                weight*=F(N-i,N**size)*one(size)
            return weight
        return (extend(sizes+[1],remaining-1)+
                sum(extend(sizes[:i]+[v+1]+sizes[i+1:],remaining-1)
                    for i,v in enumerate(sizes)))
    return [extend([],j) for j in range(5)]


def hidden():
    # The symmetric mixture needs only a(1-a), including for irrational a.
    for j in range(50,101):
        p=F(j,100)
        t=(1-p)/2
        fail=2*(1-p)
        assert 0<=t<=F(1,4)
        law=(1-fail+fail*t,fail*(F(1,2)-t),fail*(F(1,2)-t),fail*t)
        assert law==(p*p,p*(1-p),p*(1-p),(1-p)**2)
        assert (fail<ALPHA)==(p>F(".975"))


def check():
    hidden()
    alt=adverse()
    assert all(0<=p<=1 and abs(x)<=1 for x,p in alt)
    for j in range(4):
        assert sum(p*x**j for x,p in PLAN)==sum(p*x**j for x,p in alt)
    assert sum(p for x,p in alt if x<=0)>ALPHA
    assert sum(p for x,p in PLAN if x<=0)<ALPHA
    # Hoeffding charge 2 exp(-10) is below the rational penalty.
    assert N*SHIFT**2/2==10 and sum(F(10**j,factorial(j)) for j in range(32))>2/TAIL
    # The realized payment is multi-affine, so vertices suffice.
    extreme=max(abs(pay(rows)) for rows in product(list(product((-1,1),repeat=2)),repeat=4))
    assert extreme<1
    # Independent comparison of the moment routine against first two moments.
    for mu in (A,-A,B):
        s=moments(mu,A)
        assert s[0]==1 and s[1]==(mu-SHIFT)/A
        assert s[2]-s[1]**2==(1-mu**2)/(N*A*A)
    value=sum(p*score(moments(x,A),moments(B,B)) for x,p in PLAN)/300
    assert value>F('.000082')
    print("adverse masses",alt)
    print("failure",float(1-alt[-1][1]),"largest absolute payment",float(extreme))
    print("expected payment",float(value))


if __name__=="__main__":
    if not __debug__:
        raise SystemExit("enable assertions")
    check()
