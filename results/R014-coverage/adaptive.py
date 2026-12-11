# SPDX-License-Identifier: Apache-2.0
"""Three inspections with one allowed refusal. Certify the finite adaptive game."""
from fractions import Fraction as F
from itertools import product
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
import mixture as mx
import finite as ft

# At the final draw only a history with exactly one unknown is consequential.
DECISIONS = ("","0","?","0?","?0")


def value(sizes,h,policy,extra):
    def go(n,v,hist):
        left = 3-len(hist)
        unk = hist.count("?")
        if unk>1:
            return F(0)
        if unk+left<=1:
            return F(1)
        a = policy[DECISIONS.index(hist)]
        if not n[a]:
            a = 1-a
        assert n[a]>0
        nn = list(n)
        nn[a] -= 1
        p = F(v[a],n[a])
        out = F(0)
        if p:
            vv = list(v)
            vv[a] -= 1
            out += p*go(nn,vv,hist+"?")
        if p<1:
            good = go(nn,v,hist+"0")
            if isinstance(extra,tuple):
                if not hist and extra[a]:
                    good = go(nn,v,hist+"?")
            elif extra:
                good = max(good,go(nn,v,hist+"?"))
            out += (1-p)*good
        return out
    return go(sizes,h,"")


def solve(sizes,caps,L):
    hs = tuple(ft.witnesses(sizes,caps,L))
    policies = tuple(product(range(2),repeat=len(DECISIONS)))
    result = []
    for extra in (False,True):
        rows = [tuple(value(sizes,h,p,extra) for h in hs) for p in policies]
        ids = sorted(set(rows))
        # A dominated row cannot improve the minimizer's value.
        ids = [r for r in ids if not any(s!=r and all(a<=b for a,b in zip(s,r))
                                        for s in ids)]
        v,x,y = mx.game(ids)
        result.append((v,[(policies[rows.index(r)],w) for r,w in zip(ids,x) if w],
                       [(h,w) for h,w in zip(hs,y) if w]))
    return result


def main():
    for s,c,L in (((3,3),(1,3),6),((4,3),(1,3),7),((3,3),(1,2),5),((4,4),(1,3),8)):
        fixed = mx.mixed(s,c,L,3,1)[0]
        lo,hi = solve(s,c,L)
        print(s,c,L,"nonadaptive",fixed,"adaptive lower, upper",lo[0],hi[0],
              "upper strategy",hi[1],"lower prior",lo[2])
        v,x,y = private(s,c,L)
        assert lo[0]<=v<=hi[0]<=fixed
        print("private minimax",v,"policy",x,"adversary",y)
        if s==(4,4):
            assert (fixed,lo[0],v)==(F(1,2),F(9,20),F(6,13))
        if s==(3,3) and c==(1,3):
            assert (fixed,v)==(F(1,2),F(1,3))


def private(sizes,caps,L):
    # Only an unnecessary veto on the first inspection can help a false pass.
    # Include every harmful vector: this restricted column family need not be
    # closed under mimicking additional occupied positions when used as a prior.
    ps = tuple(product(range(2),repeat=5))
    cols = [(h,d) for h in product(*(range(n+1) for n in sizes))
            if sum(a*b for a,b in zip(h,caps))>=L for d in product((0,1),repeat=2)]
    raw = [tuple(value(sizes,h,p,d) for h,d in cols) for p in ps]
    ids = list(range(len(cols)))
    # Drop exact duplicates and weakly dominated columns, then rows.
    vectors = list(zip(*raw))
    ids = [i for i in ids if vectors.index(vectors[i])==i and not
           any(r!=vectors[i] and all(x>=y for x,y in zip(r,vectors[i])) for r in vectors)]
    rows = [tuple(r[i] for i in ids) for r in raw]
    keep = [r for r in sorted(set(rows)) if not any(t!=r and
            all(a<=b for a,b in zip(t,r)) for t in rows)]
    v,x,y = mx.game(keep)
    mix = [(ps[rows.index(r)],w) for r,w in zip(keep,x) if w]
    prior = [(cols[i],w) for i,w in zip(ids,y) if w]
    assert max(sum(w*raw[ps.index(p)][i] for p,w in mix) for i in range(len(cols)))==v
    assert min(sum(w*row[cols.index(c)] for c,w in prior) for row in raw)==v
    return v,mix,prior


if __name__=="__main__":
    if not __debug__:
        raise SystemExit("Assertions required")
    main()
