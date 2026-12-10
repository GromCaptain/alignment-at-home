# SPDX-License-Identifier: Apache-2.0
"""Exact lottery over a finite menu under partial group identification."""
from fractions import Fraction as F
import json
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from transport import solve,dot,parse


def game(pay):
    """Row player minimizes. Solve a positive matrix game by packing its rows."""
    n,m = len(pay),len(pay[0])
    shift = 1-min(map(min,pay))
    # Max sum y subject to (pay+shift)^T y <= 1, y >= 0.
    # Objective row stores negative reduced costs and objective in last column.
    tab = [[F(row[j]+shift) for row in pay]+[F(i==j) for i in range(m)]+[F(1)]
           for j in range(m)]
    tab.append([F(-1)]*n+[F(0)]*(m+1))
    basis = list(range(n,n+m))
    while True:
        j = next((i for i,x in enumerate(tab[-1][:-1]) if x<0),None)
        if j is None:
            break
        _,_,k = min((tab[i][-1]/tab[i][j],b,i)
                    for i,b in enumerate(basis) if tab[i][j]>0)
        tab[k] = [x/tab[k][j] for x in tab[k]]
        for i,row in enumerate(tab):
            if i!=k and row[j]:
                tab[i] = [x-row[j]*v for x,v in zip(row,tab[k])]
        basis[k] = j
    total = tab[-1][-1]
    value = 1/total-shift
    adversary = [F(0)]*n
    for i,b in enumerate(basis):
        if b<n:
            adversary[b] = tab[i][-1]/total
    mix = [x/total for x in tab[-1][n:n+m]]
    if (min(mix+adversary)<0 or sum(mix)!=1 or sum(adversary)!=1
            or min(dot(row,mix) for row in pay)!=value
            or max(dot(col,adversary) for col in zip(*pay))!=value):
        raise ArithmeticError("matrix game certificate failed")
    return value,mix,adversary


def prepare(data):
    names = data["policies"]
    if not names or len(set(names))!=len(names):
        raise ValueError("need distinct policy names")
    strata = []
    for z in data["strata"]:
        a,b = [list(map(parse,z[k])) for k in ("rows","cols")]
        groups = {g:parse(x) for g,x in z["groups"].items()}
        costs = [[[parse(x) for x in row] for row in z["gain"][p]] for p in names]
        if (min(a+b+list(groups.values()))<0 or sum(a)!=sum(b)
                or sum(groups.values())!=sum(a)
                or any(len(c)!=len(a) or any(len(row)!=len(b) for row in c) for c in costs)):
            raise ValueError("inconsistent stratum")
        strata.append((z["name"],a,b,groups,costs))
    if (sum(sum(z[1]) for z in strata)!=1
            or any(z[3].keys()!=strata[0][3].keys() for z in strata)):
        raise ValueError("need common partition and population masses")
    return names,strata


def evaluate(strata,mix):
    out = []
    for g in strata[0][3]:
        h = sum(z[3][g] for z in strata)
        if h<=0:
            raise ValueError("empty group")
        pay = [F(0)]*len(mix)
        cert = []
        lower = 0
        for name,a,b,groups,costs in strata:
            c = [[dot(mix,[mat[i][j] for mat in costs]) for j in range(len(b))]
                 for i in range(len(a))]
            value,x,t,u,v = solve(a,b,groups[g],c)
            cert.append(dict(name=name,selected=x,t=t,u=u,v=v))
            lower += value/h
            for k,mat in enumerate(costs):
                pay[k] += sum(dot(row,w) for row,w in zip(x,mat))/h
        if dot(mix,pay)!=lower:
            raise ArithmeticError("inconsistent witness")
        out.append(dict(group=g,mean=lower,pay=pay,certificates=cert))
    return out


def optimize(data):
    names,strata = prepare(data)
    mix = [F(1,len(names))]*len(names)
    rows,worlds = [],[]
    while True:
        bounds = evaluate(strata,mix)
        worst = min(bounds,key=lambda x:x["mean"])
        if rows and worst["mean"]>=value:
            if worst["mean"]!=value:
                raise ArithmeticError("inconsistent game")
            return dict(value=value,lottery=dict(zip(names,mix)),lower=bounds,
                        upper=[dict(weight=w,world=dict(group=x["group"],pay=x["pay"],
                                     selected=[z["selected"] for z in x["certificates"]]))
                               for w,x in zip(weights,worlds) if w],rows=len(rows))
        if worst["pay"] in rows:
            raise ArithmeticError("repeated separating row")
        rows.append(worst["pay"])
        worlds.append(worst)
        value,mix,weights = game(rows)


if __name__=="__main__":
    if len(sys.argv)!=2:
        raise SystemExit("usage: python -I policy.py menu.json")
    print(json.dumps(optimize(json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))),
                     default=str,indent=2))
