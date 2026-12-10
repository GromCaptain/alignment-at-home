# SPDX-License-Identifier: Apache-2.0
"""Exact expected audit outcomes. Run python replay.py with the bundled counts."""
import json
from fractions import Fraction as Q
from itertools import combinations
from math import comb
from pathlib import Path
import runpy

HERE = Path(__file__).resolve().parent
tables = runpy.run_path(str(HERE/'tables.py'))['tables']

RULES = ('uniform','either','A','B','split')


def flag(i,rule):
    a,b = bool(i&2),bool(i&1)
    return {'uniform':a or b,'either':a or b,'A':a,'B':b,'split':a!=b}[rule]


def divide(x,y):
    return Q(x,y) if y else Q(0)


def replay(cells, rule, n=12, k=2):
    """Uniform uses the same hold set as either, with no sampling priority."""
    N = sum(cells)
    assert 0 <= k <= n <= N
    H = sum(v for i,v in enumerate(cells) if flag(i,rule))
    high_reads = (Q(k*H,N) if rule == 'uniform' else
                  Q(sum(min(k,j)*comb(H,j)*comb(N-H,n-j)
                        for j in range(n+1)),comb(N,n)))
    high,low = divide(high_reads,H),divide(k-high_reads,N-H)
    read = [v*(high if flag(i,rule) else low) for i,v in enumerate(cells)]
    left = [Q(n*v,N)-r for v,r in zip(cells,read)]
    assert sum(read) == k and min(left) >= 0
    missed = sum(left[4:])
    held_wrong = sum(left[i] for i in range(4,8) if flag(i,rule))
    held_ok = sum(left[i] for i in range(4) if flag(i,rule))
    return dict(reads=Q(k),corrected=sum(read[4:]),pass_misses=missed,
                pass_false_concordance_misses=left[4],hold_misses=missed-held_wrong,
                wrong_held=held_wrong,correct_delayed=held_ok,total_held=held_wrong+held_ok)


def summary(cells):
    n = sum(cells)
    e = sum(cells[4:])
    both,b_only,a_only,_ = cells[4:]
    # Here b_only and a_only name objections, not endorsements.
    p = Q(both+b_only,e) if e else None
    q = Q(both+a_only,e) if e else None
    return dict(n=n,wrong=e,false_concordance=both,
                A_endorse_given_wrong=p,B_endorse_given_wrong=q,
                joint_given_wrong=Q(both,e) if e else None,
                product_given_wrong=p*q if e else None,
                expected_wrong_per_12=Q(12*e,n),
                policies={rule:replay(cells,rule) for rule in RULES})


def brute(items,rule):
    """Independent check over every 12-subset and every tied best pair."""
    batches = list(combinations(range(len(items)),12))
    totals = [Q(0)]*8
    for batch in batches:
        priority = {j for j in batch if flag(items[j],rule)}
        wrong = {j for j in batch if items[j]>=4}
        both = {j for j in batch if items[j]==4}
        pairs = [set(pair) for pair in combinations(batch,2)
                 if rule == 'uniform' or len(priority.intersection(pair))==min(2,len(priority))]
        for pair in pairs:
            held = priority-pair
            outcomes = [2,len(wrong & pair),len(wrong-pair),len(both-pair),
                        len(wrong-pair-held),len(wrong & held),len(held-wrong),len(held)]
            for i,v in enumerate(outcomes):
                totals[i] += Q(v,len(batches)*len(pairs))
    return totals


def main():
    for items in [list(range(8))+[0,4,3,7,1], [4]*13,[7]*13,[4]*12+[5]]:
        for rule in RULES:
            assert list(replay([items.count(i) for i in range(8)],rule).values()) == brute(items,rule)
    current = tables()
    assert current == json.loads((HERE/'cells.json').read_text(encoding='utf-8'))
    out = {}
    print('split order wrong/n both/e product | pass misses per 12: uniform either A B split')
    for s,orders in current.items():
        out[s] = {}
        for name,table in orders.items():
            r = summary(table['cells'])
            out[s][name] = r
            print(s,name,f"{r['wrong']}/{r['n']}",f"{r['false_concordance']}/{r['wrong']}",
                  round(float(r['product_given_wrong']),3) if r['wrong'] else '-',
                  *(f"{float(v['pass_misses']):.3f}" for v in r['policies'].values()))
    assert json.loads(json.dumps(out,default=str)) == json.loads(
        (HERE/'results.json').read_text(encoding='utf-8'))
    print('All exact outcomes match results.json.')


if __name__ == '__main__':
    main()
