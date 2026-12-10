# SPDX-License-Identifier: Apache-2.0
"""Rebuild aggregate counts from pinned LLMBar files, retaining no free text."""
import argparse
import hashlib
import json
from collections import Counter
from pathlib import Path
from urllib.request import urlopen

REV = '900616bff90b6c6c8e1681f7d079250637c55992'
BASE = 'https://raw.githubusercontent.com/princeton-nlp/LLMBar/' + REV + '/'
HERE = Path(__file__).resolve().parent
SPLITS = ['CaseStudy/Base_9', 'CaseStudy/Base_10', 'LLMBar/Natural'] + [
    'LLMBar/Adversarial/' + name for name in ['GPTInst','GPTOut','Manual','Neighbor']]
MODELS = ['ChatGPT','GPT-4','PaLM2']


def fail_if(test, msg):
    if test:
        raise ValueError(msg)


def winning_vote(row, swap):
    results = row.get('results') or []
    fail_if(len(results) > 1, 'Multiple archived result records')
    vote = ((results[-1] if results else {}).get('swap = ' + str(swap)) or {}).get('winner')
    if vote is None:
        return 0
    fail_if(vote not in ('1','2'), 'Unknown non-null winner encoding')
    return int(vote)


def project(root):
    hashes = {}
    def get(path):
        if root:
            data = (root / path).read_bytes()
        else:
            with urlopen(BASE + path, timeout=60) as response:
                data = response.read()
        hashes[path] = hashlib.sha256(data).hexdigest()
        return json.loads(data)

    counts = {}
    for split in SPLITS:
        prefix = 'Dataset/' + split + '/'
        source = get(prefix + 'dataset.json')
        fail_if(any(type(row['label']) is not int or row['label'] not in (1,2)
                    for row in source), 'Invalid reference in ' + split)
        votes = []
        for model in MODELS:
            log = get(prefix + 'evaluators/' + model + '/Vanilla/result.json')
            fail_if(len(log) != len(source), 'Log length mismatch in ' + split + model)
            for idx, (a,b) in enumerate(zip(source,log)):
                fail_if(any(a[k] != b[k] for k in ('input','output_1','output_2','label')),
                        f'Aligned record mismatch: {split} {model} {idx}')
            votes.append([(winning_vote(row, False), winning_vote(row, True)) for row in log])
        freq = Counter((row['label'], *(v[i][s] for s in (0,1) for v in votes))
                       for i,row in enumerate(source))
        counts[split] = [list(key)+[n] for key,n in sorted(freq.items())]
        print(split, len(source), 'aligned rows')
    return dict(revision=REV, sha256=hashes, models=MODELS,
                columns=['label','P','A','B','P_rev','A_rev','B_rev','count'],
                counts=counts)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument('--root',type=Path,help='local LLMBar repository with original file bytes')
    source.add_argument('--online',action='store_true',help='read the pinned public files')
    parser.add_argument('--write',type=Path,help='create a new JSON file instead of verifying')
    args = parser.parse_args()
    obj = project(args.root)
    if args.write:
        with args.write.open('x',encoding='utf-8',newline='\n') as out:
            json.dump(obj,out,separators=(',',':'),sort_keys=True)
            out.write('\n')
    else:
        fail_if(obj != json.loads((HERE/'counts.json').read_text(encoding='utf-8')),
                'Checksum, schema or count mismatch')
        print('All checksums and joint counts reproduced.')


if __name__ == '__main__':
    main()
