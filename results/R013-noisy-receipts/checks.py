# SPDX-License-Identifier: Apache-2.0
"""Independent formulations within the same author calculation."""
from fractions import Fraction as F
from itertools import product
from math import comb
import calibrate as cal
import dominance as dom
import drift as d
import ledger as l

FULL = ((1,0),(0,1))
NONE = ((1,),(1,))
SOFT = d.law(((3,1),(1,3)))
HALF = d.law(((1,1),(0,2)))
# A conclusive receipt, a shared receipt with likelihood ratio >1, and a skip-only one.
MIX = d.law(((2,5,0),(0,1,6)))


def two_checks():
    # Compare the optimizer with the full stopping game and an exact LP.
    count = 0
    for channel,c in product((NONE,FULL,SOFT,HALF,MIX,d.law(d.A),d.law(d.B)),
                             (F(0),F(1,7),F(1,2),F(1))):
        game = l.cells(2,1,1,channel)
        ev = d.events(channel)
        v = d.step(ev,c)
        assert v==l.optimal(game,c)[0]
        for x in (v,F(0),F(3,10),F(1,2),F(1)):
            p = (x,1-x)
            assert d.step(ev,c,x)==l.dot(p,l.reply(game,p,c))
            count += 1
    print('28 two-slot LP optima and',count,'fixed-law tree values')
    # Enumerate binary uncertainty endpoints. Check the favorable construction
    # and adverse subset bound against all quarter-grid channel pairs.
    rows = [d.law(((i,4-i),(j,4-j))) for i,j in product(range(5),repeat=2)]
    count = 0
    for center,r in product(rows,map(F,['0','1/4','1/2','1'])):
        feasible = [d.events(z) for z in rows if all(d.tv(a,b)<=r for a,b in zip(z,center))]
        flat = d.events(d.flatten(center,r))
        for c,x in product((F(1,7),F(1,2),F(1)),(F(1,3),F(1,2),F(5,6))):
            vals = [d.step(ev,c,x) for ev in feasible]
            assert min(vals)==d.step(d.events(center,r),c,x)
            assert max(vals)<=d.step(flat,c,x)==d.best_step(center,r,c,x)
            count += 1
    print(count,'binary uncertainty comparisons')
    # Different adverse channels in different blocks can matter.
    # A two-element ambiguity set, intentionally not a TV ball.
    e = d.events(d.law(((3,7),(0,10))))
    f = d.events(d.law(((9,1),(4,6))))
    x = F(1,2)
    assert d.play(e+f,3,x)<min(d.play(e,3,x),d.play(f,3,x))
    print('switching vs fixed',d.play(e+f,3,x),d.play(e,3,x),d.play(f,3,x))


def calibration_checks():
    for row,t in ((d.A,F(0)),(d.B,F(1))):
        obs = [[10*x for x in r] for r in row]
        lo,hi = cal.interval(obs)
        assert lo<=t<=hi
        assert cal.interval(row) is None
    mid = [[5*(a+b) for a,b in zip(u,v)] for u,v in zip(d.A,d.B)]
    lo,hi = cal.interval(mid)
    assert lo<F(1,2)<hi
    assert cal.interval((mid[0],list(reversed(mid[1])))) is None
    assert cal.interval(((10000,0,0,0),(0,0,0,10000))) is None
    assert 2*cal.radius(40000)<dom.RAD
    # Outside the tube an uninformative channel favors fair.
    v = F(1)
    for x in reversed(dom.PLAN):
        v = d.step(d.events(NONE),v,x)
    assert v==F(36,100)<d.play(d.events(NONE),x=d.FAIR)
    print('calibration acceptance, refusal, and uninformative control passed')


def edge(k,w,c):
    if not k:
        return F(0),{():F(1)}
    tail,law = edge(k-1,w,c)
    v = c/(1+c-tail)
    out = {(0,)+tuple(w+i for i in s):v*p for s,p in law.items()}
    for s in product(*(range(1+j*w,1+(j+1)*w) for j in range(k))):
        out[s] = (1-v)/w**k
    return v,out


def correlated_check():
    # Same per-position erasure channel, independent or one common coin.
    n,k,w,a,c = 3,2,1,F(1,4),F(1,10000)
    iid = ((a,0,1-a),(0,a,1-a))
    plans,levels = l.cells(n,k,w,FULL)
    for i,level in enumerate(levels):
        if i:
            for h in level:
                level[h] = [a*v for v in level[h]]
            level[(2,)*i] = [1-a]*len(plans)
    losses = [c-l.optimal(game,c)[0] for game in
              (l.cells(n,k,w,iid),(plans,levels))]
    assert F(399,100)<losses[1]/losses[0]<F(401,100)
    print('shared / independent erasure loss at c=1/10000',losses[1]/losses[0])


def sharp_checks():
    count = 0
    for n in range(2,8):
        for k in range(1,n):
            for w in range(1,n+1):
                m = n-k*w
                for channel in (FULL,HALF,SOFT):
                    game = l.cells(n,k,w,channel)
                    expected = k+1 if m>0 and channel!=SOFT else None
                    assert l.depth([game])==expected
                    count += 1
                if m<=0:
                    continue
                game = l.cells(n,k,w,FULL)
                c = F(1,m+w)
                weights = l.sparse(n,k,w,c)
                p = [weights.get(s,0) for s in game[0]]
                actual = c-l.dot(p,l.reply(game,p,c))
                assert actual==comb(m+k-1,k)*c**(k+1)
    print(count,'support classifications, exact clean construction at its endpoint')
    for k,w in product(range(1,4),range(1,4)):
        n,c = k*w+1,F(1,w+1)
        game = l.cells(n,k,w,FULL)
        v,law = edge(k,w,c)
        p = [law.get(s,0) for s in game[0]]
        assert sum(p)==1 and l.dot(p,l.reply(game,p,c))==v
        assert c-v==l.loss_lower(n,k,w,c,F(1))
    print('9 exact boundary designs attain the lower loss bound')
    # Tiny games with independent primal and dual LP checks.
    count = 0
    for n,k,w in [(3,1,2),(4,1,2),(4,2,1),(5,2,2),(6,2,2)]:
        for channel in (FULL,HALF,MIX):
            a = sum(p for p,q in zip(*channel) if not q)
            game = l.cells(n,k,w,channel)
            root = F(1,100)
            c = root**2
            p = l.mix(n,k,w,root)
            loss = c-l.dot(p,l.reply(game,p,c))
            lower = l.loss_lower(n,k,w,c,a)
            N = comb(n-k*w+k-1,k)
            # At this c, moving a nonconclusive check to last gives enough
            # reserve slack for these small games. Test the resulting bound.
            assert loss <= (N*a**k+root*comb(n,k)*2**k)*c**(k+1)
            assert lower<=loss
            if n==6 and channel==MIX:
                print('6-slot three-symbol channel, construction only',float(loss))
                continue
            z,_ = l.optimal(game,c)
            assert lower<=c-z<=loss
            if n==k*w+1 and channel==FULL:
                assert c-z==lower
            print('LP',n,k,w,'a',a,'normalized loss, optimum and construction',
                  *(round(float(v/(N*a**k*c**(k+1))),7) for v in (c-z,loss)))
            count += 1
    print(count,'noisy or exact rolling LP optima bracketed')
    # With current schedule revealed before every decision the depth is one.
    assert l.depth([([(0,),(1,)], [{(0,):[1,0],(1,):[0,1]}]*2)])==1


def main():
    two_checks()
    calibration_checks()
    correlated_check()
    sharp_checks()


if __name__ == '__main__':
    main()
