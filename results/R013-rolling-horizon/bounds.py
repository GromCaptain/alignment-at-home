# SPDX-License-Identifier: Apache-2.0
"""R013. Exact certificates for the finite rolling game. Python 3.10+."""
from fractions import Fraction as Q
from math import ceil
from random import Random


def choices(w, d, c):
    """(one-based check, consumed length, probability). One check per draw."""
    assert isinstance(c, Q) and 0 < c <= Q(1, w) and d >= 0
    if d*c>1:
        raise ValueError("early probabilities exceed one")
    early = [(i, i+w-1, c) for i in range(1, d+1)]
    # At t>d with no visible early check, the visible history has
    # unconditional mass 1-c*max(0,t-w). Allocate c times this mass.
    tail = [(t, d+w, c*(1-c*max(0,t-w))) for t in range(d+1, d+w+1)]
    spare = 1-sum(p for _,_,p in early+tail)
    if spare < 0:
        raise ValueError("infeasible strip width")
    i, length, p = tail[-1]
    tail[-1] = (i, length, p+spare)
    return [branch for branch in early+tail if branch[2]>0]


def sample(n, k, w, d, c, rng):
    """One block, including all unused suffix slots implicitly. No boundary signals."""
    assert 0 < k*w <= n and w >= 1
    choices(w,d,c)
    m, start, plan = n-k*w, 0, []
    for _ in range(k):
        ticket = rng.randrange(c.denominator**2)
        for i,length,p in choices(w,min(m,d),c):
            mass = p*c.denominator**2
            assert mass.denominator == 1
            ticket -= mass.numerator
            if ticket < 0:
                plan.append(start+i)
                start += length
                m -= length-w
                break
        else:
            raise AssertionError("probabilities did not sum to one")
    assert start+m == n and len(set(plan)) == k and 1 <= min(plan) <= max(plan) <= n
    return tuple(plan)


def bad(m,k,d,c):
    """Probability that an uncovered suffix remains after k draws."""
    assert m >= 0 and k >= 0 and 0 < c and d >= 0 and d*c <= 1
    a,b = c.numerator,c.denominator
    row = [0]+[1]*m
    for _ in range(k):
        new = [0]
        window = 0
        for j in range(1,m+1):
            window += row[j]
            if j>d:
                window -= row[j-d]
            new.append(a*window+(b-d*a)*row[max(0,j-d)])
        row = new
    return Q(row[m],b**k)


def polynomial(m,k,d,c):
    """Separate integer convolution. Discard degrees >= m after each product."""
    a,b = c.numerator,c.denominator
    base = [a]*d+[b-d*a]
    def mul(p,q):
        r = [0]*min(m,len(p)+len(q)-1)
        for i,x in enumerate(p):
            for j in range(min(len(q),len(r)-i)):
                r[i+j] += x*q[j]
        return r
    row, power = [1], k
    while power:
        if power%2:
            row = mul(row,base)
        base = mul(base,base)
        power //= 2
    return Q(sum(row),b**k)


def dual(n,k,w,c,scale=10**160,keep=False):
    """Return guaranteed one-block loss and optionally the integer weight rows.

    Column t-1 is decision t. For s=k add one scale unit at the last
    decision to row k-1. The certificate checks every local inequality.
    """
    assert n>k*w and k>=1 and w>=1 and 0<c<=1
    a,b = c.numerator,c.denominator
    top = [(scale*a)//b]*(n-w)+[0]*w
    normalizer = scale+sum(top)
    nxt = top.copy()
    nxt[-1] += scale
    rows = [nxt] if keep else None
    for s in reversed(range(k)):
        row = [0]*n
        tail = 0
        for i in reversed(range(n-w)):
            tail += nxt[i+w]-row[i+w]
            row[i] = top[i] if s==k-1 else min(nxt[i],a*tail//b)
        # Recompute all delayed suffix sums in a separate forward pass.
        future = sum(nxt[w:])-sum(row[w:])
        for i,v in enumerate(row):
            if not (0 <= v <= nxt[i] and b*v <= a*future):
                raise ArithmeticError("invalid weight certificate")
            if i+w<n:
                future -= nxt[i+w]-row[i+w]
        assert future==0
        if keep:
            rows.append(row)
        nxt = row
    loss = c*sum(nxt)/normalizer
    return loss, (list(reversed(rows)) if keep else None), normalizer


def upper(n=5000,k=100,w=49):
    # At most this many horizons can have value >= .018, including ties.
    high = Q(k,n)
    count = 0
    for v in (195,190,186,184,182,181,180):
        low = Q(v,10000)
        delta,_,_ = dual(n,k,w,low)
        assert delta>0 and high>low
        # While the NEXT value is >= low we cannot assume a loss of delta
        # merely from monotonicity. The same randomized rule has gain
        # nondecreasing in the outside option, so delta holds on this band.
        count += 1+(high-low)//delta
        print("band",low,high,"loss at least",int(delta*10**130),"units of 1e-130")
        high = low
    return count


def regular(e):
    """Directed bounds on (1-e/50)^9999 / 50."""
    scale = 10**25
    def power(up):
        div = lambda z:(z+scale-1 if up else z)//scale
        q = (1-e/50)*scale
        x = ceil(q) if up else q//1
        z,j = scale,9999
        while j:
            if j%2:
                z = div(z*x)
            x = div(x*x)
            j //= 2
        return Q(z,50*scale)
    return power(False),power(True)


def main():
    if not __debug__:
        raise RuntimeError("enable assertions")
    target = Q(18,1000)
    rng = Random(20261209)
    for d,c in [(7,Q(18019,10**6)),(2,Q(1962,10**5))]:
        for h in range(d+1):
            choices(49,h,c)
        p = bad(100,100,d,c)
        assert p==polynomial(100,100,d,c)
        for _ in range(10):
            sample(5000,100,49,d,c,rng)
        print("strip",d,"target coverage",c,"bad suffix probability",float(p))
        if d==7:
            lower = (1-target/c)//p
            assert c*(1-lower*p)>=target
            assert lower>217*10**107
            print("last horizon certified by this union bound",lower)
        else:
            lo = c*(1-100*p)
            print("100-block safety between",int(lo*10**16),"and",int(c*10**16),"units of 1e-16")
            left,right = 0,10**12
            while right-left>1:
                mid = (left+right)//2
                if regular(Q(mid,10**12))[0]>c:
                    left = mid
                else:
                    right = mid
            assert regular(Q(left,10**12))[0]>c and regular(Q(right,10**12))[1]<lo
            print("iid crossover bracket over 1e12",left,right)
            a,b = regular(Q(38,100000))
            assert Q(183803,10**7)<a<=b<lo
    limit = upper()
    assert 1000*limit < 8650*10**115
    print("upper bound on number of qualifying horizons",limit)
    print("completed")


if __name__ == "__main__":
    main()
