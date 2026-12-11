# SPDX-License-Identifier: Apache-2.0
"""Outward-rounded certificate of the adaptive assignment cap. No dependencies."""

from fractions import Fraction as F
from math import comb


P, B = F(".0013"), F(".0408")
LIMIT, ALPHA, POWER = F(".0032"), F(".05"), F(".95")
CAP = 6732


def boundary(f):
    return 4 * (F(26, 300)*F(".4") - F(".015") - F(".47")*f)


# Index k. Switch at pre length n with k ones, if still sampling.
# Certify for at most j ones among the remaining CAP-n post records.
RULE = [(3877,168), (4065,157), (4270,145), (4458,134), (4663,122),
        (4852,111), (5057,99), (5276,86), (5453,76), (5677,63),
        (5881,51), (6085,39), (6293,27), (6569,11)]


def div(a, b, up):
    return -((-a)//b) if up else a//b


def terms():
    rows = []
    for k,(n,j) in enumerate(RULE):
        assert k<=n<CAP and 0<=j<CAP-n
        assert not k or RULE[k-1][0]<n
        count = comb(n,k)-sum(c*comb(n-t,k-i) for i,t,_,c in rows)
        assert count>0
        rows.append((k,n,j,count))
    return rows


# The upper (constructive) certificate uses extra digits to cover scaling of
# tiny masses by binomial coefficients. Each function returns an integer
# lower or upper bound in units of 1/S.
S = 10**170


def raised(p, n, up):
    assert 0<=p<=1 and n>=0
    a = div(S*p.numerator,p.denominator,up)
    v = S
    while n:
        if n&1:
            v = div(v*a,S,up)
        a = div(a*a,S,up)
        n //= 2
    return v


def prefix(k,n,c,f,up):
    return div(c*raised(f,k,up)*raised(1-f,n-k,up),S,up)


def tail(m,j,b,up):
    """Binomial lower tail, rounded in the requested direction."""
    assert 0<b<1
    a,d = b.numerator,b.denominator-b.numerator
    term = total = raised(1-b,m,up)
    for i in range(1,j+1):
        term = div(term*(m-i+1)*a,i*d,up)
        total += term
    return total


def cover(rows,lo,hi,depth=0):
    """Uniform post-error proof over f, including both endpoints."""
    assert depth<36
    total = 0
    for k,n,j,c in rows:
        peak = min(hi,max(lo,F(k,n)))
        total += prefix(k,n,c,peak,True)*tail(CAP-n,j,boundary(hi),True)
    if total<=ALPHA*S*S:
        return 1, total
    mid = (lo+hi)/2
    a,u = cover(rows,lo,mid,depth+1)
    b,v = cover(rows,mid,hi,depth+1)
    return a+b,max(u,v)


def work_bounds(rows,up):
    """Planning means with immediate logical stopping on both sides."""
    ones = len(rows)*S
    post = 0
    for k,n,j,c in rows:
        # With prob prefix, the pre count is k instead of len(rows).
        ones -= (len(rows)-k)*prefix(k,n,c,P,not up)
        # Post count is j+1 unless m-j zeros occur first, with i<=j ones.
        zeros = CAP-n-j
        mass = raised(1-B,zeros,not up)
        stopped = (j+1)*S
        for i in range(j+1):
            stopped -= (j+1-i)*mass
            mass = div(mass*(zeros+i)*B.numerator,(i+1)*B.denominator,not up)
        assert stopped>0
        post += stopped*prefix(k,n,c,P,up)
    return F(ones,S)/P,F(post,S*S)/B


def attainable():
    rows = terms()
    trial = F(sum(prefix(k,n,c,LIMIT,True) for k,n,j,c in rows),S)
    power = F(sum(prefix(k,n,c,P,False)*tail(CAP-n,j,B,False)
                  for k,n,j,c in rows),S*S)
    assert trial<ALPHA and power>POWER
    count,post = cover(rows,F(0),LIMIT)
    print("trigger upper",float(trial),"power lower",float(power))
    print("post upper",float(F(post,S*S)),"over",count,"intervals")
    low,high = work_bounds(rows,False),work_bounds(rows,True)
    for a,b in zip(low,high):
        assert 0<=b-a<F(1,10**9)
    assert sum(high)<=CAP
    print("planning means pre, post, total",*map(float,low),float(sum(low)))


def odds(p,q):
    return p*(1-q)/(q*(1-p))


def floor_scaled(p,scale):
    return p.numerator*scale//p.denominator


def row_update(prev,p,up):
    """Bernoulli convolution of cumulative masses with outward rounding."""
    a,d = p.numerator,p.denominator-p.numerator
    offset = p.denominator-1 if up else 0
    return [(d*x+a*y+offset)//p.denominator for x,y in zip(prev,[0]+prev)]


def impossible():
    """Bound even arbitrary randomized stopping rules with CAP-1 records.

    All values are normalized by the planning likelihood of the pre history.
    No restriction to the displayed constructive thresholds enters this part.
    """
    N = CAP-1
    f = F(".00195")
    b = boundary(f)
    lam,mu = F("1.022"),F(".080")
    scale = 10**24
    kmax,jmax = 15,400
    r,t = (1-LIMIT)/(1-P),(1-f)/(1-P)
    z = (1-b)/(1-B)
    u,v = odds(LIMIT,P),odds(f,P)
    # At k>=kmax even certain certification cannot pay the entry price.
    assert r<1<u and lam*r**N*u**kmax>1
    # At post counts j>=jmax even the smallest weighted alternative
    # likelihood ratio exceeds one. Omitting these counts is exact.
    assert 0<z<t<1<v and odds(b,B)>1 and mu*z**N*odds(b,B)**jmax>1
    # a0 and h0 bound the two weighted pre likelihood ratios below at k=0.
    a0 = floor_scaled(lam*r**N,scale)
    h0 = floor_scaled(mu*t**N,scale)
    current = [0]*(kmax+1)
    # At remaining post length m=0 every nonnegative cutoff accepts.
    good = bad = [scale]*jmax
    for m in range(N+1):
        if m:
            good = row_update(good,B,True)
            bad = row_update(bad,b,False)
        a,h = a0,h0
        for k in range(min(kmax,N-m+1)):
            # Ascending k preserves both continuations until read.
            value = 0 if not m else div(
                (P.denominator-P.numerator)*current[k]+P.numerator*current[k+1],
                P.denominator,True)
            if scale-a>value:
                # Immediate switch, inspect every potential post bit and
                # maximize over all count cutoffs. Abandonment gives zero.
                best = max(scale*g-h*y for g,y in zip(good,bad))
                value = max(value,div(best,scale,True)-a)
            current[k] = value
            a = a*u.numerator//u.denominator
            h = h*v.numerator//v.denominator
        a0 = a0*r.denominator//r.numerator
        h0 = h0*t.denominator//t.numerator
    upper = ALPHA*(lam+mu)+F(current[0],scale)
    print("arbitrary-policy power upper through",N,upper,float(upper))
    assert upper<POWER


if __name__=="__main__":
    if not __debug__:
        raise SystemExit("enable assertions")
    attainable()
    impossible()
    print("minimum adaptive cap",CAP)
