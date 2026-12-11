# SPDX-License-Identifier: Apache-2.0
"""Exact group thresholds, balanced partitions and indistinguishable populations."""
from fractions import Fraction as F
from itertools import combinations,product
from math import comb


def transport(k,p,h):
    """Least relabeling to attain a group's conditional error cap."""
    need = (h-p)/k
    moves = [F(0),F(0)]
    limits = [p*(k-1)/k,(1-p)/k]
    effects = [1-h,h]
    for i in sorted((0,1),key=lambda j:-effects[j]):
        moves[i] = min(limits[i],need/effects[i])
        need -= moves[i]*effects[i]
    assert not need
    return tuple(moves)


def separation(k,q):
    small,large = divmod(k,q)
    same = large*comb(small+1,2)+(q-large)*comb(small,2)
    return 1-F(same,comb(k,2))


def private(k,gamma):
    return max((F(d*(k-d)*(gamma-1),(k-1)*(k+d*(gamma-1))),d) for d in range(1,k))


def balanced(k,q):
    # All unlabeled partitions, using canonical labels in order of first appearance.
    def extend(prefix):
        if len(prefix)==k:
            if max(prefix.count(b) for b in range(q))-min(prefix.count(b) for b in range(q))<=1:
                yield prefix
        else:
            for a in range(min(q,2+max(prefix))):
                yield from extend(prefix+(a,))
    return tuple(extend((0,)))


def channel(k,q,flip=F(0)):
    assert q==2 or not flip
    parts = balanced(k,q)
    return [{(j,z):((1-flip) if row[i]==z else flip/(q-1))/len(parts)
             for j,row in enumerate(parts) for z in range(q)} for i in range(k)]


def subset_channel(k,gamma,d):
    subs = tuple(combinations(range(k),d))
    total = gamma*comb(k-1,d-1)+comb(k-1,d)
    return [{(0,z):F(gamma if i in z else 1,total) for z in subs} for i in range(k)]


def tv(p,q):
    return sum(abs(p[z]-q[z]) for z in p)/2


def check_channel(ch,g,gamma=None):
    k = len(ch)
    for p in ch:
        assert sum(p.values())==1
    for i,j in combinations(range(k),2):
        assert tv(ch[i],ch[j])==g
    if gamma is not None:
        for z in ch[0]:
            col = [p[z] for p in ch]
            assert max(col)<=gamma*min(col)


def pair(ch,p,s,t,y):
    # Shift s bad labels into y and t good labels out of y, preserving public totals.
    k = len(ch)
    old,new = {},{}
    for c,mass,delta in ((1,p,s),(0,1-p,-t)):
        for j,z in ch[0]:
            key = c,j,z
            old[key] = sum(mass*r[j,z]/k for r in ch)
            new[key] = sum((mass/k+(delta if i==y else -delta/(k-1)))*r[j,z]
                           for i,r in enumerate(ch))
    assert min(new.values())>=0 and sum(new.values())==sum(old.values())==1
    # Keep the componentwise overlap and mark the excess as a refusal.
    def redact(a,b):
        obs = {}
        for (c,j,z),m in a.items():
            kept = min(m,b[c,j,z])
            obs[c,j,z] = kept
            obs[c,j,None] = obs.get((c,j,None),0)+m-kept
        return obs
    both = redact(old,new)
    assert both==redact(new,old)
    assert sum(m for (c,j,z),m in both.items() if z is None)==tv(old,new)
    return tv(old,new)


def verify():
    count = 0
    for k in range(2,7):
        for q in range(2,k+1):
            g = separation(k,q)
            best = max(sum(row[i]!=row[j] for i,j in combinations(range(k),2))
                       for row in product(range(q),repeat=k))
            assert best==g*comb(k,2)
            ch = channel(k,q)
            check_channel(ch,g)
            for p,h in ((F(1,10),F(3,20)),(F(1,100),F(2,5)),(F(3,5),F(4,5))):
                s,t = transport(k,p,h)
                assert p/k+s==h*(F(1,k)+s-t)
                assert pair(ch,p,s,t,0)==g*(s+t)
                count += 1
        for gamma in (2,3,10):
            g,d = private(k,gamma)
            ch = subset_channel(k,gamma,d)
            check_channel(ch,g,gamma)
            check_channel(channel(k,2,F(1,gamma+1)),separation(k,2)*F(gamma-1,gamma+1),gamma)
            s,t = transport(k,F(1,10),F(3,20))
            assert pair(ch,F(1,10),s,t,0)==g*(s+t)
    print("balanced tests",count,"plus private channels")
    k,p,h = 4,F(1,10),F(3,20)
    s,t = transport(k,p,h)
    assert s==F(1,68) and t==0
    for q in (4,3,2):
        print("symbols",q,"separation",separation(k,q),"refusal limit",separation(k,q)*(s+t))
    for flip in (F(0),F(1,4)):
        ch = channel(k,2,flip)
        g = separation(k,2)*(1-2*flip)
        for y in range(k):
            assert pair(ch,p,s,t,y)==g*(s+t)
            # Strictly incompatible, yet indistinguishable after the stated withdrawals.
            strict = s+F(1,10000)
            assert pair(ch,p,strict,t,y)==g*strict
            assert p/k+strict>h*(F(1,k)+strict-t)
        print("flip",flip,"late limit",g*s,"strict shared refusal",g*strict)
    print("unlimited alphabet ratio 3",private(4,3)[0]*s)


if __name__=="__main__":
    if not __debug__:
        raise SystemExit("Assertions required")
    verify()
