# SPDX-License-Identifier: Apache-2.0
"""A checkable certificate with 1,000 explicit potential paths per endpoint."""
from collections import Counter
from fractions import Fraction as F
from itertools import product
import json
from pathlib import Path

ARMS = "NPY"
LABELS = ("00","01","10","11")
ASK = ("","0","1","01")
FILE = Path(__file__).with_name("case.json")
MOVES = (("N",0,2,"00","11"),("P",0,1,"00","11"),("Y",0,1,"0","1"))
# Each query is a subset of the four W values. It returns one membership bit.
QUERIES = {"N":("0011",),"P":("0101","1000","0001"),"Y":("0101","0100","0010")}


def load():
    groups = json.loads(FILE.read_text(encoding="utf-8"))
    assert [sum(g["N"].values()) for g in groups]==[200,300,300,200]
    assert all(len({sum(g[a].values()) for a in ARMS})==1 for g in groups)
    return {(a,w,c):v for w,g in enumerate(groups) for a in ARMS for c,v in g[a].items()}


def alternative(raw,u):
    if type(u) is not int or u<0 or u%2:
        raise ValueError("use an even count for the integer witness")
    left,right = Counter(raw),Counter(raw)
    for a,i,j,c,d in MOVES:
        for w,old,new in ((i,c,d),(j,d,c)):
            left[a,w,old] -= u//2
            right[a,w,old] -= u//2
            right[a,w,new] += u//2
    assert min(left.values())>=0 and min(right.values())>=0
    return +right,+left


def observe(raw,visible,a,query):
    hist = Counter()
    for (arm,w,c),mass in raw.items():
        if arm!=a:
            continue
        v = visible.get((a,w,c),0)
        assert 0<=v<=mass
        hist[c,query[w]] += v
        hist[c,"refuse"] += mass-v
    return +hist


def implement(c,ask):
    return c[int(c[0] in ask)]


def rows_for_state(n,p,y):
    # Three rows per state, columns N-, N0, N1, N01, P-, P0, P1, P01.
    out = [(implement(c,q),c[0] not in q) for c in (n,p) for q in ASK]
    return ([int(d!=y) for d,_ in out],
            [int(d=="1" and n[0]==y=="0") for d,_ in out],
            [int(skip) for _,skip in out])


def build(raw,goal):
    total = [0]*8
    seen = Counter()
    for w,(_,b) in enumerate(LABELS):
        paths = []
        for a in ARMS:
            records = []
            for (arm,k,c),count in sorted(raw.items()):
                if a!=arm or w!=k:
                    continue
                actual = c.replace("d","0")
                if c=="?":
                    if goal==0:
                        actual = str(1-int(b))*(1 if a=="Y" else 2)
                    elif goal==1:
                        actual = {"N":"00","P":"11","Y":"0"}[a]
                    else:
                        actual = {"N":"11","P":"11","Y":"1"}[a]
                records.extend([(actual,c)]*count)
            if goal==0:
                # The rare Y opposite b meets a P record agreeing with b on both stages.
                if a=="P":
                    records.sort(key=lambda t:t[0]!=b+b)
                if a=="Y":
                    records.sort(key=lambda t:t[0]==b)
            if goal==1:
                records.sort(key=lambda t:t[0],reverse=(a=="P"))
            paths.append(records)
        for triple in zip(*paths,strict=True):
            for a,(actual,c) in zip(ARMS,triple,strict=True):
                assert c=="?" or actual==c.replace("d","0")
                seen[a,w,c] += 1
            r = rows_for_state(*(v for v,c in triple))[goal]
            total = [x+y for x,y in zip(total,r,strict=True)]
    assert seen==Counter(raw)
    return total


def endpoint(u):
    raw = load()
    alt,visible = alternative(raw,u)
    for arm in ARMS:
        # Even all four labels (the identity query) give the same visible records.
        for q in [LABELS,*map(lambda bits:tuple(map(str,bits)),product(range(2),repeat=4))]:
            h = observe(raw,visible,arm,q)
            assert h==observe(alt,visible,arm,q)
            assert sum(n for (_,r),n in h.items() if r=="refuse")==u
    rows = [build(alt,j) for j in range(3)]
    print("u",u,"per thousand")
    for name,row in zip(("E","H","S"),rows,strict=True):
        print(name,*row)
    return rows


def tickets(u):
    return 8900-100*u,11400+200*u,32534+241*u+u*u


def gap(u):
    return 587580-104030*u-430*u*u


def polynomial_checks(left,right,u):
    # Endpoint distributions mix linearly. All tested expressions have degree <= 3.
    e,h,s = [[a+(b-a)*u/6 for a,b in zip(l,r,strict=True)]
             for l,r in zip(left,right,strict=True)]
    assert e[4]==416+2*u and e[6]==246+2*u
    assert h[4]==161+3*u/2 and h[6]==17+u
    assert s[4]==1000 and s[6]==498
    x,y,d = tickets(u)
    assert e[6]*h[4]-e[4]*h[6]==d
    pe = s[6]*h[4]-s[4]*h[6]
    ph = s[4]*e[6]-s[6]*e[4]
    assert x*e[4]+y*e[6]==200*d and x*h[4]+y*h[6]==50*d
    assert x*s[4]+y*s[6]-430*d==gap(u)
    slack = [pe*a+ph*b-d*c for a,b,c in zip(e,h,s,strict=True)]
    assert slack[4]==slack[6]==0
    return [d,pe,ph,x,y,d-x-y,50*d-(62+3*u/2)*x-(72+3*u/2)*y,
            *(z for j,z in enumerate(slack) if j not in (4,6))]


def certificate():
    left,right = endpoint(0),endpoint(6)
    # Interpolate degree <= 3 in the Bernstein basis on [0,6].
    vals = [polynomial_checks(left,right,F(u)) for u in (0,2,4,6)]
    for a,b,c,d in zip(*vals,strict=True):
        l = 27*b-8*a-d
        r = 27*c-a-8*d
        assert min(a,(2*l-r)/18,(2*r-l)/18,d)>0
    assert gap(F("5.52213395"))>0>gap(F("5.52213396"))
    for u in map(F,(0,1,3,5,6)):
        x,y,d = tickets(u)
        print("u",u,"P-, P1, Y",x/d,y/d,1-(x+y)/d,
              "forms",float(1-(1000*x+498*y)/(1000*d)))


if __name__=="__main__":
    if not __debug__:
        raise SystemExit("Assertions required")
    certificate()
