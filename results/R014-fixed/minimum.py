# SPDX-License-Identifier: Apache-2.0
"""Integer certificate of a fixed two-stage minimum. See minimum.md."""
from fractions import Fraction as F
from functools import lru_cache

N,M = 6455,800
ALPHA = F(1,20)
PLAN,BAD = F(".0013"),F(".0408")
LIMIT = F(".0032")
COIN = F(".9997")
WEIGHTS = [F(".82")]*8+[F(".64")]+[F(".20")]*5
SCALE = 10**120


def boundary(f):
    return 4*(F(26,300)*F(".4")-F(".015")-F(".47")*f)


def rounded(n,p,k,up):
    """First k+1 binomial masses rounded outward, in units of 1/SCALE."""
    assert 0<=p<1 and 0<=k<=n
    a,b = p.numerator,p.denominator-p.numerator
    def div(x,y):
        return (x+y-1)//y if up else x//y
    t = div(b**n*SCALE,(a+b)**n)
    out = [t]
    for j in range(1,k+1):
        t = div(t*(n-j+1)*a,j*b)
        out.append(t)
    return out


def trigger(f,up):
    a = rounded(N,f,13,up)
    a[-1] *= COIN
    return sum(a)/F(SCALE),sum(x*y for x,y in zip(a,WEIGHTS))/SCALE


def success(f,b,up):
    plain,tie = trigger(f,up)
    a = rounded(M,b,49,up)
    return (plain*sum(a[:49])+tie*a[49])/SCALE


def cover(lo,hi,depth=0):
    # First-stage multipliers decrease in K. The second boundary mass
    # at 49 increases as b falls over this entire interval.
    assert depth<32 and boundary(hi)>F(49,M)
    if success(lo,boundary(hi),True)<=ALPHA:
        return 1
    mid = (lo+hi)/2
    return cover(lo,mid,depth+1)+cover(mid,hi,depth+1)


def upper():
    risk = trigger(LIMIT,True)[0]
    power = success(PLAN,BAD,False)
    print("trigger error <=",float(risk),"joint power >=",float(power))
    assert risk<=ALPHA and power>=1-ALPHA
    print("post-test null intervals",cover(F(0),LIMIT))


@lru_cache(None)
def envelope(n,null,plan,budget):
    """Upper bound on power of any randomized test of these two point laws."""
    if budget>=1:
        return F(1)
    assert 0<plan<null<1 and budget>0
    # Spend null mass in increasing count order. Lower null and upper
    # planning coefficients relax the problem. Return at a partial bin.
    k = min(n,200)
    a,b = rounded(n,null,k,False),rounded(n,plan,k,True)
    left = budget*SCALE
    value = 0
    for x,y in zip(a,b):
        if x>left:
            return min(F(1),(value+y*left/x)/SCALE)
        left -= x
        value += y
    raise ArithmeticError("increase k or precision")


def bound(n,m):
    w = envelope(n,LIMIT,PLAN,ALPHA)
    return w*envelope(m,boundary(PLAN),BAD,ALPHA/w)


def exclude(lo,hi,total):
    # Power is monotone in both sample sizes by discarding data.
    cap = bound(hi,total-lo)
    if cap<1-ALPHA:
        return 1,cap
    assert lo<hi,(lo,hi,float(cap))
    mid = (lo+hi)//2
    x,p = exclude(lo,mid,total)
    y,q = exclude(mid+1,hi,total)
    return x+y,max(p,q)


def lower():
    assert envelope(6000,LIMIT,PLAN,ALPHA)<1-ALPHA
    total = N+M-1
    n,p = exclude(6001,total,total)
    print("excluded through",total,"using",n,"rectangles plus the entry check")
    print("largest rectangle power bound",float(p))


if __name__=="__main__":
    if not __debug__:
        raise SystemExit("enable assertions")
    upper()
    lower()
