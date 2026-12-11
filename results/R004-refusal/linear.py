# SPDX-License-Identifier: Apache-2.0
"""Exact simplex from R014-advice/robust.py at a0d7b04, Codex via GromCaptain."""
from fractions import Fraction as F


def dot(a, b):
    return sum(x*y for x,y in zip(a,b,strict=True))


def unit(n, i):
    return tuple(F(i == j) for j in range(n))


def maximize(rows, obj):
    """Max obj.x for x>=0 and A.x<=b with b>=0. Bland pivots, slack basis."""
    n,k = len(obj),len(rows)
    a = [list(map(F, (*r,*unit(k,i),b))) for i,(r,b) in enumerate(rows)]
    if any(r[-1]<0 for r in a):
        raise ValueError("origin must be feasible")
    z = [-F(v) for v in obj]+[F(0)]*(k+1)
    basis = list(range(n,n+k))
    while True:
        j = next((j for j,v in enumerate(z[:-1]) if v<0),None)
        if j is None:
            break
        choices = [(r[-1]/r[j],basis[i],i) for i,r in enumerate(a) if r[j]>0]
        if not choices:
            raise ValueError("unbounded")
        i = min(choices)[2]
        basis[i] = j
        a[i] = [v/a[i][j] for v in a[i]]
        for r in [*a,z]:
            if r is not a[i] and r[j]:
                coeff = r[j]
                for h,v in enumerate(a[i]):
                    if v:
                        r[h] -= coeff*v
    x = [F(0)]*(n+k)
    for j,r in zip(basis,a):
        x[j] = r[-1]
    x,y = x[:n],z[n:-1]
    # Weak duality gives global optimality independently of the pivot path.
    assert min(x+y)>=0 and all(dot(r,x)<=b for r,b in rows)
    assert all(sum(yi*r[j] for yi,(r,_) in zip(y,rows))>=v for j,v in enumerate(obj))
    assert dot(obj,x)==z[-1]==dot(y,[b for _,b in rows])
    return z[-1],x,y
