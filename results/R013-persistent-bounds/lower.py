# SPDX-License-Identifier: Apache-2.0
"""Quiet groups and individually randomized decisions during immediate disclosure."""
from fractions import Fraction as F
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'R013-release-runs'))
from adapt import law,pack,WIDTH,D as MASS,PI,rho

D = 10**10

S = F('.018066')
LEVELS = tuple(F(x,10**9) for x in (19302419,18969769,18653838,18353302,18066981))
MENU = LEVELS+tuple(map(F,['.01775','.0174','.017','.016','.014']))


def group(prev,weights,c,size):
    pad = len(weights[0])-1
    z = sum(pack([c]*pad+row)*pack(w) for row,w in zip(prev,weights))
    z >>= WIDTH*8*pad
    data = (z & ((1<<(8*WIDTH*size))-1)).to_bytes(WIDTH*size,'little')
    return [int.from_bytes(data[i:i+WIDTH],'little')//D
            for i in range(0,len(data),WIDTH)]


def solve(lo,hi,s=S,n=5000,k=100,w=48,pi=PI,record=None,menu=None,fast=None):
    """lo,hi are mean run lengths. Values on the grid use floor rounding."""
    l,r = rho(lo),rho(hi)
    assert 0<=l<=r<=1 and pi==PI and 0<k<n and D**2<256**WIDTH
    weights = [(t,[[x*D//MASS for x in row] for row in law(t,0,l,r,w,pi)])
               for t in (menu or [s])]
    alpha = pi*(1-l)
    beta = pi+(1-pi)*r
    a,b = -(-alpha.numerator*D//alpha.denominator),-(-beta.numerator*D//beta.denominator)
    c = int(s*D)
    if fast:
        assert record is None
        args = [a,b,c,n,k,len(weights)]
        for t,(x,y) in weights:
            args.extend([int(t*D),len(x),*x,*y])
        return F(fast('lower',*args),D)
    size = n-k+1
    off = on = [c]+[0]*(size-1)
    for j in range(1,k+1):
        g = [0]*size
        chosen = [None]*size
        for t,wt in weights:
            cap = min(c,int(t*D))
            prev = (off,on) if cap==c else ([min(cap,x) for x in row] for row in (off,on))
            candidate = group(prev,wt,cap,size)
            for u,val in enumerate(candidate):
                if val>g[u]:
                    g[u],chosen[u] = val,t
        low,high = [c],[c]
        x = y = c
        for u in range(1,size):
            f,h = off[u],on[u]
            # One decision. Mix the continuations after observing the new
            # indicator. A check reduces j, a skip reduces u.
            ca = f+a*(h-f)//D
            cb = f+b*(h-f)//D
            sa = x+a*(y-x)//D
            sb = x+b*(y-x)//D
            va = sa*D//(D+sa-ca)
            vb = sb*D//(D+sb-cb)
            if record is not None:
                record[j,u,0] = ('group',chosen[u]) if g[u]>va else F(sa,D+sa-ca)
                record[j,u,1] = F(sb,D+sb-cb)
            x = max(g[u],va)
            y = min(x,vb)
            low.append(x)
            high.append(y)
        if j==k:
            # First decision has no previous indicator. Use one decision.
            p = int(pi*D)
            hit = off[-1]+p*(on[-1]-off[-1])//D
            skip = low[-2]+p*(high[-2]-low[-2])//D
            initial = F(skip,D+skip-hit)
            if record is not None:
                record[j,n-k,None] = initial
        off,on = low,high
    return F(int(initial*D),D)


def guarantee(lo,hi,s=S):
    v = solve(lo,hi,s)
    return v,s*(v/s)**99


if __name__=='__main__':
    for m in sys.argv[1:]:
        v,g = guarantee(m,m)
        print(m,float(v),float(g),flush=True)
