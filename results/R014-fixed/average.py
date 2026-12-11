# SPDX-License-Identifier: Apache-2.0
"""Mean-cost tradeoff. Replay with python -I -B average.py."""

from fractions import Fraction as F
from functools import lru_cache
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
from adaptive import P, B, LIMIT, ALPHA, POWER, boundary


S = 10**30


def cursor(p,q,threshold,n):
    """First count below the likelihood threshold at each sample length.

    The formal count can exceed the length while a low threshold is
    unreachable. Prove all comparisons strict by directed integer rounding.
    """
    a = (1-p)/(1-q)
    step = (p/q)/a
    assert 0<step<1<a
    lo = hi = S
    k = 0
    cutoff = threshold*S
    for i in range(n+1):
        while lo>cutoff:
            lo = lo*step.numerator//step.denominator
            hi = -((-hi*step.numerator)//step.denominator)
            k += 1
        assert hi<cutoff
        if i:
            yield k
        lo = lo*a.numerator//a.denominator
        hi = -((-hi*a.numerator)//a.denominator)


def bands(p,q,low,n):
    return list(zip(cursor(p,q,F(19),n),cursor(p,q,low,n)))


def evaluate(cuts,p,up):
    """Mass of passing and expected number read, including truncation."""
    a,d = p.numerator,p.denominator-p.numerator
    offset = p.denominator-1 if up else 0
    active = [S]
    first = passed = work = 0
    for lo,hi in cuts:
        work += sum(active)
        nxt = [(d*x+a*y+offset)//p.denominator
               for x,y in zip(active+[0],[0]+active)]
        assert first<=lo<=hi
        passed += sum(nxt[:lo-first])
        active = nxt[lo-first:hi-first]
        first = lo
    # Unresolved mass at the end never passes.
    return F(passed,S),F(work,S)


def design():
    pre = bands(P,LIMIT,F(".07075"),25000)
    post = bands(B,F(".0762"),F(".0001"),3500)

    @lru_cache(None)
    def enter(f):
        return evaluate(pre,f,True)[0]

    @lru_cache(None)
    def finish(f):
        return evaluate(post,boundary(f),True)[0]

    def cover(lo,hi,depth=0):
        assert depth<32
        risk = enter(lo)*finish(hi)
        if risk<=ALPHA:
            return 1,risk
        mid = (lo+hi)/2
        n,a = cover(lo,mid,depth+1)
        m,b = cover(mid,hi,depth+1)
        return n+m,max(a,b)

    assert enter(LIMIT)<=ALPHA
    n,risk = cover(F(0),LIMIT)
    print("trigger upper",float(enter(LIMIT)),"post upper",float(risk),"intervals",n)
    power = work = 0
    for up in (False,True):
        t,a = evaluate(pre,P,up)
        u,b = evaluate(post,B,up)
        power,work = t*u,a+t*b
        print("upper" if up else "lower","power",float(power),"pre mean",float(a),
              "post mean",float(t*b),"total",float(work))
        assert power>POWER and work<3897


def near_log(x):
    """Log enclosure on [1,2], odd-power expansion with geometric tail."""
    assert 1<=x<=2
    t = (x-1)/(x+1)
    n = 20
    a = 2*sum(t**(2*i+1)/(2*i+1) for i in range(n))
    return a,a+2*t**(2*n+1)/((2*n+1)*(1-t*t))


def log_bounds(x):
    assert x>0
    if x<1:
        a,b = log_bounds(1/x)
        return -b,-a
    i = 0
    while x>2:
        x /= 2
        i += 1
    a,b = near_log(x)
    c,d = near_log(F(2))
    return a+i*c,b+i*d


def kl(p,q,upper):
    return p*log_bounds(p/q)[upper]+(1-p)*log_bounds((1-p)/(1-q))[upper]


def lower():
    i = kl(P,LIMIT,True)
    j = kl(B,boundary(P),True)
    t = F(".9517")
    unconditional = kl(POWER,ALPHA,False)
    a = kl(t,ALPHA,False)/i+unconditional/j
    b = unconditional/i+t*kl(POWER/t,ALPHA/t,False)/j
    print("mean lower bounds in the two cases",float(a),float(b))
    assert min(a,b)>F("3889.24")
    assert F(3897)/F("3889.24")<F("1.002")


if __name__=="__main__":
    if not __debug__:
        raise SystemExit("enable assertions")
    lower()
    design()
