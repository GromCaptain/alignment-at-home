# SPDX-License-Identifier: Apache-2.0
"""A finite covering proof over a continuum of common calibration laws."""
from fractions import Fraction as F
import drift as d

# Order follows events() with zero and full first.
EA,EB = [d.events(d.law(row)) for row in (d.A,d.B)]
DELTA = F(1,100)
RAD = F(18,1000)
PLAN = (F(36,100),F(2,5),F(1,2))
GAP = F(1,1000)
REGRET = F(35,1000)


def box(t,u):
    bounds = []
    for j,(a,b) in enumerate(zip(EA,EB)):
        row = []
        for v,w in zip(a,b):
            l,h = sorted((v+(w-v)*t,v+(w-v)*u))
            r = RAD if j>=2 else 0
            row.extend([max(F(),l-r),min(F(1),h+r)])
        bounds.append(tuple(row))
    return bounds


def endpoints(bounds):
    bad,good = [],[]
    for j,(p,P,q,Q) in enumerate(bounds):
        r = DELTA if j>=2 else 0
        bad.append((min(F(1),P+r),max(F(),q-r)))
        good.append((max(F(),p-r),min(F(1),Q+r)))
    return bad,good


def lower(bad):
    active = []
    c = F(1,2)
    for x in reversed(PLAN[:2]):
        scores = [c-c*x*p+(1-c)*(1-x)*q for p,q in bad]
        c = min(x,min(scores))
        if c<x:
            active.append(scores.index(c))
    return c,active


def below(good,target):
    # Cover all stationary x. On [l,u], bound act-first by u and each
    # waiting payoff by using l and the upper continuation. Discard dominated
    # subset branches. Terminate early on an actual failure of the relaxation.
    ev = [(p,q) for p,q in good if not any(
        a>=p and b<=q and (a,b)!=(p,q) for a,b in good)]
    todo = [(target,1-target,0)]
    while todo:
        l,u,depth = todo.pop()
        c = min(u,1-l)
        for _ in range(2):
            c = min(u,min(c-c*l*p+(1-c)*(1-l)*q for p,q in ev))
        if c<target:
            continue
        if depth==15:
            return False
        mid = (l+u)/2
        if d.play(ev,x=mid)>=target:
            return False
        todo.extend(((l,mid,depth+1),(mid,u,depth+1)))
    return True


def certify(bounds,level=0):
    bad,good = endpoints(bounds)
    v,active = lower(bad)
    regret = d.play(good)-v
    if regret<REGRET and below(good,v-GAP):
        return 1,level,v,regret
    if level>=22:
        raise ArithmeticError((v,active,[bounds[j] for j in active]))
    _,j,i = max((bounds[j][i+1]-bounds[j][i],j,i)
                for j in active if j>=2 for i in (0,2))
    mid = (bounds[j][i]+bounds[j][i+1])/2
    results = []
    for idx in (i,i+1):
        sub = bounds.copy()
        row = list(sub[j])
        row[idx] = mid
        sub[j] = tuple(row)
        results.append(certify(sub,level+1))
    a,b = results
    return a[0]+b[0],max(a[1],b[1]),min(a[2],b[2]),max(a[3],b[3])


def main():
    rows = [certify(box(F(i,40),F(i+1,40))) for i in range(40)]
    print('covered all 40 mixture intervals, leaves',sum(r[0] for r in rows),
          'max refinement depth',max(r[1] for r in rows))
    print('minimum lower bound',min(r[2] for r in rows),'strict advantage',GAP)
    print('oracle regret upper bound',max(r[3] for r in rows))


if __name__ == '__main__':
    main()
