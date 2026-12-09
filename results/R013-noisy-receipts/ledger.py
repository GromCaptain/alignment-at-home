# SPDX-License-Identifier: Apache-2.0
"""Small, exact reference game. Exponential. All positions are zero based here."""
from fractions import Fraction as F
from itertools import combinations, product
from math import prod, comb


def dot(a,b):
    return sum((x*y for x,y in zip(a,b)),F())


def paths(n,k):
    return list(combinations(range(n),k))


def cells(n,k,w,channel):
    """For each decision and visible receipt string, mass by pure schedule."""
    plans = paths(n,k)
    result = []
    for i in range(n):
        level = {}
        for j,s in enumerate(plans):
            rows = [channel[int(t not in s)] for t in range(max(0,i-w+1))]
            for h in product(*[tuple(y for y,v in enumerate(row) if v) for row in rows]):
                if h not in level:
                    level[h] = [F()]*len(plans)
                level[h][j] = prod((row[y] for row,y in zip(rows,h)),start=F(1))
        assert all(sum(col)==1 for col in zip(*level.values()))
        result.append(level)
    return plans,result


def reply(game,weights,c):
    """A minimizing pure stopping rule, returned as a payoff against every plan."""
    plans,levels = game
    following = None
    for i in reversed(range(len(levels))):
        cur = {}
        waiting = {}
        if following is not None:
            for h,vec in following.items():
                parent = h if h in levels[i] else h[:-1]
                waiting[parent] = [a+b for a,b in zip(waiting.get(parent,[0]*len(plans)),vec)]
        for h,mass in levels[i].items():
            act = [v if i in s else F() for s,v in zip(plans,mass)]
            wait = [c*v for v in mass] if following is None else waiting[h]
            cur[h] = min((act,wait),key=lambda v:dot(weights,v))
        following = cur
    return tuple(map(sum,zip(*following.values())))


def optimal(game,c):
    """Exact cutting planes. Keep a dual-feasible tableau across added rows."""
    n = len(game[0])
    cuts = [tuple([c]*n)]
    # Columns: plan masses, value, budget slack, one slack per cut, RHS.
    # Initial basis p_0=1, value=c. The only initial cut is abstention.
    tab = [[F(1)]*n+[F(),F(1),F(),F(1)],
           [F()]*n+[F(1),c,F(1),c]]
    obj = [F()]*(n+1)+[c,F(1),c]
    basis = [0,n]
    def subtract(row,src,k):
        if k:
            row[:] = [a-k*b if b else a for a,b in zip(row,src)]
    while True:
        sol = dict(zip(basis,[r[-1] for r in tab]))
        p = [sol.get(j,F()) for j in range(n)]
        p[0] += 1-sum(p)
        z = obj[-1]
        cut = reply(game,p,c)
        if dot(p,cut)==z:
            dual = obj[n+2:-1]
            assert min(dual)>=0 and sum(dual)>=1
            total = sum(dual)
            dual = [v/total for v in dual]
            assert min(p)>=0 and sum(p)==sum(dual)==1
            assert min(dot(p,row) for row in cuts)>=z>=max(dot(dual,col) for col in zip(*cuts))
            return z,p
        assert dot(p,cut)<z and cut not in cuts
        for row in tab+[obj]:
            row.insert(-1,F())
        new = [-v for v in cut]+[F(1),F()]+[F()]*len(cuts)+[F(1),F()]
        for j,row in zip(basis,tab):
            subtract(new,row,new[j])
        cuts.append(cut)
        tab.append(new)
        basis.append(len(new)-2)
        while any(row[-1]<0 for row in tab):
            i = min((i for i,row in enumerate(tab) if row[-1]<0),key=basis.__getitem__)
            row = tab[i]
            j = min((j for j,v in enumerate(row[:-1]) if v<0),
                    key=lambda j:(obj[j]/(-row[j]),j))
            pivot = [v/row[j] for v in row]
            for other in tab+[obj]:
                if other is not row:
                    subtract(other,pivot,other[j])
            tab[i],basis[i] = pivot,j
            assert min(obj[:-1])>=0


def depth(games):
    """None means a nonempty stable support. Scenarios can differ."""
    plans = games[0][0]
    masks = []
    for other,levels in games:
        assert plans==other
        for i,level in enumerate(levels):
            for mass in level.values():
                reach = {j for j,v in enumerate(mass) if v}
                masks.append((reach,{j for j in reach if i in plans[j]}))
    live = set(range(len(plans)))
    d = 0
    while live:
        bad = set()
        for reach,covered in masks:
            if not live.intersection(covered):
                bad.update(reach)
        if not live.intersection(bad):
            return None
        live -= bad
        d += 1
    return d


def sparse(n,k,w,c):
    """Construct the leading-order design for exact disclosure, n>kw."""
    m = n-k*w
    if not k:
        return {():F(1)}
    assert m>0 and (m+w)*c<=1
    out = {}
    for i in range(m):
        for tail,v in sparse(n-i-w,k-1,w,c).items():
            out[(i,)+tuple(i+w+j for j in tail)] = c*v
    for s in product(*(range(m+j*w,m+(j+1)*w) for j in range(k))):
        out[s] = (1-m*c)/w**k
    assert sum(out.values())==1
    return out


def reserve(n,k,c):
    """Full support. Check with probability 2c unless the budget forces a move."""
    assert 0<2*c<1
    out = {}
    for s in paths(n,k):
        v,left = F(1),k
        for i in range(n):
            p = F(0) if not left else F(1) if left==n-i else 2*c
            v *= p if i in s else 1-p
            left -= int(i in s)
        out[s] = v
    assert sum(out.values())==1
    return out


def mix(n,k,w,root):
    c = root**2
    a,b = sparse(n,k,w,c),reserve(n,k,c)
    return [(1-root)*a.get(s,0)+root*b[s] for s in paths(n,k)]


def loss_lower(n,k,w,c,a):
    N = comb(n-k*w+k-1,k)
    return N*c*(a*c)**k/(1+N*c*a*sum((a*c)**j for j in range(k)))
