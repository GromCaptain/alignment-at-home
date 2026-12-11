# SPDX-License-Identifier: Apache-2.0
"""Two ways to withhold evidence: a whole block or an individual occupied place."""
from fractions import Fraction as F
from itertools import combinations,product
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
from design import TYPES,N,G,M,g


def intersections(lines):
    for (a,b,c),(d,e,f) in combinations(lines,2):
        det = a*e-b*d
        if det:
            x,y = F(c*e-b*f,det),F(a*f-c*d,det)
            if x>=0 and y>=0:
                yield x,y


def hidden(types,p,R,K):
    assert all(0<q<=1 for q in p) and R>=0 and K>=0
    lines = [(1,0,0),(0,1,0)]
    for (m,c),q in zip(types,p,strict=True):
        lines.extend(((1,0,c/q),(0,1,1/q),(1,-c,0)))
    def score(x,y):
        return R*x+K*y+sum(m*q*c*max(0,1/q-x/c,1/q-y)
                            for (m,c),q in zip(types,p))
    return min((score(x,y),x,y) for x,y in intersections(lines))


def tiny():
    # Independently enumerate feasible hidden selected masses on a two-class grid.
    # Enumerate maximal vertices of the full 4D primal by rational elimination.
    def solve(eq):
        a = [[F(x) for x in row] for row in eq]
        for j in range(4):
            i = next((i for i in range(j,4) if a[i][j]),None)
            if i is None:
                return None
            a[j],a[i] = a[i],a[j]
            a[j] = [v/a[j][j] for v in a[j]]
            for i in range(4):
                if i!=j:
                    a[i] = [x-a[i][j]*y for x,y in zip(a[i],a[j])]
        return [r[-1] for r in a]
    count = 0
    for p in ((F(1,3),F(2,3)),(F(1,2),F(1,2)),(F(1),F(1,5))):
        for R,K in ((1,1),(F(1,2),4),(2,0),(0,4),(1,20)):
            types = ((3,2),(4,5))
            eq = [[-int(i==j) for j in range(4)]+[0] for i in range(4)]
            eq += [[F(1,2),0,F(1,5),0,R],[0,1,0,1,K],
                   [1,1,0,0,6*p[0]],[0,0,1,1,20*p[1]]]
            vals = []
            for rows in combinations(eq,4):
                v = solve(rows)
                if v and all(sum(x*y for x,y in zip(r[:4],v))<=r[-1] for r in eq):
                    vals.append((v[0]+v[1])/p[0]+(v[2]+v[3])/p[1])
            assert max(vals)==hidden(types,p,R,K)[0]
            count += 1
    print("independent primal / dual optima",count)


def main():
    for name,p in (("uniform",(F(1,10),F(1,10))),("capacity",(F(1,20),F(11,20))),
                   ("joint",(F(1,12),F(1,4)))):
        U,x,y = hidden(TYPES,p,4,44)
        assert U=={ "uniform":880,"capacity":960,"joint":704}[name]
        move = F(N,200)/g
        rate = (F(N,40)+move+U)/(F(N,4)+move+U)
        print(name,"max hidden",U,"dual prices",x,y,"paired rate",rate,float(rate))
        assert (M*(move+U)<=G*N)==(name=="joint")
    # Grid check around the closed-form minimizer. Values near zero sampling
    # are included; finite capacity caps affect the active dual constraints.
    for j in range(1,400):
        x = F(j,3600)
        assert hidden(TYPES,(x,1-9*x),4,44)[0]>=704
    tiny()


if __name__=="__main__":
    if not __debug__:
        raise SystemExit("Assertions required")
    main()
