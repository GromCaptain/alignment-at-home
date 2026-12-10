# SPDX-License-Identifier: Apache-2.0
"""Cross-check routing across implementations, missing votes and a source statistic."""
from collections import Counter
from fractions import Fraction as Q
from itertools import product
from pathlib import Path
import json
import runpy

HERE = Path(__file__).resolve().parent


def kappa(rows,mode):
    tab = Counter()
    for gold,p,a,b,pr,ar,br,n in rows:
        if mode=='drop' and not b:
            continue
        tab[gold,int(b==1) if mode=='stored' else b] += n
    total = sum(tab.values())
    agree = sum(n for (y,z),n in tab.items() if y==z)
    chance = sum(n*m for (y,z),n in tab.items() for (u,v),m in tab.items() if y==v)
    return Q(total*agree-chance,total**2-chance)


def main():
    read = lambda name:json.loads((HERE/name).read_text(encoding='utf-8'))
    code = lambda name:runpy.run_path(str(HERE/(name+'.py')))
    rows = read('counts.json')['counts']
    natural = rows['LLMBar/Natural']
    assert [kappa(natural,m) for m in ['stored','separate','drop']]==[
        Q(363,2038),Q(141,251),Q(99,169)]
    tr,paired,seq = map(code,['transfer','order','selective'])
    data = read('cells.json')
    basic = read('results.json')
    summaries = list(seq['results'](data))
    assert len(summaries)==42
    for reverse,order in enumerate(['original','reversed']):
        for name,train,c in tr['folds'](data,order):
            assert c==paired['cells'](rows[name],reverse,False,reverse)
            u,a,ab,aa,best_a,best_ab,best_aa = paired['evaluate'](rows,name,reverse,reverse)
            assert [u,a,ab,best_ab]==[tr['misses'](c,r) for r in (
                (0,)*4,tr['rank'](train,'A'),tr['rank'](train,'AB'),tr['rank'](c,'oracle'))]
            for z in summaries:
                if z['order']==order and z['held']==name:
                    assert (z['none'],z['full'])==(a,ab)
                    if z['cost']==0:
                        assert z['misses']==ab
            policies = basic[name][order]['policies']
            for r,key in [((0,)*4,'uniform'),((0,1,1,1),'either'),((0,0,1,1),'A'),
                          ((0,1,0,1),'B'),((0,1,1,0),'split')]:
                assert tr['misses'](c,r)==Q(policies[key]['pass_misses'])
            if not name.startswith('LLMBar/'):
                continue
            # Enumerate both possible objection bits for every absent B vote.
            known = [0]*8
            missing = []
            for row in rows[name]:
                p,a1,b = row[1+3*reverse:4+3*reverse]
                assert p and a1
                index = 4*(p!=row[0])+2*(a1!=p)
                if b:
                    known[index+(b!=p)] += row[-1]
                else:
                    missing += [index]*row[-1]
            gaps = []
            for bits in product(range(2),repeat=len(missing)):
                alt = known.copy()
                for j,v in zip(missing,bits):
                    alt[j+v] += 1
                gaps.append(tr['misses'](alt,(0,1,1,1))-tr['misses'](alt,(0,0,1,1)))
            assert min(gaps)>0
            print(name,order,'either minus A, all missing completions',
                  *(f'{float(v):.7f}' for v in [min(gaps),max(gaps)]))
    print("Source statistic, missing cases and exact policy cross-checks passed.")


if __name__=='__main__':
    main()
