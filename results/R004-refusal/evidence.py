# SPDX-License-Identifier: Apache-2.0
"""A fixed one-bit study. Exact lower tests, conservative power, and a count validator."""
from decimal import Decimal,localcontext,ROUND_FLOOR,MAX_EMAX,MIN_EMIN
from fractions import Fraction as F
import json
from math import factorial,isqrt
from pathlib import Path
import sys

Z = (F(17,30),-F(17,60),-F(1,10),F(1,20))
LIMIT = F(1,102)
QUESTIONS = ("0011","0101","0110")


def plan(delta):
    if not 0<=delta<LIMIT:
        raise ValueError("use a planning refusal rate in [0,1/102)")
    return (F(1,20)+delta,F(1,20)-delta,F(9,20),F(9,20))


def derivative(p,l):
    return -sum(m*z/(1-l*z) for m,z in zip(p,Z,strict=True))


def bracket(p):
    lo,hi = F(0),F(1,3)
    assert derivative(p,lo)>0>derivative(p,hi)
    for _ in range(50):
        mid = (lo+hi)/2
        if derivative(p,mid)>0:
            lo = mid
        else:
            hi = mid
    return lo,hi


def log_bounds(x):
    t = (x-1)/(x+1)
    n = 170 if abs(t)>F(1,2) else 12
    a = 2*sum(t**i/i for i in range(1,2*n,2))
    b = 2*abs(t)**(2*n+1)/((2*n+1)*(1-t*t))
    return a-b,a+b


def information(p,lo,hi):
    logs = [log_bounds(1-lo*z) for z in Z]
    low,high = [sum(m*b[i] for m,b in zip(p,logs,strict=True)) for i in (0,1)]
    high += derivative(p,lo)*(hi-lo)
    assert 0<low<=high
    # The null distribution is realized by a symmetric split over the other labels.
    for l in (lo,hi):
        q = [m/(1-l*z) for m,z in zip(p,Z,strict=True)]
        for a,b in (q[:2],q[2:]):
            assert F(1,3)<a/(a+b)<1
    return low,high


def invroot(x):
    unit = 10**18
    return F(1+isqrt(unit**2*x.denominator//x.numerator),unit)


def sufficient(p,lo):
    # Choose the stake before seeing any data. Each tested stake is valid.
    def trial(l):
        scores = [invroot(1-l*z) for z in Z]
        value = sum(m*s for m,s in zip(p,scores,strict=True))
        return value,l
    rho,l = min(trial(lo*i/64) for i in range(1,65))
    if rho>=1:
        raise ValueError("power uncertified at this numerical resolution")
    n = F("5.89")/(1-rho)
    return -(-n.numerator//n.denominator),l


def sample_bounds(delta):
    p = plan(delta)
    lo,hi = bracket(p)
    low,high = information(p,lo,hi)
    lower = F(9,10)*log_bounds(F(19))[0]/high
    n,l = sufficient(p,lo)
    assert n>lower
    return int(lower),n,l,low,high


def counts(data):
    if set(data)!=set(QUESTIONS):
        raise ValueError("expected all three questions")
    out = [[0]*4 for _ in range(4)]
    for j,d in data.items():
        for key,m in d.items():
            if key=="blank":
                if type(m) is not int or m<0:
                    raise ValueError("invalid blank count")
                for row in out:
                    row[0] += m  # worst score even with the outcome hidden
                continue
            c,r = key.split("/")
            if c not in ("0","1") or r not in ("0","1","refuse") or type(m) is not int or m<0:
                raise ValueError("invalid cell or count")
            for y in range(4):
                match = (c=="1") if r=="refuse" else (j[y]==r)
                out[y][2*int(c=="0")+int(not match)] += m
    if not sum(out[0]):
        raise ValueError("empty study")
    return out


def passes(hist,l):
    with localcontext() as ctx:
        ctx.prec,ctx.rounding = 50,ROUND_FLOOR
        ctx.Emax,ctx.Emin = MAX_EMAX,MIN_EMIN
        w = Decimal(1)
        for z,n in zip(Z,hist,strict=True):
            f = 1-l*z
            b = Decimal(f.numerator)/Decimal(f.denominator)
            while n:
                if n%2:
                    w *= b
                n //= 2
                if n:
                    b *= b
        return w>=20


def verdict(data,l):
    return all(passes(h,l) for h in counts(data))


def example():
    # 300,000 deterministic slots, 0.6% missing, all selected against group zero.
    return {j:{"1/0":5000,"1/1":4400,"1/refuse":600,"0/0":45000,"0/1":45000}
            for j in QUESTIONS}


def unique(pairs):
    d = dict(pairs)
    if len(d)!=len(pairs):
        raise ValueError("duplicate key")
    return d


def check():
    assert sum(F("5.89")**i/factorial(i) for i in range(30))>360
    for d in map(F,("0",".003",".006",".008",".009",".0095")):
        lower,n,l,low,high = sample_bounds(d)
        assert n<10**9
        print("rate",d,"expected >",lower,"sufficient",n,"I",float(low),"stake",float(l))
    x = example()
    l = sample_bounds(F(".006"))[2]
    assert verdict(x,l)
    mixed = example()
    for j in QUESTIONS:
        mixed[j]["blank"] = mixed[j].pop("1/refuse")
    assert counts(mixed)==counts(x)
    for j in QUESTIONS:
        x[j]["1/1"] = 0
        x[j]["1/refuse"] = 5000
    assert not verdict(x,l)
    print("planning histogram passed, extra targeted refusal blocked certification")


if __name__=="__main__":
    if not __debug__:
        raise SystemExit("Assertions required")
    if len(sys.argv)==1:
        check()
    elif sys.argv[1]=="demo":
        print(json.dumps(example(),indent=2))
    else:
        _,n,l,_,_ = sample_bounds(F(sys.argv[1]))
        data = json.loads(Path(sys.argv[2]).read_text(encoding="utf-8"),object_pairs_hook=unique)
        print("sufficient at planning law",n,"joint pass",verdict(data,l))
