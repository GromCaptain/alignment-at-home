# SPDX-License-Identifier: Apache-2.0
"""Frozen cross-split routing plus a separately marked refit sensitivity."""
import json
from fractions import Fraction as Q
from functools import lru_cache
from itertools import combinations
from math import comb
from pathlib import Path


def rank(c, mode):
    # Four objection patterns 00,01,10,11. Equal empirical scores share a tier.
    mask = {'A':2,'B':1,'AB':3,'oracle':3}[mode]
    pseudo = int(mode!='oracle')
    scores = []
    for i in range(4):
        ids = [j for j in range(4) if (j&mask)==(i&mask)]
        den = sum(c[j]+c[j+4] for j in ids)+2*pseudo
        scores.append(Q(sum(c[j+4] for j in ids)+pseudo,den) if den else Q())
    return tuple(sorted(set(scores)).index(s) for s in scores)


def inclusion(c,r,m=12):
    """Unconditional probability of auditing each named item in the test pool."""
    sizes = [c[i]+c[i+4] for i in range(4)]
    n = sum(sizes)
    assert 2<=m<=n
    def slots(top):
        return 2-Q(2*comb(n-top,m)+top*comb(n-top,m-1),comb(n,m))
    out = []
    for score in r:
        above = sum(size for size,s in zip(sizes,r) if s>score)
        tied = sum(size for size,s in zip(sizes,r) if s==score)
        out.append((slots(above+tied)-slots(above))/tied if tied else Q())
    assert sum(x*y for x,y in zip(sizes,out))==2
    return tuple(out)


def misses(c,r,m=12):
    p = inclusion(c,r,m)
    return sum(c[i+4]*(Q(m,sum(c))-p[i]) for i in range(4))


def gap(c,a,ab,m=12):
    return tuple(y-x for x,y in zip(inclusion(c,a,m),inclusion(c,ab,m)))


def erase(c,delta,sign):
    """Fewest held-out flips to erase the original signed advantage."""
    left = sign*sum(c[i+4]*delta[i] for i in range(4))
    if left<=0:
        return 0
    gains = [sign*delta[i]*(1 if j else -1) for i in range(4) for j in range(2)
             for _ in range(c[i+4*j])]
    for k,g in enumerate(sorted(gains,reverse=True),1):
        left -= g
        if left<=0:
            return k
    raise AssertionError("making every proposal correct must suffice")


def perturb(c,budget):
    def go(i,remaining,v):
        if i==4:
            yield budget-remaining,tuple(c[j]-v[j] for j in range(4))+tuple(
                c[j+4]+v[j] for j in range(4))
            return
        for d in range(-min(remaining,c[i+4]),1+min(remaining,c[i])):
            yield from go(i+1,remaining-abs(d),v+[d])
    yield from go(0,budget,[])


def refit(train,test,sign,budget=10):
    # Supplementary. Cache by the two induced weak orders, never by test labels alone.
    @lru_cache(None)
    def needed(a,ab):
        return erase(test,gap(test,a,ab),sign)
    best = min((used+needed(rank(c,'A'),rank(c,'AB')),used,c)
               for used,c in perturb(train,budget))
    return best if best[0]<=budget else None


def folds(data,order):
    for name in sorted(data):
        other = [v[order]['cells'] for key,v in data.items()
                 if key!=name and key.split('/')[0]==name.split('/')[0]]
        yield name,tuple(map(sum,zip(*other))),tuple(data[name][order]['cells'])


def evaluate(train,test):
    ranks = [rank(train,k) for k in ('A','B','AB')]+[(0,1,1,1),(0,0,0,0),rank(test,'oracle')]
    values = tuple(misses(test,r) for r in ranks)
    assert min(values)==values[-1]
    diff = values[0]-values[2]
    sign = (diff>0)-(diff<0)
    fixed = erase(test,gap(test,ranks[0],ranks[2]),sign)
    joint = refit(train,test,sign)
    return ranks,values+(diff,),fixed,joint


def checks():
    # Directly enumerate every four-row batch and tied top pair. Compare exact
    # per-identity probabilities, and every binary reference perturbation.
    types = (0,0,1,1,1,2,3,3)
    a,ab = (1,1,0,0),(2,0,1,2)
    for r in (a,ab,(0,0,0,0)):
        probs = [Q()]*8
        for batch in combinations(range(8),4):
            scores = {p:sorted((r[types[i]] for i in p),reverse=True)
                      for p in combinations(batch,2)}
            winners = [p for p,x in scores.items() if x==max(scores.values())]
            for p in winners:
                for i in p:
                    probs[i] += Q(1,comb(8,4)*len(winners))
        pred = inclusion((2,3,1,2,0,0,0,0),r,4)
        assert probs==[pred[i] for i in types]
    c = (1,0,1,1,1,3,0,1)
    delta = gap(c,a,ab,4)
    signed = sum(c[i+4]*delta[i] for i in range(4))
    sign = (signed>0)-(signed<0)
    assert sign
    assert erase(c,delta,sign)==min(cost for cost,z in perturb(c,8)
        if sign*sum(z[i+4]*delta[i] for i in range(4))<=0)
    print("Small direct enumeration passed.")


def main():
    checks()
    data = json.loads(Path(__file__).with_name('cells.json').read_text(encoding='utf-8'))
    for order in ('original','reversed'):
        print(order,'A B AB either uniform oracle A-minus-AB | flips fixed, refit<=10 (training count) | A AB ranks')
        rows = []
        show = lambda vals:' '.join(f'{float(v):.6f}' for v in vals)
        for name,train,test in folds(data,order):
            ranks,values,fixed,joint = evaluate(train,test)
            if name.startswith('LLMBar/'):
                rows.append(values)
            print(name,show(values),'|',fixed,joint[:2] if joint else '>10','|',ranks[0],ranks[2])
        print('Main mean',show(sum(col)/len(rows) for col in zip(*rows)))


if __name__ == '__main__':
    main()
