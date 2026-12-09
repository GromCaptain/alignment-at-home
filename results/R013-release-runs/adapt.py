# SPDX-License-Identifier: Apache-2.0
"""Backward allocation by remaining skips and last public release."""
from fractions import Fraction as F
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from runs import PI,plan,rho

D = 10**12
WIDTH = 12
FLOORS = tuple(map(F,['.018066','.01775','.017','.0155','.013']))


def law(s,state,left,right,w=48,pi=PI):
    p = plan(w,s,1,200)
    rows = [[F(0)]*len(p) for _ in range(2)]
    for i,x in enumerate(p,1):
        end = min(i+w-1,len(p))
        hit = pi if state is None else pi+(state-pi)*(right if state else left)**i
        last = pi*(1-left**(end-i))
        rows[1][i-1] += x*hit
        rows[1][end-1] += x*(1-hit)*last
        rows[0][end-1] += x*(1-hit)*(1-last)
    assert sum(map(sum,rows))==1
    return [[int(D*x) for x in row] for row in rows]


def pack(row):
    return int.from_bytes(b''.join(x.to_bytes(WIDTH,'little') for x in row),'little')


def values(left,right,c,floors=FLOORS,n=5000,k=100,w=48,pi=PI,record=None):
    """Lower bound with outside c. Optional record stores maximizing actions."""
    assert 0<=left<=right<=1 and 0<c<=1 and 0<k<=n and D*D < 256**WIDTH
    menu = {h:[(int(s*D),*law(s,h,left,right,w,pi)) for s in floors]
            for h in (0,1,None)}
    length = max(len(a) for _,a,_ in menu[0])
    # Zero for positive required skips with no checks. Negative indices
    # are represented by a constant prefix of length length-1.
    pad = length-1
    outside = int(c*D)
    prev = [[outside]]*2
    for j in range(1,k+1):
        size = min(n-k,j*pad)+1
        current = []
        # A proposer can stop selectively within a group. Cap every
        # continuation BEFORE averaging. Cache by floor across both states.
        capped = {}
        for s in floors:
            floor = int(s*D)
            capped[floor] = [pack([min(outside,floor)]*pad+
                                  [min(x,floor) for x in row]) for row in prev]
        for state in ((None,) if j==k else (0,1)):
            best = [outside]+[0]*(size-1)
            choices = bytearray(size)
            for index,(floor,a,b) in enumerate(menu[state]):
                off_row,on_row = capped[floor]
                z = off_row*pack(a)+on_row*pack(b)
                z >>= 8*WIDTH*pad
                data = (z & ((1 << (8*WIDTH*size))-1)).to_bytes(WIDTH*size,'little')
                for u in range(1,size):
                    t = WIDTH*u
                    v = min(floor,int.from_bytes(data[t:t+WIDTH],'little')//D)
                    if v>best[u]:
                        best[u] = v
                        choices[u] = index
            # Preserve a monotone continuation certificate despite rounding.
            # Lowering a certificate keeps its chosen action valid.
            for u in range(1,size):
                best[u] = min(best[u],best[u-1])
                if state==1:
                    best[u] = min(best[u],off[u])
            if state==0:
                off = best
            if record is not None:
                record[j,state] = choices
            current.append(best)
        prev = current
    return F(best[n-k] if n-k<size else 0,D)


def guarantee(a,b,c=F('.018066'),floors=FLOORS):
    v = values(rho(a),rho(b),c,floors)
    return v,c*(v/c)**99
