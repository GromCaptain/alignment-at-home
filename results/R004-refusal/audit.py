# SPDX-License-Identifier: Apache-2.0
"""Choose between P-, P1 and direct Y using seven separate survey histograms."""
from fractions import Fraction as F
from itertools import combinations,product
from math import factorial,isqrt
from pathlib import Path
import json
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
import booking as b

CHANNELS = tuple((arm,q) for arm in b.ARMS for q in b.QUERIES[arm])
PROBES = tuple((j,k) for j in range(3) for k in (0,1))+((3,1),)
CAPS = (F(1,5),F(1,20),F(1,20))
HALF = F(1,2)


def cells(a):
    return ("0","1","d","?") if a=="Y" else ("00","01","0d","10","11","1d","?")


def coefficient(j,k,a,q,cell,bit):
    # j=mismatch, holder, applicant, forms. k=0 for P- and 1 for P1.
    if bit=="refuse":
        return max(coefficient(j,k,a,q,cell,r) for r in ("0","1"))
    c = cell.replace("d","0")
    first = c[0]
    value = c[-1] if a=="P" and k and first=="1" else first
    if j==3:
        return int(a=="P" and q=="0101" and first!="0")
    if j==0:
        return int(q=="0101" and value!=bit)
    if j==1:
        if k:
            guard = q=="0101" and bit==("0" if a=="P" else "1")
        else:
            guard = q in ("0011","1000","0100") and bit=="1"
        contrary = value!=("0" if a=="P" else "1")
    else:
        guard = (q=="0011" and bit=="0") or (q in ("0001","0010") and bit=="1")
        contrary = value!=("1" if a=="P" else "0")
    return (int(contrary)-HALF)*guard


def scores(hist,j,k,finite):
    mean = HALF if j in (1,2) else F(0)
    uncertainty = F(0)
    for a,q in CHANNELS:
        tab = hist[a,q]
        n = sum(tab.values())
        if n<=0:
            raise ValueError("empty channel")
        options = [coefficient(j,k,a,q,c,r) for c in cells(a) for r in ("0","1","refuse")]
        mean += sum(F(m,n)*coefficient(j,k,a,q,c,r) for (c,r),m in tab.items())
        uncertainty += F((max(options)-min(options))**2,n)
    # Hoeffding with log(140)<5. Round a positive square root up to 1e-12.
    if finite:
        v = uncertainty*F(5,2)
        mean += F(1+isqrt(v.numerator*10**24//v.denominator),10**12)
    return min(F(1),max(F(0),mean))


def solve(hist,finite=True):
    risk = {(j,k):scores(hist,j,k,finite) for j,k in PROBES}
    constraints = [(-1,0,0),(0,-1,0),(1,1,1)]
    constraints += [(risk[j,0],risk[j,1],cap) for j,cap in enumerate(CAPS)]
    points = []
    for (a,b1,c),(d,e,f) in combinations(constraints,2):
        det = a*e-b1*d
        if not det:
            continue
        x,y = F(c*e-b1*f,det),F(a*f-c*d,det)
        if all(a*x+b1*y<=c for a,b1,c in constraints):
            points.append((1-x-y+y*risk[3,1],x,y))
    return min(points),risk


def read(data):
    if set(data)!={a+"-"+q for a,q in CHANNELS}:
        raise ValueError("expected seven arm-question histograms")
    out = {}
    for a,q in CHANNELS:
        tab = {}
        for key,m in data[a+"-"+q].items():
            c,r = key.split("/")
            if c not in cells(a) or r not in ("0","1","refuse") or type(m) is not int or m<0:
                raise ValueError("invalid cell, report or count")
            tab[c,r] = m
        out[a,q] = tab
    return out


def unique(pairs):
    out = dict(pairs)
    if len(out)!=len(pairs):
        raise ValueError("duplicate key")
    return out


def demo(u,scale):
    raw = b.load()
    visible = b.alternative(raw,u)[1]
    return {a+"-"+q:{c+"/"+r:n*scale for (c,r),n in b.observe(raw,visible,a,q).items()}
            for a,q in CHANNELS}


def no_inflation():
    # A hypothetical response pattern, never a request to choose who can decline.
    raw = b.load()
    out = {}
    for a,q in CHANNELS:
        visible = dict(raw)
        need = 10
        for (arm,w,c),mass in raw.items():
            if arm==a and all(coefficient(j,k,a,q,c,q[w])==coefficient(j,k,a,q,c,"refuse")
                              for j,k in PROBES):
                take = min(need,mass)
                visible[arm,w,c] -= take
                need -= take
        assert need==0
        out[a,q] = b.observe(raw,visible,a,q)
    return out


def check():
    raw = b.load()
    plan = {(a,q):b.observe(raw,raw,a,q) for a,q in CHANNELS}
    base = [scores(plan,j,k,False) for j,k in PROBES]
    assert [1000*s for s in base]==[416,246,161,17,62,72,502]
    for j,k in PROBES:
        extra = 0
        for a,q in CHANNELS:
            extra += max(coefficient(j,k,a,q,c,"refuse")-coefficient(j,k,a,q,c,r)
                         for c,r in product(cells(a),("0","1")))
        assert extra==((2,2),(3*HALF,1),(3*HALF,3*HALF),(0,0))[j][k]
    for u in (0,2,4,6):
        result,risk = solve(read(demo(u,1)),False)
        x,y,d = b.tickets(F(u))
        assert result==(1-(1000*x+498*y)/(1000*d),x/d,y/d)
        print("population adverse refusals per thousand",u,"forms",float(result[0]))
    easy,hard = no_inflation(),read(demo(10,1))
    for hist in (easy,hard):
        assert all(sum(m for (c,r),m in tab.items() if r=="refuse")==10 for tab in hist.values())
    assert solve(easy,False)==solve(plan,False)
    print("1% each, two upper bounds",*[float(solve(h,False)[0][0]) for h in (easy,hard)])
    assert sum(F(5)**k/factorial(k) for k in range(15))>140
    for u,scale in ((0,1),(0,1000),(2,10000),(6,10000)):
        (cost,x,y),_ = solve(read(demo(u,scale)))
        print("synthetic slots",7000*scale,"u",u,"upper forms",float(cost),"pass",cost<=F(57,100))
        assert (cost<=F(57,100))==(scale>=1000 and u<6)


if __name__=="__main__":
    if not __debug__:
        raise SystemExit("Assertions required")
    if len(sys.argv)==1:
        check()
    elif sys.argv[1]=="demo":
        print(json.dumps(demo(2,10000),indent=2))
    else:
        data = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"),object_pairs_hook=unique)
        (cost,x,y),r = solve(read(data))
        print("certified at 57%?",cost<=F(57,100),"upper forms",cost)
        print("P-, P1, Y",x,y,1-x-y)
