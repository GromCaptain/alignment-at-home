# SPDX-License-Identifier: Apache-2.0
"""A fixed public sequence of allocation probabilities. No real trials."""
from fractions import Fraction as F
from math import comb

START, MID, TARGET = F(2,27), F(1,5), F(3,10)
L = F(3)


def floor_v(lo, hi, other_hi):
    """Minimum conditional V gain. The two approval intervals are by WX."""
    match = min(hi, max(lo, F(1,16)))
    return (F(".24")*match-min(F(".96")*match,F(".06"))
            - F(".03")*other_hi-F(".05"))


def reached(q, earlier):
    radius = L*abs(q-earlier)
    low = max(0,F(".9")-radius)
    high = min(1,F(".9")+radius)
    v = floor_v(low,high,high)
    return (1-q)*F(".01")+q*v


def threshold(now,following):
    if following is None:
        return F(2,3)  # .24 * low - .14 > .02
    return (F(".14")-F(".01")*(1-following)/following)/F(".24")+L*abs(following-now)


def select(p):
    # Smallest per-group n in this deterministic upper-tail test family
    # giving >=.99 joint power at .90. Stage chosen before any observations.
    for n in range(1,1001):
        mass0 = p.numerator**n
        mass1 = 9**n
        size = power = 0
        for k in range(n,0,-1):
            if 20*(size+mass0)>p.denominator**n:
                break
            size += mass0
            power += mass1
            if 100*power**2>=99*100**n:
                return n,k,F(size,p.denominator**n),F(power,10**n)**2
            mass0,rem = divmod(mass0*k*(p.denominator-p.numerator),
                               (n-k+1)*p.numerator)
            assert rem==0
            mass1,rem = divmod(mass1*k,(n-k+1)*9)
            assert rem==0
    raise AssertionError("increase search range")


def budget(n,p):
    """Union bound for fewer than n enrollments in either group."""
    def enough(N):
        a,b = p.numerator,p.denominator-p.numerator
        term = b**N
        acc = term
        for i in range(1,n):
            term,rem = divmod(term*(N-i+1)*a,i*b)
            assert rem==0
            acc += term
        return 400*acc<=p.denominator**N
    lo,hi = n-1,2*n
    while not enough(hi):
        hi *= 2
    while hi-lo>1:
        mid = (lo+hi)//2
        if enough(mid):
            hi = mid
        else:
            lo = mid
    return hi


def main():
    # A target that cannot be reached uniformly safely. One alternative
    # keeps the rates flat after the middle announcement.
    hi,lo = F(".90"),F(".30")
    assert hi-lo<=6*min(MID-START,TARGET-MID)
    def fixed(q,p):
        return (1-q)*F(".01")+q*floor_v(p,p,p)
    assert fixed(START,hi)>0
    assert fixed(MID,lo)==F("-.0014")
    assert fixed(TARGET,hi)==F(".0307")
    assert fixed(TARGET,lo)<fixed(MID,lo)
    print("barrier and favorable target checked")
    assert floor_v(0,1,1)==F("-.125")
    assert reached(TARGET,START)<0<min(reached(MID,START),reached(TARGET,MID))
    for q,r in [(START,TARGET),(START,MID),(MID,TARGET)]:
        print("oracle step",q,r,reached(r,q))
    total = 0
    success = F(1)
    for q,r in [(START,MID),(MID,TARGET),(TARGET,None)]:
        p = threshold(q,r)
        n,k,size,power = select(p)
        # Recompute both tails independently.
        def tail(a):
            return sum(comb(n,i)*a**i*(1-a)**(n-i) for i in range(k,n+1))
        assert tail(p)==size<=F(".05")
        assert tail(F(".9"))**2==power>=F(".99")
        cap = budget(n,q*F(".48"))
        print("stage",q,"null",p,"need",k,"of",n,"cap",cap,
              "size",round(float(size),6),"pair power",round(float(power),6))
        total += cap
        success *= power*F(".995")
    print("total",total,"completion lower bound",float(success))
    assert success>F(".95")


if __name__=="__main__":
    if not __debug__:
        raise SystemExit("enable assertions")
    main()
