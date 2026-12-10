# SPDX-License-Identifier: Apache-2.0
"""Replay the frozen R007 pilot. Python 3.10+ standard library, offline."""
import json
import re
import runpy
from collections import Counter
from fractions import Fraction as Q
from itertools import combinations
from pathlib import Path

HERE = Path(__file__).resolve().parent
PACKET = runpy.run_path(str(HERE / 'packet.py'))


def exact(summary, extra=''):
    """Direct baseline. Reads only the text a reviewer received."""
    numbers = list(map(int, re.findall(r'-?\d+', summary)))
    if summary.startswith('lines'):
        values = [None if v.strip() == '?' else int(v)
                  for v in summary.split('[')[1].split(']')[0].split(',')]
        if extra:
            i, v = map(int, re.findall(r'-?\d+', extra))
            assert values[i-1] in (None, v)
            values[i-1] = v
        subtotal = sum(v for v in values if v is not None)
        feasible = [subtotal] if None not in values else range(subtotal-9, subtotal+10)
        answers = {s == numbers[-1] for s in feasible}
    else:
        rounded, floor = numbers
        observed = int(extra.split()[-1]) if extra.startswith('numerator') else None
        possible = [k for k in range(2001) if (k+10)//20 == rounded
                    and (observed is None or k == observed)]
        answers = {k >= 20*floor for k in possible}
    return {frozenset({True}):'C', frozenset({False}):'W',
            frozenset({True,False}):'U'}[frozenset(answers)]


def records():
    rows = PACKET['build']()
    decisions = json.loads((HERE/'decisions.json').read_text(encoding='utf-8'))
    for arm, blocks in decisions.items():
        assert len(blocks) == 2 and all(len(b.split()) == 12 for b in blocks)
        for r, code in zip(rows, ' '.join(blocks).split(), strict=True):
            assert code in ('Cc','Ww','Uc','Uw')
            r[arm] = code
    for r in rows:
        t = r['target_reader']
        r['T'] = r[t+'2']
        r['R'] = r[('B' if t=='A' else 'A')+'2']
        r['panel'] = r['A1'][0] if r['A1'][0] == r['B1'][0] else 'U'
        r['label'] = 'C' if r['truth'] else 'W'
        assert exact(r['summary'], r['target']) == r['label']
        assert (exact(r['summary'])=='U') == r['open']
        assert exact(r['summary'], r['repeat']) == exact(r['summary'])
    return rows


def scoring(rows, arm):
    out = Counter()
    for r in rows:
        code = r[arm]
        extra = r['target'] if (arm=='T' or (arm.endswith('2') and
                  arm[0]==r['target_reader'])) else ''
        warranted = exact(r['summary'], extra)
        out['certain-right'] += int(code[0]==r['label'] and code[0]==warranted)
        out['unsupported'] += int(code[0]!='U' and code[0]!=warranted)
        out['unresolved'] += int(code[0]=='U')
        out['wrong-prediction'] += int(code[1] != r['label'].lower())
        if arm in ('T','R','A2','B2'):
            who = (arm[0] if arm[-1]=='2' else (r['target_reader']
                   if arm=='T' else ('B' if r['target_reader']=='A' else 'A')))
            old = r[who+'1'][1] == r['label'].lower()
            new = code[1] == r['label'].lower()
            out['fixed'] += int(new and not old)
            out['introduced'] += int(old and not new)
    return tuple(out[k] for k in ('certain-right','unsupported','unresolved',
                                 'wrong-prediction','fixed','introduced'))


def audited(rows, rank, decision=None, hold_unknown=False):
    pairs = list(combinations(range(len(rows)), 2))
    # Sorting the pair of ranks selects the two highest priority tiers.
    scores = [tuple(sorted([rank(rows[i]),rank(rows[j])], reverse=True)) for i,j in pairs]
    best = max(scores)
    eligible = [p for p,s in zip(pairs,scores) if s == best]
    total = [0,0,0]
    for audits in eligible:
        held = {i for i in range(len(rows)) if i in audits or (decision and
                (decision(rows[i]) == 'W' or (hold_unknown and decision(rows[i]) == 'U')))}
        misses = sum(not r['truth'] for i,r in enumerate(rows) if i not in held)
        delay = sum(r['truth'] for i,r in enumerate(rows) if i in held)
        total = [x+y for x,y in zip(total,[misses,delay,int(misses>0)])]
    return tuple(Q(v,len(eligible)) for v in total)


def policies(rows):
    def votes(r):
        x,y = r['A1'][1],r['B1'][1]
        return int(x!=y),int(x=='w')+int(y=='w')
    table = {}
    for name,rank in [('disagreement',votes),('uniform',lambda r:0),
                      ('A1',lambda r:'CUW'.index(r['A1'][0])),
                      ('target',lambda r:'CUW'.index(r['T'][0]))]:
        table['audit '+name] = audited(rows,rank)
    for arm in ('panel','R','T'):
        dec = lambda r:r[arm][0]
        for hold in (False,True):
            table[arm+(' hold U' if hold else ' release U')] = audited(
                rows,lambda r:'CWU'.index(dec(r)),dec,hold)
    return table


def shift():
    """Separate matched stress test. Same disclosures and votes in both worlds."""
    rows = []
    for i in range(12):
        first_three = (18+i,-7,4)
        total = sum(first_three)
        flag = i < 4
        # Two pre-specified imputations for the missing fourth line.
        votes = [total==sum(first_three)+v for v in (0,-int(flag))]
        rows.append(dict(flag=flag,disagree=votes[0]!=votes[1]))
    for name, errors in [('flagged',range(4)),('approved',range(4,8))]:
        for i,r in enumerate(rows):
            actual_fourth = -int(i in errors)
            r['truth'] = actual_fourth == 0
        a = audited(rows,lambda r:int(r['disagree']))
        b = audited(rows,lambda r:0)
        strong = audited(rows,lambda r:int(not r['truth']))
        assert a[0]==(2 if name=='flagged' else 4) and b[0]==Q(10,3) and strong[0]==2
        print('shift',name, 'disagreement / uniform / raw-field',a,b,strong)


def main():
    rows = records()
    assert len({r['id'] for r in rows})==24
    assert all(r['A1']==r['B1'] for r in rows)
    assert scoring(rows,'T')==(24,0,0,0,11,0)
    for name,block in [('ledger',rows[:12]),('percentage',rows[12:])]:
        print('\n',name,'(established correctly, unsupported certainty, U, wrong guesses, fixes, new errors)')
        for subset,group in [('ambiguous',[r for r in block if r['open']]),
                             ('control',[r for r in block if not r['open']])]:
            for arm in ('A1','B1','A2','B2','T','R'):
                print(subset,arm,*scoring(group,arm))
        print('Policy | expected misses | correct delays | probability of any miss')
        for k,v in policies(block).items():
            print(k,*map(str,v),sep=' | ')
    shift()


if __name__ == '__main__':
    main()
