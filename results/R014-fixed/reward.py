# SPDX-License-Identifier: Apache-2.0
"""A bounded reward with random length. Exact kernel checks, no live data."""
from fractions import Fraction as F
from math import comb
from random import Random


def declaration(t,a,b):
    if not 0<=t<=2 or any(abs(z)>1 for z in (*a,*b)):
        raise ValueError("outside score domain")
    x,y=a
    u,v=b
    return (t*(x+y+u+v)-t*t-x*u-y*v)/F(14)


def tie(n,k):
    """Unbiased for (1-x*x)^n given head count k in 4n signed draws."""
    if abs(k-2*n)>n:
        return F(0)
    return F(4**n*comb(2*n,k-n),comb(4*n,k))


def central(i):
    return F(comb(2*i,i),4**i)


def tail(i):
    return central(i-1)/(2*i)


def term(draw):
    """Return n, coordinate (-1 for neither), and coefficient.
    draw(d) supplies an independent uniform integer from 0 through d-1.
    A zero coefficient ends immediately. No unobserved shortcuts required.
    """
    k=0
    while draw(4)==0:
        k+=1
    if draw(3*(k+1)*(k+2))>=4:
        return 0,-1,F(0)
    r=2**k
    m=r*r
    if draw(2)==0:
        coord=draw(2)
        twice=draw(2)
        n=m+draw(m)+(m+draw(m) if twice else 0)
        return n,coord,F(8*r*(1-2*twice),512)
    # Negative square-root term. Below 8m expand one smoothing factor.
    if draw(2)==0:
        shift=draw(2)
        start=draw(2)
        j=m+draw(m) if shift else 0
        u=draw(4*r)
        i=u*u+draw(2*u+1)
        n=j+(1+start)*m+i
        if n>=8*m:
            return 0,-1,F(0)
        sign=-(1-2*shift)*(1-2*start)
        return n,-1,F(16*r*sign*4*r*(2*u+1),512*m)*central(i)
    # Above the cut, keep the difference before sampling its index.
    h=0
    while draw(8)==0:
        h+=1
    base=8*m*4**h
    n=base+draw(3*base)
    j,l=m+draw(m),m+draw(m)
    inv=F(8**(h+1)*3*base,7)
    return n,-1,4*r*inv*(tail(n-j)-tail(n-j-l))/512


def settle(ticket,heads):
    n,coord,w=ticket
    if not w:
        return F(0)
    if n<1 or coord not in (-1,0,1) or len(heads)!=2 or any(not 0<=k<=4*n for k in heads):
        raise ValueError("invalid ticket or counts")
    for k in heads:
        w*=tie(n,k)
    if coord!=-1:
        w*=F(heads[coord]-2*n,n)
    assert abs(w)<=1
    return w


def check():
    for n in range(1,11):
        for x in map(F,("-1","-.6","0",".3","1")):
            z=(1+x)/2
            s=t=0
            for k in range(4*n+1):
                a=tie(n,k)
                b=a*(k-2*n)/n
                assert a<=2 and b*b<=4/F(n)
                p=comb(4*n,k)*z**k*(1-z)**(4*n-k)
                s+=p*a
                t+=p*b
            assert s==(1-x*x)**n and t==x*s
    # Compare the two expansions of the square-root coefficients.
    def raw(n):
        return 0 if n<0 else -tail(n) if n else 1
    for m in (1,4,16):
        for n in range(12*m):
            f=lambda i: central(i) if i>=0 else 0
            b=lambda i: (f(i-m)-f(i-2*m))/m if i>=m else F(0)
            js=range(m,2*m)
            lhs=b(n)-sum(b(n-j) for j in js)/m
            rhs=sum(raw(n-j)-raw(n-j-l) for j in js for l in js)/m**2
            assert lhs==rhs
    # Exhaustively average the declaration payment on a correlated pair
    # of coordinates, independent across records.
    for p in (F(".2"),F(".5"),F(".9")):
        data=[((1,-1),p),((0,1),1-p)]
        x,y=p,1-2*p
        t=max(0,x+y)
        value=sum(u*v*declaration(t,a,b) for a,u in data for b,v in data)
        assert 14*value==t*t-x*x-y*y
        assert (value>0)==(x>0 and y>0)
    rng=Random(27)
    for _ in range(1000):
        ticket=term(rng.randrange)
        n=ticket[0]
        settle(ticket,[2*n,2*n])
    print("declaration, smoothed coefficients, signed estimators and ticket controls passed")


if __name__=="__main__":
    if not __debug__:
        raise SystemExit("enable assertions")
    check()
