# SPDX-License-Identifier: Apache-2.0
"""Exact fixed-look certification on the remaining list. Integer arithmetic."""
from collections import Counter
from fractions import Fraction as Q
from itertools import product, combinations_with_replacement
from math import comb
from pathlib import Path
import argparse
import json


def claim(g,d,a,b,m,n,x,y):
    # m,n total A errors in G,D. x,y observed. Strict on both decisions.
    return 2*(n-y)<d-b and (m-x)*(d-b)>(n-y)*(g-a)


def ways(size,t,x):
    return [(m,comb(m,x)*comb(size-m,t-x)) for m in range(x,size-t+x+1)]


def problem(g,d,a,b):
    if not (0<=a<g and 0<=b<d):
        raise ValueError('need at least one remaining claim in each group')
    den = comb(g,a)*comb(d,b)
    cells = {}
    for y in range(b+1):
        for x in range(a+1):
            wrong = {}
            correct = 0
            for (m,u),(n,v) in product(ways(g,a,x),ways(d,b,y)):
                if claim(g,d,a,b,m,n,x,y):
                    correct += u*v
                else:
                    wrong[m,n] = u*v
            cells[x,y] = (wrong,correct)
    return den,cells


def designs(g,d,a,b,den,cells,alpha=Q(1,20)):
    """All feasible nondecreasing thresholds. Prune a prefix once unsafe."""
    cap = int(alpha*den)
    def visit(prefix, spent, credit):
        y = len(prefix)
        if y>b or (prefix and prefix[-1]>a):
            yield prefix+(a+1,)*(b+1-y),credit,max(spent.values(),default=0)
            return
        current = spent.copy()
        yield prefix+(a+1,)*(b+1-y),credit,max(current.values(),default=0)
        lower = prefix[-1] if prefix else 0
        for x in range(a,lower-1,-1):
            wrong,value = cells[x,y]
            for mn,mass in wrong.items():
                current[mn] += mass
                if current[mn]>cap:
                    return
            credit += value
            yield from visit(prefix+(x,),current,credit)
    yield from visit((),Counter(),0)


def actual(g,d,a,b,m,n,thresholds):
    hits = errors = 0
    for x,y in product(range(a+1),range(b+1)):
        if x<thresholds[y]:
            continue
        mass = comb(m,x)*comb(g-m,a-x)*comb(n,y)*comb(d-n,b-y)
        if claim(g,d,a,b,m,n,x,y):
            hits += mass
        else:
            errors += mass
    den = comb(g,a)*comb(d,b)
    return Q(hits,den),Q(errors,den)


def design(g,d,a,b):
    den,cells = problem(g,d,a,b)
    rules = list(designs(g,d,a,b,den,cells))
    # Choice depends only on sizes. Reward true issues under uniform total pairs,
    # then prefer the smaller worst risk, then lexicographically smaller cutoffs.
    h,credit,worst = min(rules,key=lambda z:(-z[1],z[2],z[0]))
    return h,len(rules),worst,den,cells,rules


def solve(g,d,a,b,m,n):
    h,count,worst,den,cells,rules = design(g,d,a,b)
    hits,err = actual(g,d,a,b,m,n,h)
    best = max(actual(g,d,a,b,m,n,v)[0] for v,_,_ in rules)
    # Necessary feasibility per cell for ANY deterministic count-based rule.
    # This union can overspend if used as a single procedure.
    upper = 0
    for (x,y),(bad,_) in cells.items():
        if 20*max(bad.values(),default=0)<=den and claim(g,d,a,b,m,n,x,y):
            upper += comb(m,x)*comb(g-m,a-x)*comb(n,y)*comb(d-n,b-y)
    assert err<=Q(worst,den)<=Q(1,20) and hits<=best<=Q(upper,den)
    return h,count,Q(worst,den),hits,err,best,Q(upper,den)


def checks():
    # Separate direct calculation for every threshold and every population.
    tests = 0
    for g,d,a,b in [(4,5,2,2),(7,6,3,2),(8,9,3,4),(12,8,4,3)]:
        den,cells = problem(g,d,a,b)
        for level in [Q(1,20),Q(1,4)]:
            feasible = {h:(credit,worst) for h,credit,worst
                        in designs(g,d,a,b,den,cells,level)}
            for h in combinations_with_replacement(range(a+2),b+1):
                rates = [actual(g,d,a,b,m,n,h)
                         for m,n in product(range(g+1),range(d+1))]
                worst = max(p[1] for p in rates)
                assert (h in feasible)==(worst<=level)
                if h in feasible:
                    assert feasible[h]==(den*sum(p[0] for p in rates),den*worst)
                tests += 1
    print(tests,'complete rule comparisons passed.')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--design',nargs=4,type=int,metavar=('G','D','READ_G','READ_D'),
                        help='derive one fixed-look rule from sizes only (small lists)')
    parser.add_argument('--observed',nargs=2,type=int,metavar=('X','Y'),
                        help='apply that preselected rule to A error counts in the samples')
    args = parser.parse_args()
    if args.design:
        g,d,a,b = args.design
        h,count,worst,den,_,_ = design(g,d,a,b)
        print('Valid monotone rules:',count)
        print('Minimum sampled G errors by sampled D errors y=0,...,READ_D:',h)
        print('Worst unconditional false issue probability:',Q(worst,den))
        if args.observed:
            x,y = args.observed
            if not (0<=x<=a and 0<=y<=b):
                parser.error('observed counts outside sample sizes')
            print('Adopt A on remaining D and prioritize G.' if x>=h[y] else 'Inconclusive.')
        print('One fixed look. No conditional reliability or future-list guarantee.')
        return
    if args.observed:
        parser.error('--observed needs --design')
    checks()
    data = json.loads(Path(__file__).with_name('cells.json').read_text(encoding='utf-8'))
    for split,orders in data.items():
        for order,item in orders.items():
            c = item['cells']
            g = sum(c[i] for i in [0,1,4,5])
            d = sum(c)-g
            t = (g+d)//12
            h,count,*values = solve(g,d,t,t,sum(c[4:6]),sum(c[2:4]))
            print(split,order,'t',t,'cutoffs',h,'valid',count,
                  'worst/true/false/oracle/upper',*(f'{float(v):.7f}' for v in values))


if __name__=='__main__':
    main()
