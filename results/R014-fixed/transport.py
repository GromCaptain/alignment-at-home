# SPDX-License-Identifier: Apache-2.0
"""Exact partial matching and independently checkable group certificates."""
from fractions import Fraction as F
import json
from pathlib import Path
import sys


def solve(rows, cols, h, gain):
    """Minimize selected total gain. All entries should be integers or Fractions."""
    a,b = list(map(F,rows)),list(map(F,cols))
    h = F(h)
    c = [list(map(F,row)) for row in gain]
    n,m = len(a),len(b)
    mass = sum(a)
    if (not n or not m or min(a+b)<0 or sum(b)!=mass or not 0<=h<=mass
            or len(c)!=n or any(len(row)!=m for row in c)):
        raise ValueError("inconsistent table")
    # Send h directly. Route the remaining real rows to a dummy column,
    # and fill the remaining real columns from a dummy row.
    source,sink = n+m+2,n+m+3
    nodes = range(sink+1)
    cap,price = {},{}
    def arc(i,j,size,value):
        cap[i,j],cap[j,i] = size,F(0)
        price[i,j],price[j,i] = value,-value
    for i,x in enumerate(a+[mass-h]):
        arc(source,i,x,0)
    for j,y in enumerate(b+[mass-h]):
        arc(n+1+j,sink,y,0)
    for i in range(n+1):
        for j in range(m+1):
            if i<n or j<m:
                arc(i,n+1+j,2*mass+1,c[i][j] if i<n and j<m else 0)

    def shortest(all_nodes=False):
        dist = {i:0 for i in nodes} if all_nodes else {source:0}
        prev = {}
        for _ in nodes:
            changed = False
            for (i,j),room in cap.items():
                if room and i in dist:
                    value = dist[i]+price[i,j]
                    if j not in dist or value<dist[j]:
                        dist[j],prev[j],changed = value,i,True
            if not changed:
                return dist,prev
        raise ArithmeticError("negative residual cycle")

    left = 2*mass-h
    while left:
        _,prev = shortest()
        j,path = sink,[]
        while j!=source:
            path.append((prev[j],j))
            j = prev[j]
        size = min(cap[e] for e in path)
        for i,j in path:
            cap[i,j] -= size
            cap[j,i] += size
        left -= size
    d,_ = shortest(True)
    t = d[n]-d[n+1+m]
    u = [d[i]-d[n+1+m] for i in range(n)]
    v = [d[n]-d[n+1+j] for j in range(m)]
    x = [[cap[n+1+j,i] for j in range(m)] for i in range(n)]
    value = h*t-dot(a,u)-dot(b,v)
    check(a,b,h,c,value,x,t,u,v)
    return value,x,t,u,v


def dot(a,b):
    if len(a)!=len(b):
        raise ValueError("dimension mismatch")
    return sum(x*y for x,y in zip(a,b))


def check(a,b,h,c,value,x,t,u,v):
    """Primal feasibility, dual feasibility and equality suffice without trusting solve."""
    if (len(x)!=len(a) or any(len(row)!=len(b) for row in x)
            or any(z<0 for row in x for z in row)
            or sum(map(sum,x))!=h or any(sum(row)>r for row,r in zip(x,a))
            or any(sum(col)>r for col,r in zip(zip(*x),b))
            or min(u+v)<0 or any(t-ui-vj>c[i][j]
                                  for i,ui in enumerate(u) for j,vj in enumerate(v))
            or sum(dot(row,w) for row,w in zip(x,c))!=value
            or h*t-dot(a,u)-dot(b,v)!=value):
        raise ArithmeticError("invalid certificate")


def parse(x):
    if type(x) not in (str,int,F):
        raise ValueError("use integers or quoted fractions")
    return F(x)


def read(data):
    total = mass = population = F(0)
    certificates = []
    for z in data["strata"]:
        a,b = [list(map(parse,z[k])) for k in ("rows","cols")]
        h = parse(z["group"])
        c = [list(map(parse,row)) for row in z["gain"]]
        value,x,t,u,v = solve(a,b,h,c)
        total += value
        mass += h
        population += sum(a)
        certificates.append(dict(name=z["name"],value=value,selected=x,t=t,u=u,v=v))
    if population!=1 or mass<=0:
        raise ValueError("use population masses summing to one and a nonempty group")
    return dict(group_mass=mass,lower_mean=total/mass,certificates=certificates)


if __name__=="__main__":
    if len(sys.argv)!=2:
        raise SystemExit("usage: python -I transport.py case.json")
    print(json.dumps(read(json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))),
                     default=str,indent=2))
