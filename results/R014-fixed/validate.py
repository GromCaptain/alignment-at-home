# SPDX-License-Identifier: Apache-2.0
"""Independent holdout check of one group. See evidence.md."""
from fractions import Fraction as F
import json
from math import isqrt,log,ceil
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
from marker import case,S
from transport import parse,solve,dot,read


def scores(data):
    read(data)
    laws,s = [[],[],[]],[[],[],[]]
    for z in data["strata"]:
        a,b = [list(map(parse,z[k])) for k in ("rows","cols")]
        h = parse(z["group"])
        c = [list(map(parse,row)) for row in z["gain"]]
        _,_,t,u,v = solve(a,b,h,c)
        laws[0].extend([h,sum(a)-h])
        laws[1].extend(a)
        laws[2].extend(b)
        s[0].extend([t,0])
        s[1].extend(-x for x in u)
        s[2].extend(-x for x in v)
    return laws,s


def factors(laws,s,stake):
    means = [dot(p,w) for p,w in zip(laws,s)]
    offset = [x-sum(means)/3 for x in means]
    assert sum(offset)==0
    f = [[1+stake*(x-b) for x in row] for row,b in zip(s,offset)]
    if stake<0 or min(map(min,f))<=0:
        raise ValueError("use a smaller nonnegative stake")
    return f


def test(data,counts,stake,alpha=F(".05")):
    laws,s = scores(data)
    f = factors(laws,s,stake)
    if (len(counts)!=3 or len(set(map(sum,counts)))!=1
            or any(len(a)!=len(b) for a,b in zip(counts,f))
            or any(type(n)!=int or n<0 for row in counts for n in row)
            or not 0<alpha<1):
        raise ValueError("need equal totals and complete nonnegative integer counts")
    num = den = 1
    for row,w in zip(counts,f):
        for n,x in zip(row,w):
            num *= x.numerator**n
            den *= x.denominator**n
    return num*alpha.numerator>=den*alpha.denominator,log(num)-log(den)


def upper_root(x):
    scale = 10**15
    return F(isqrt(int(x*scale**2))+1,scale)


def product(values):
    out = F(1)
    for x in values:
        out *= x
    return out


def plan(data):
    laws,s = scores(data)
    best = None
    for i in range(1,201):
        stake = F(i,100)
        try:
            f = factors(laws,s,stake)
        except ValueError:
            continue
        rho = product(dot(p,[upper_root(1/x) for x in row]) for p,row in zip(laws,f))
        if best is None or rho<best[0]:
            best = rho,stake
    rho,stake = best
    assert 0<rho<1
    # sqrt(20)*rho^n <= .05 if n*(1-rho)>=4.5, since exp(4.5)>20 sqrt(20).
    assert F("2.718")**9>8000
    n = ceil(F("4.5")/(1-rho))
    return stake,n


def demo():
    data = case(S,F(".8"))
    stake,n = plan(data)
    print("stake",stake,"sufficient triples",n)
    laws,_ = scores(data)
    counts = [[int(50000*x) for x in row] for row in laws]
    assert all([F(k,50000) for k in row]==p for row,p in zip(counts,laws))
    print("exact-frequency diagnostic",test(data,counts,stake))
    # No selected members and the least favorable possible other scores.
    null = [[0]*len(row) for row in counts]
    for row,w in zip(null,scores(data)[1]):
        row[w.index(min(w))] = 100
    assert not test(data,null,stake)[0]
    print("negative control passed")


if __name__=="__main__":
    if not __debug__:
        raise SystemExit("enable assertions")
    if len(sys.argv)==1:
        demo()
    elif len(sys.argv)==4:
        data,counts = [json.loads(Path(p).read_text(encoding="utf-8")) for p in sys.argv[1:3]]
        print("pass and approximate log product",test(data,counts,F(sys.argv[3])))
    else:
        raise SystemExit("usage: python -I validate.py [training.json counts.json stake]")
