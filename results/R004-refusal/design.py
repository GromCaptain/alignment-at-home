# SPDX-License-Identifier: Apache-2.0
"""Design a binary question experiment on unequal groups by an exact LP."""
from fractions import Fraction as F
from itertools import product
from pathlib import Path
import json
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
from linear import dot,maximize

EXAMPLE = {"good":[180,270,450],"bad":[20,30,50],"caps":["3/20"]*3}


def check_data(data):
    def exact(x):
        if type(x) not in (str,int):
            raise ValueError("use integers or rational strings")
        return F(x)
    a,b,h = ([exact(v) for v in data[key]] for key in ("good","bad","caps"))
    k = len(h)
    if not (2<=k<=4 and len(a)==len(b)==k and min(a+b)>0):
        raise ValueError("two through four groups, positive masses")
    if any(not bad/(good+bad)<cap<1 for good,bad,cap in zip(a,b,h,strict=True)):
        raise ValueError("planning law needs strict slack in each group")
    total = sum(a+b)
    return [[v/total for v in arm] for arm in (a,b)],h


def optimize(data,uniform=False):
    p,h = check_data(data)
    k = len(h)
    parts = [(0,)+s for s in product((0,1),repeat=k-1) if any(s)]
    if uniform:
        parts = [s for s in parts if abs(2*sum(s)-k)<=1]
    queries = list(product(range(2),parts))
    n = len(queries)
    # First n variables are probabilities. The next k*n are shifted test weights.
    # Last k multipliers are for the rate caps, then the common radius.
    size = n*(1+k)+k+1
    rows = []
    def add(a,b):
        rows.append((tuple(a),b))
    for c in (0,1):
        a = [0]*size
        for j,(arm,s) in enumerate(queries):
            if arm==c:
                a[j] = 1
        add(a,1)
    if uniform:
        for i in range(n):
            a = [0]*size
            a[i] = 1
            add(a,F(1,len(parts)))
    for y in range(k):
        start = (y+1)*n
        for i in range(n):
            a = [0]*size
            a[start+i],a[i] = 1,-2
            add(a,0)
        for u,v in product(range(k),repeat=2):
            a = [0]*size
            for i,(c,s) in enumerate(queries):
                diff = sum(p[c])*s[(u,v)[c]]-dot(p[c],s)
                a[i],a[start+i] = diff,-diff
            a[(1+k)*n+y] = (1-h[y])*sum(p[1])*(v==y)-h[y]*sum(p[0])*(u==y)
            a[-1] = 1
            add(a,0)
    value,x,dual = maximize(rows,[0]*(size-1)+[1])
    # Slack query probability can always go to an ignored question.
    mix = x[:n]
    for c in (0,1):
        used = sum(mix[i] for i,(arm,s) in enumerate(queries) if arm==c)
        if uniform:
            for i,(arm,s) in enumerate(queries):
                if arm==c:
                    mix[i] = F(1,len(parts))
        else:
            mix[c*len(parts)] += 1-used
    assert sum(mix)==2
    # Check the primal guarantee without the cap multipliers. With fixed public
    # totals every extreme bad table is a corner or a crossing of two corners.
    for y in range(k):
        w = [x[(1+y)*n+i]-x[i] for i in range(n)]
        assert all(abs(t)<=m for t,m in zip(w,mix,strict=True))
        corners = []
        for u,v in product(range(k),repeat=2):
            loss = (1-h[y])*sum(p[1])*(v==y)-h[y]*sum(p[0])*(u==y)
            test = sum(t*(sum(p[c])*s[(u,v)[c]]-dot(p[c],s))
                       for t,(c,s) in zip(w,queries,strict=True))
            if loss>=0:
                assert test>=value
            corners.append((loss,test))
        for l,a in corners:
            for r,b in corners:
                if l<0<r:
                    assert (r*a-l*b)/(r-l)>=value
    show = {("bad" if c else "good")+"-"+"".join(map(str,s)):str(m)
            for m,(c,s) in zip(mix,queries,strict=True) if m}
    print("uniform" if uniform else "optimal",value,float(value),show)
    return value


def unique(pairs):
    out = dict(pairs)
    if len(out)!=len(pairs):
        raise ValueError("duplicate key")
    return out


if __name__=="__main__":
    if not __debug__:
        raise SystemExit("Assertions required")
    if len(sys.argv)>1:
        data = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"),object_pairs_hook=unique)
        optimize(data)
        optimize(data,True)
    else:
        assert optimize(EXAMPLE)==F(3,340)
        assert optimize(EXAMPLE,True)==F(2,255)
        symmetric = {"good":[9]*4,"bad":[1]*4,"caps":["3/20"]*4}
        assert optimize(symmetric)==F(1,102)
        assert optimize(symmetric,True)==F(1,102)
        unequal = {"good":[289,188,270,130],"bad":[31,12,30,50],
                   "caps":["0.12","0.11","0.15","0.3"]}
        assert optimize(unequal)==F(37,8675)
        assert optimize(unequal,True)==F(2,525)
