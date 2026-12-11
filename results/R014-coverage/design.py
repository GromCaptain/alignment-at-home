# SPDX-License-Identifier: Apache-2.0
"""Exact population thresholds. Capacity is per control unit, not per person."""
from fractions import Fraction as F
from itertools import product

H,M,G,g = F(3,20),F(17,20),F(1,80),F(2,3)
D = G/M
TYPES = ((9000,1),(1000,11))
N = 100000


def rates(types,budget):
    assert types and all(n>0 and c>0 for n,c in types)
    assert 0<budget<=sum(n for n,_ in types)
    p = [None]*len(types)
    left = F(budget)
    for i in sorted(range(len(types)),key=lambda i:-types[i][1]):
        total = sum(n*c for j,(n,c) in enumerate(types) if p[j] is None)
        level = total/left
        if types[i][1]>=level:
            p[i] = F(1)
            left -= types[i][0]
        else:
            for j,(n,c) in enumerate(types):
                if p[j] is None:
                    p[j] = c/level
            break
    assert sum(n*x for (n,_),x in zip(types,p,strict=True))==budget
    return tuple(p)


def tail(types,p,bad):
    # bad is a count in contacted units. Retain the maximizing mass by type.
    out = [F(0)]*len(types)
    left = F(bad)
    assert 0<=left<=sum(n*q for (n,c),q in zip(types,p))
    for j in sorted(range(len(p)),key=lambda j:-types[j][1]/p[j]):
        n,c = types[j]
        out[j] = min(left,n*p[j])
        left -= out[j]
    return sum(c*k/q for (n,c),k,q in zip(types,out,p)),out


def control_limit(types,p,n=N,delta=F(1,200)):
    spare = n*(D-delta/g)
    assert spare>=0
    z = F(0)
    for j in sorted(range(len(p)),key=lambda j:-types[j][1]/p[j]):
        m,c = types[j]
        slots = min(spare,m*c)
        z += slots*p[j]/c
        spare -= slots
    return z/sum(m*q for (m,c),q in zip(types,p))


def frontier(types,p,n,refusals,e,slack):
    # e actual omissions and slack in honest capacity bounds, per registered case.
    c = F(sum(m*v for m,v in types),n)
    assert 0<=e<=c and slack>=0
    k = refusals*sum(m*q for (m,_),q in zip(types,p))
    upper = min(c,e+slack+tail(types,p,k)[0]/n)
    return g*(G-(H-G)*e-M*upper)/M


def pair(types,p,n,a,delta):
    # All optional control receipts can be vetoed in BOTH worlds.
    k = a*sum(m*q for (m,_),q in zip(types,p))
    outside,refusals = tail(types,p,k)
    assert all(0<=z<=m*q for (m,c),q,z in zip(types,p,refusals))
    # Fill just the refusal types in one world. Keep the same observed replies.
    hidden = sum(c*z/q for (m,c),q,z in zip(types,p,refusals))
    assert hidden==outside
    move = n*delta/g
    assert move<=F(n,40)
    def proposed(t):
        result = {}
        for b in (0,1):
            for w in range(4):
                mass = F(n,40)*(1 if b else 9)+b*t*((w==0)-(w==1))
                for q in ("0011","0101","0110"):
                    key = (b,q,q[w])
                    result[key] = result.get(key,0)+mass/3
        return result
    l,r = proposed(F(0)),proposed(move)
    def veto(u,v):
        kept = {}
        for (b,q,s),z in u.items():
            kept[b,q,s] = min(z,v[b,q,s])
            kept[b,q,"?"] = kept.get((b,q,"?"),0)+z-kept[b,q,s]
        return kept
    obs = veto(l,r)
    assert obs==veto(r,l) and sum(z for (b,q,s),z in obs.items() if s=="?")==n*delta
    excess = -G*n+M*(move+hidden)
    rate = (F(n,40)+move+hidden)/(F(n,4)+move+hidden)
    assert (rate>H)==(excess>0)
    return excess,rate


def grids():
    # Compare every positive allocation in tenths at each fixed budget to the rule.
    checks = 0
    for types in (((1,1),(1,3),(1,9)),((2,2),(3,3),(1,8))):
        for p in product([F(j,10) for j in range(1,11)],repeat=3):
            b = sum(m*q for (m,c),q in zip(types,p))
            best = rates(types,b)
            cuts = {F(0),b}
            for alloc in (p,best):
                s = F(0)
                for i in sorted(range(3),key=lambda j:-types[j][1]/alloc[j]):
                    s += types[i][0]*alloc[i]
                    cuts.add(s)
            for x in cuts:
                assert tail(types,best,x)[0]<=tail(types,p,x)[0]
                checks += 1
    print("upper tail comparisons",checks)


def main():
    for b in (1000,4000):
        best = rates(TYPES,b)
        flat = (F(b,10000),)*2
        for p in (flat,best):
            lim = control_limit(TYPES,p)
            assert pair(TYPES,p,N,lim,F(1,200))[0]==0
            assert pair(TYPES,p,N,lim+F(1,100000),F(1,200))[0]>0
            ex,rate = pair(TYPES,p,N,F(1,50),F(1,200))
            print("budget",b,"probabilities",p,"control limit",lim,
                  "percent",float(100*lim),"2% witness rate",rate,float(rate))
        assert frontier(TYPES,best,N,F(1,50),F(0),F(0))>=0
    grids()
    # Distinct causes of hidden capacity can exhaust the same allowance.
    p = rates(TYPES,1000)
    lim = control_limit(TYPES,p)
    print("control refusal limit with 1% invalid returns per draw",lim-F(1,100))
    for e,s in ((F(0),F(0)),(F(1,500),F(0)),(F(1,500),F(1,1000))):
        print("true omissions, honest slack, group refusal limit",e,s,
              frontier(TYPES,p,N,F(1,50),e,s))
    for b in (1000,4000):
        for alloc in (rates(TYPES,b),(F(b,10000),)*2):
            u,r = tail(TYPES,alloc,F(b,50))
            weighted = sum(z*c/q for z,(_,c),q in zip(r,TYPES,alloc))/20000
            assert u==20000*weighted
            print("2% of contacts, weighted refusal",weighted,float(100*weighted),"percent")


if __name__=="__main__":
    if not __debug__:
        raise SystemExit("Assertions required")
    main()
