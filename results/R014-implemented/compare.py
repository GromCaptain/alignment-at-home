# SPDX-License-Identifier: Apache-2.0
"""Four observable tests for the predeclared portfolio. Fictional planning law."""
from fractions import Fraction as F
from collections import defaultdict
from itertools import product
from math import ceil, log, lcm
from random import Random


def law(rare=False):
    """Only observed events. Routes C and defer need no outcome for these tests."""
    rows = {}
    ordinary = F(1,81) if rare else F(1,2)
    verified = F(1) if rare else F(3,10)
    for w in (0, 1):
        for y, back in product((0, 1), repeat=2):
            rows[w,"P",y,back] = (1-ordinary)/2*F(94 if y==w else 6,100)*F(4 if back else 96,100)
        for x in (0, 1):
            m = ordinary/2*F(96 if x==w else 4,100)
            if not rare:
                rows[w,"other",x,None] = m*(1-verified)
            for act in (0,1):
                rows[w,"V",x,act] = m*verified*F(9 if act else 1,10)
    assert sum(rows.values())==1
    return rows


def scores(row,rare=False):
    w,route,bit,outcome = row
    vx = [F(0),F(0)]
    px = [F(0),F(0)]
    # Include the known constant .03 in both arms of the overall P score.
    direct = F(".03")
    ordinary = F(1,81) if rare else F(1,2)
    verified = F(1) if rare else F(3,10)
    if route=="P":
        y,back = bit,outcome
        vx[w] -= int(y!=w)/(1-ordinary)
        px = [-F(back,4)/(1-ordinary)]*2
        direct -= F(back,4)/(1-ordinary)
    else:
        x = bit
        px[x] += F(".03")/ordinary
        vx[x] -= F(".05")/ordinary
        if route=="V":
            act = outcome
            vx[x] += act*(F(1,4)-int(x!=w))/(ordinary*verified)
    return (direct, sum(vx)-direct, *(F(".3")*v+F(".7")*p for v,p in zip(vx,px)))


def log_bound(r, numerator, denominator):
    """Least n with r**n <= numerator/denominator, exact final comparisons."""
    assert 0<r<1
    goal = F(numerator,denominator)
    # Locate using logs. Verify powers with integers to avoid Fraction reductions.
    n = ceil(log(float(goal))/log(float(r)))
    def passes(m):
        return r.numerator**m*denominator <= r.denominator**m*numerator
    assert passes(n) and not passes(n-1)
    return n


def replay(rows, stakes, horizon, fair=False):
    rng = Random(1402)
    den = lcm(*(p.denominator for p in rows.values()))
    draws = [z for z,p in rows.items() for _ in range(int(p*den))]
    assert len(draws)==den
    scale = lcm(*[(1+l*s).denominator for z in rows for l,s in zip(stakes,scores(z))])
    factor = {z:[int(scale*(1+l*s)) for l,s in zip(stakes,scores(z))] for z in rows}
    balance = [1]*4
    threshold = 20
    first = [None]*4
    for n in range(1,horizon+1):
        z = rng.choice(draws)
        if fair and z[1]=="P":
            z = (z[0],"P",rng.randrange(2),z[3])
        threshold *= scale
        for i,k in enumerate(factor[z]):
            balance[i] *= k
            if first[i] is None and balance[i]>=threshold:
                first[i] = n
        if all(first):
            break
    print("fair reference" if fair else "planning law",first)
    return all(first)


def main(rare):
    rows = law(rare)
    observed = {z:scores(z,rare) for z in rows}
    stakes = tuple(map(F,("1.86",".005",".022",".022") if rare else (".9",".046",".22",".22")))
    means = tuple(map(F,(".02",".059",".01535",".01535")))
    horizon = 0
    for j,(stake,target) in enumerate(zip(stakes,means)):
        dist = defaultdict(F)
        for z,m in rows.items():
            dist[observed[z][j]] += m
        mean = sum(s*p for s,p in dist.items())
        assert mean==target and 1+stake*min(dist)>0
        reciprocal = sum(p/(1+stake*s) for s,p in dist.items())
        print(j,"mean",mean,"minimum",min(dist),"stake",stake,
              "reciprocal",float(reciprocal))
        assert reciprocal<1
        n = log_bound(reciprocal,1,1600)
        print("sufficient n for this test",n)
        horizon = max(horizon,n)
    if not rare:
        assert replay(rows,stakes,horizon)
        assert not replay(rows,stakes,horizon,fair=True)


if __name__=="__main__":
    if not __debug__:
        raise SystemExit("enable assertions")
    main(False)
    main(True)
