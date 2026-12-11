# SPDX-License-Identifier: Apache-2.0
"""Exact minimax allocation and a least favorable prior for sealed inspections."""
from fractions import Fraction as F
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
import finite as ft


def game(risk):
    # Max sum(x) subject to (1+risk)^T x <= 1, plus slack variables.
    m,n = len(risk),len(risk[0])
    rows = [[1+F(risk[i][j]) for i in range(m)]+[F(j==k) for k in range(n)]+[F(1)]
            for j in range(n)]
    obj = [F(-1)]*m+[F(0)]*(n+1)
    basis = list(range(m,m+n))
    while True:
        k = next((k for k in range(m+n) if obj[k]<0),None)
        if k is None:
            break
        _,_,j = min((row[-1]/row[k],basis[j],j) for j,row in enumerate(rows) if row[k]>0)
        p = rows[j] = [v/rows[j][k] for v in rows[j]]
        for i,row in enumerate(rows):
            if i!=j and row[k]:
                rows[i] = [v-row[k]*w for v,w in zip(row,p)]
        obj = [v-obj[k]*w for v,w in zip(obj,p)]
        basis[j] = k
    size = obj[-1]
    x = [F(0)]*m
    for i,k in enumerate(basis):
        if k<m:
            x[k] = rows[i][-1]/size
    y = [v/size for v in obj[m:m+n]]
    value = 1/size-1
    assert min(x+y)>=0 and sum(x)==sum(y)==1
    assert max(sum(x[i]*risk[i][j] for i in range(m)) for j in range(n))==value
    assert min(sum(y[j]*risk[i][j] for j in range(n)) for i in range(m))==value
    return value,x,y


def mixed(sizes,caps,L,k,f):
    hs,ds,table = ft.matrix(sizes,caps,L,k,f)
    v,x,y = game(table)
    return v,[(d,s) for d,s in zip(ds,x) if s],[(h,s) for h,s in zip(hs,y) if s]


def small():
    assert game([[0,1],[1,0]])[0]==F(1,2)
    assert game([[1,1],[0,0]])[0]==0
    best = None
    for n in range(2,7):
        for m in range(1,5):
            for c in (2,3,4):
                for L in range(2,min(n+m*c,8)+1):
                    for k in range(2,min(n+m,5)+1):
                        for f in (0,1):
                            v,x,y = mixed((n,m),(1,c),L,k,f)
                            fixed = ft.simple((n,m),(1,c),L,k,f)[0]
                            if fixed>0 and 0<v<fixed:
                                score = fixed-v
                                if best is None or score>best[0]:
                                    best = (score,(n,m,c,L,k,f),fixed,v,x,y)
    print("largest absolute finite reduction on grid",best)


def main():
    for k in (22,23,24):
        v,x,y = mixed((90,10),(1,11),15,k,0)
        print("draws",k,"worst risk",float(v),"support",x,"prior",y)
    small()


if __name__=="__main__":
    if not __debug__:
        raise SystemExit("Assertions required")
    main()
