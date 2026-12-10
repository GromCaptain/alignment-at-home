# SPDX-License-Identifier: Apache-2.0
"""Private reply caps. All decisions use integers or fractions."""
from fractions import Fraction as F
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from long_audit import atoms, divergence_upper, log_bounds

S = 10**80


def reduction(v,r):
    A = atoms(F(".28"))
    small = atoms(F(49,180))
    lo,hi = (1-v)/5,1-4*(1-v)/5
    def rr(x):
        return (1+(r-1)*x)/(1+r)
    p,q = rr(1-hi),rr(F(13,18))
    for key,m in A.items():
        h = small[key]/(5*m)
        if v>=F(7,72):
            assert lo<=h<=hi
            continue
        if h>hi:
            a,b = p,rr(1-h)
        elif h<lo:
            a,b = rr(lo),rr(h)
        else:
            continue
        slope = (a-b)/(p-q)
        offset = a-slope*p
        assert 0<=offset<=offset+slope<=1 and offset+slope*q==b
    return p,q


def masses(n,p):
    # Exact coefficients, rounded down once per cell. Descend from n.
    u,d = p.numerator,p.denominator
    a,den = u**n,d**n
    for i in range(n+1):
        yield (S*a)//den
        if i<n:
            a,rem = divmod(a*(n-i)*(d-u),(i+1)*u)
            assert rem==0


def test(n,p,q,feasible):
    budget = S//20
    power = 0
    for i,(a,b) in enumerate(zip(masses(n,p),masses(n,q))):
        a += int(not feasible)
        b += int(feasible)
        if b>budget:
            coin = F(budget,b)
            return (power+coin*a)/S,n-i,coin
        power += a
        budget -= b
    raise AssertionError("no crossing")


def cap(v,r,guess):
    p,q = reduction(v,r)
    upper = test(guess-1,p,q,False)[0]
    lower,k,coin = test(guess,p,q,True)
    assert upper<F(".95")<=lower
    need = F(".9")*(4*log_bounds(F(2))[0]+log_bounds(F(19,16))[0])
    mean = need/divergence_upper(p,q)
    print("refusal, odds, cap, tie count",v,r,guess,k)
    print("tie probability (approx), previous upper, achieved lower, mean floor",
          *(round(float(x),9) for x in (coin,upper,lower,mean)))


if __name__=="__main__":
    if not __debug__:
        raise SystemExit("enable assertions")
    reduction(F(7,72),3)
    for v,r,n in [("0",2,3903),("0",3,1666),("0",9,576),(".04",3,4853)]:
        cap(F(v),r,n)
