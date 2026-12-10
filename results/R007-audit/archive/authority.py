# SPDX-License-Identifier: Apache-2.0
"""Exploratory authority change. Exact finite batch expectations and zero-error tails."""
from fractions import Fraction as Q
from itertools import combinations
from math import comb
from pathlib import Path
import json
import runpy

HERE = Path(__file__).resolve().parent
transfer = runpy.run_path(str(HERE/'transfer.py'))
A = (0,0,1,1)


def clean(c, ranks, flip, k=2, m=12):
    """Count clean outcomes by the last audited tier. Correct every audited row."""
    assert 1<=k<=m<=sum(c)
    sizes = [c[i]+c[i+4] for i in range(4)]
    good = [c[i+4*flip[i]] for i in range(4)]
    total = Q()
    for cut in set(ranks):
        above = sum(n for n,r in zip(sizes,ranks) if r>cut)
        low_good = sum(n for n,r in zip(good,ranks) if r<cut)
        tied = sum(n for n,r in zip(sizes,ranks) if r==cut)
        tie_good = sum(n for n,r in zip(good,ranks) if r==cut)
        for h in range(min(k,above+1)):
            a = k-h
            for u in range(min(m-k,tie_good)+1):
                # Select h higher rows, u unaudited good ties, a other ties
                # for audit and only good rows below. Charge uniform tie odds.
                total += Q(comb(above,h)*comb(tie_good,u)*comb(tied-u,a)
                           *comb(low_good,m-k-u),comb(u+a,a))
    return total/comb(sum(c),m)


def decide(train,mask):
    # Learn which binary choice to make, then audit the highest residual risks.
    risks = []
    for i in range(4):
        cells = [j for j in range(4) if j&mask==i&mask]
        w = sum(train[j+4] for j in cells)+1
        g = sum(train[j] for j in cells)+1
        risks.append(Q(w,w+g))
    return tuple(min(p,1-p) for p in risks),tuple(int(p>Q(1,2)) for p in risks)


def metrics(c,r,flip,m=12):
    p = transfer['inclusion'](c,r,m)
    u = [Q(m,sum(c))-x for x in p]
    fixes = sum(u[i]*c[i+4]*flip[i] for i in range(4))
    harms = sum(u[i]*c[i]*flip[i] for i in range(4))
    missed = sum(u[i]*c[i+4] for i in range(4))-fixes+harms
    chance = clean(c,r,flip,2,m)
    assert 1-chance<=missed<=(m-2)*(1-chance)
    return missed,fixes,harms,chance


def brute():
    # Labeled enumeration over batches, tie lotteries and every budget.
    rows = [(0,0),(0,1),(1,1),(1,0),(2,0),(2,1),(3,1),(3,1)]
    c = [rows.count((i,w)) for w in range(2) for i in range(4)]
    for rank in [A,(0,0,0,0),(2,1,1,0)]:
        for flip in [(0,0,0,0),A,(1,0,1,1)]:
            for k in range(1,6):
                safe = Q()
                for batch in combinations(range(8),5):
                    scores = {p:sorted([rank[rows[i][0]] for i in p],reverse=True)
                              for p in combinations(batch,k)}
                    best = max(scores.values())
                    eligible = [p for p,v in scores.items() if v==best]
                    safe += Q(sum(all(rows[i][1]==flip[rows[i][0]] for i in batch if i not in p)
                                  for p in eligible),len(eligible))
                assert safe/comb(8,5)==clean(c,rank,flip,k,5)
    print("45 direct checks passed.")


def priority_radius(c):
    """Minimal flips making the observed strict ordering weakly reverse."""
    x,y = sum(c[4:6]),sum(c[2:4])  # A errors on agreement and disagreement
    g,d = x+sum(c[:2]),y+sum(c[6:])
    sign = (x*d>y*g)-(x*d<y*g)
    radius = min(abs(i-x)+abs(j-y) for i in range(g+1) for j in range(d+1)
                 if sign*(i*d-j*g)<=0)
    return x,g,y,d,radius


def main():
    brute()
    data = json.loads((HERE/'cells.json').read_text(encoding='utf-8'))
    for order in ['original','reversed']:
        print(order,'rule | misses fixes introduced P(clean) reads-for-95% | flip mask')
        macro = {}
        for name,train,c in transfer['folds'](data,order):
            wrong,correct = sum(c[6:]),sum(c[2:4])
            print(name,'A objections (wrong,correct)',wrong,correct,
                  'flips to tie or reverse',(abs(wrong-correct)+1)//2)
            print('A errors / agreement, errors / disagreement, priority radius',
                  *priority_radius(c))
            if name.startswith('LLMBar/'):
                learned,action = decide(train,2)
                assert action==A and learned[0]>learned[2]
            for label,(r,flip) in [('pass',(A,(0,)*4)),('adopt',(A,A)),
                                   ('A-uniform',((0,)*4,A)),('agree-first',((1,1,0,0),A)),
                                   ('fit-A',decide(train,2)),('fit-AB',decide(train,3))]:
                values = metrics(c,r,flip)
                need = next(k for k in range(1,13) if clean(c,r,flip,k)>=Q(19,20))
                if name.startswith('LLMBar/'):
                    macro.setdefault(label,[]).append(values)
                print(label,*(f'{float(x):.8g}' for x in values),need,flip)
        for label,rows in macro.items():
            print('main',label,*(f'{float(sum(x)/len(rows)):.8g}' for x in zip(*rows)))


if __name__=='__main__':
    main()
