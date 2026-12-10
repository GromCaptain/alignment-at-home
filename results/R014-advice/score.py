# SPDX-License-Identifier: Apache-2.0
"""Bounded audit scores. Optimize the scale with exact primal and dual checks."""
from fractions import Fraction as F
from itertools import product
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
from robust import maximize, D, C
from matching import loss, SIGNS

MODES = ("XS","XY","SY","XSY")
CELLS = tuple(product((0,1),repeat=3))
P = (("AB","A-"),)
Q = (("-","A-"),)
MIX = P+Q


def gains(plans,x_only=None):
    vals = []
    for i,(x,s,y) in enumerate(CELLS):
        world = [int(j==i) for j in range(8)]
        v = D-sum(loss(p,world,D,C) for p in plans)/len(plans)
        vals.append(v if x_only is None or x==x_only else F(0))
    return vals


def project(mode,cell):
    return "".join(str(cell["XSY".index(k)]) for k in mode)


def design(g,rho,modes=MODES):
    # j gets probability p_j. w_j(z) is probability times score in [0,p_j].
    keys = [(j,z) for j in modes for z in sorted({project(j,k) for k in CELLS})]
    cols = list(modes)+keys+["scale"]
    rows,tags = [],[]
    def add(tag,coef,b):
        rows.append(([coef.get(i,0) for i in cols],b))
        tags.append(tag)
    add("mass",{j:1 for j in modes},1)
    if "XSY" in modes:
        add("linked",{"XSY":1},rho)
    for j,z in keys:
        add((j,z),{(j,z):1,j:-1},0)
    for i in range(1,len(CELLS)):
        for sign in (-1,1):
            coef = {"scale":-sign*(g[i]-g[0])}
            for j in modes:
                for k,s in [(i,sign),(0,-sign)]:
                    key = (j,project(j,CELLS[k]))
                    coef[key] = coef.get(key,0)+s
            add((i,sign),coef,0)
    v,x,y = maximize(rows,[int(k=="scale") for k in cols])
    weights = dict(zip(cols,x))
    probs = {j:weights[j] for j in modes if weights[j]}
    score = {(j,z):weights[j,z]/probs[j] for j,z in keys if j in probs}
    intercepts = {sum(p*score[j,project(j,k)] for j,p in probs.items())-v*gi
                  for k,gi in zip(CELLS,g)}
    assert len(intercepts)==1 and sum(probs.values())<=1
    assert all(0<=a<=1 for a in score.values())
    assert probs.get("XSY",0)<=rho
    return v,intercepts.pop(),probs,score,{str(k):a for k,a in zip(tags,y) if a}


def main():
    for name,g in [("P",gains(P)),("Q",gains(Q)),("mix",gains(MIX)),
                   ("mix X=0",gains(MIX,0)),("mix X=1",gains(MIX,1))]:
        print(name,"gain",*g,"parity",sum(a*b for a,b in zip(g,SIGNS)))
        for rho in map(F,("0",".01",".1",".25",".5","1")):
            v,b,p,s,y = design(g,rho)
            print("linked cap",rho,"scale",v,"intercept",b,
                  "probabilities",{j:str(a) for j,a in p.items()})
            if rho==0 and v:
                print("scores",{str(k):str(a) for k,a in s.items()})
            if "--dual" in sys.argv:
                print("dual",{k:str(a) for k,a in y.items()})


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("enable assertions")
    main()
