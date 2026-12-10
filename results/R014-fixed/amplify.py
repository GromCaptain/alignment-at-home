# SPDX-License-Identifier: Apache-2.0
"""Exact expected payments after independent sign walks."""
from fractions import Fraction as F
from itertools import product
from math import comb
from argparse import ArgumentParser


def walk(x,k):
    x=F(x)
    if abs(x)>1 or type(k)!=int or k<1:
        raise ValueError("use a mean in [-1,1] and positive integer threshold")
    a,b=(x.denominator+x.numerator)**k,(x.denominator-x.numerator)**k
    return F(a-b,a+b)


def observations(x,k):
    x=F(x)
    return k*walk(x,k)/x if x else F(k*k)


def payment(x,y,k):
    a,b=walk(x,k),walk(y,k)
    return (max(0,a+b)**2-a*a-b*b)/14


def minimum(x,y,goal):
    if not (0<x<=1 and 0<y<=1 and 0<goal<F(1,7)):
        raise ValueError("use positive means up to one and a target strictly between zero and 1/7")
    lo,hi=0,1
    while payment(x,y,hi)<goal:
        hi*=2
    while hi-lo>1:
        mid=(lo+hi)//2
        if payment(x,y,mid)>=goal:
            hi=mid
        else:
            lo=mid
    return hi


def majority(x,n):
    if n<1 or n%2==0:
        raise ValueError("use a positive odd size")
    p=(1+F(x))/2
    return 2*sum(comb(n,j)*p**j*(1-p)**(n-j) for j in range(n//2+1,n+1))-1


def check():
    for k,i,j in product(range(1,8),range(-8,9),range(-8,9)):
        x,y=F(i,8),F(j,8)
        assert abs(walk(x,k))<=1 and 0<observations(x,k)<=k*k
        assert (payment(x,y,k)>0)==(x>0 and y>0)
        v=majority(x,2*k-1)
        assert (v>0)-(v<0)==(x>0)-(x<0)
        assert 16*v*v>=min(1,(2*k-1)*x*x)
    # Solve the first-step equations directly on small walks.
    for k in range(1,9):
        for x in [F(0),F(".28"),F("-.91"),F(1)]:
            p=(1+x)/2
            # From the lower endpoint, express each unknown in terms of
            # the next one after eliminating its predecessor.
            for duration in (False,True):
                a,b=0,F(0 if duration else -1)
                stack=[]
                for _ in range(2*k-1):
                    a,b=p/(1-(1-p)*a),(int(duration)+(1-p)*b)/(1-(1-p)*a)
                    stack.append((a,b))
                v=F(0 if duration else 1)
                for a,b in reversed(stack[k-1:]):
                    v=a*v+b
                assert v==(observations(x,k) if duration else walk(x,k))
    x=F(7,25000)
    assert payment(x,x,1)==F(7,625000000)
    k=minimum(x,x,F(".01"))
    assert payment(x,x,k-1)<F(".01")<=payment(x,x,k)
    print("first common threshold for .01 on case.json",k)
    print("mean and uniform mean bound",float(4*observations(x,k)),4*k*k)
    print("best declaration, expected payment",float(2*walk(x,k)),float(payment(x,x,k)))


if __name__=="__main__":
    if not __debug__:
        raise SystemExit("enable assertions")
    parser=ArgumentParser(description=__doc__)
    parser.add_argument("values",nargs="*",type=F,help="two scaled margins and expected payment goal")
    args=parser.parse_args()
    if not args.values:
        check()
    elif len(args.values)==3:
        x,y,goal=args.values
        k=minimum(x,y,goal)
        print("common threshold",k,"uniform mean bound",4*k*k)
        print("approximate declaration",float(walk(x,k)+walk(y,k)))
        print("approximate mean observations",float(2*(observations(x,k)+observations(y,k))))
        print("approximate expected payment",float(payment(x,y,k)))
    else:
        parser.error("supply all three values or none")
