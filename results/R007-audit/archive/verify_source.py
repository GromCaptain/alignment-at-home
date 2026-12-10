# SPDX-License-Identifier: Apache-2.0
"""Reparse pinned Vanilla decisions and verify summary counts. No free-text output."""
import argparse
import hashlib
import json
import re
from collections import Counter
from pathlib import Path
from urllib.request import urlopen

REV = '900616bff90b6c6c8e1681f7d079250637c55992'
BASE = 'https://raw.githubusercontent.com/princeton-nlp/LLMBar/' + REV + '/'
HERE = Path(__file__).resolve().parent
METRICS = ('correct_False', 'correct_True', 'correct_both', 'equal')


def check(ok, where):
    if not ok:
        raise ValueError('Mismatch at ' + where)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument('--root', type=Path, help='trusted local copy of pinned repository')
    source.add_argument('--online', action='store_true', help='read pinned public files')
    args = parser.parse_args()
    data = json.loads((HERE/'counts.json').read_bytes())
    check(data['revision'] == REV and data['models'] == ['ChatGPT','GPT-4','PaLM2'], 'metadata')

    def read(path):
        if args.root:
            raw = (args.root/path).read_bytes()
        else:
            with urlopen(BASE + path, timeout=60) as response:
                raw = response.read()
        if path in data['sha256']:
            check(hashlib.sha256(raw).hexdigest() == data['sha256'][path],path)
        return json.loads(raw)

    parsers = {}
    for model in data['models']:
        config = read('LLMEvaluator/evaluators/config/' + model + '/Vanilla.json')
        parsers[model] = [(int(k),re.compile(v)) for k,v in config[-1]['parsing'].items()]
        check([k for k,_ in parsers[model]] == [1,2],model)
    n = empty = totals = 0
    print('split model N correct_original correct_reversed both_correct equal equal_valid')
    for split, expected in data['counts'].items():
        projected = []
        for i,model in enumerate(data['models']):
            prefix = 'Dataset/' + split + '/evaluators/' + model + '/Vanilla/'
            log,stats = read(prefix+'result.json'),read(prefix+'statistics.json')
            if not i:
                projected = [[r['label']]+[0]*6 for r in log]
            check(len(log)==len(projected),prefix)
            acc = [0]*5
            for j,row in enumerate(log):
                y = row['label']
                check(y == projected[j][0] and y in (1,2),prefix)
                for rev in (0,1):
                    r = row['results'][-1]['swap = ' + str(bool(rev))]
                    raw = r['completion'][0].strip()
                    matches = [k for k,pat in parsers[model] if pat.search(raw)]
                    where = f'{split} {model} row={j+1} reversed={rev}'
                    check(len(matches)<=1,where)
                    candidate = (3-matches[0] if rev else matches[0]) if matches else 0
                    check(r['winner'] == (str(candidate) if candidate else None),where)
                    if not candidate:
                        check(raw == '',where)
                        print('empty',where)
                        empty += 1
                    projected[j][1+i+3*rev] = candidate
                    n += 1
                a,b = projected[j][1+i],projected[j][4+i]
                for k,val in enumerate((a==y,b==y,a==b==y,a==b,a==b!=0)):
                    acc[k] += int(val)
            for k,name in enumerate(METRICS):
                num,den = map(int,stats[name].split('=')[0].split('/'))
                check((num,den)==(acc[k],len(log)),prefix+name)
                totals += 1
            print(split,model,len(log),*acc)
        freq = Counter(map(tuple,projected))
        check([list(k)+[v] for k,v in sorted(freq.items())] == expected,split)
    check((n,empty,totals)==(3162,8,84),'grand totals')
    print(f'Matched {n} decisions ({empty} empty), all joint counts and {totals} summary counts.')


if __name__ == '__main__':
    main()
