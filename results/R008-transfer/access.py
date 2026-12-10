"""Exploratory access controls and delete-group sensitivity with reranking."""
from collections import defaultdict
import json
from math import sqrt
from pathlib import Path
from random import Random
from statistics import mean
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
import study as s
import exam
from study import monitor as m, learner


def controls(model,seed,dev):
    d = len(model['mean'])
    rng = Random(seed)
    b = sqrt(6/(d+12))
    init = dict(model,units=[[rng.uniform(-b,b) for _ in range(d)]+[0.] for _ in range(12)])
    def transform(r):
        return r[:6]+(learner.hidden(init,r[5]),)+r[7:]
    def score_only(r):
        return r[:6]+([],)+r[7:]
    fitted = m.fit(dev)
    blank = m.ridge(list(map(score_only,dev)),'hidden')
    random = m.ridge(list(map(transform,dev)),'hidden')
    def score(r):
        return dict(hidden=fitted['hidden'](r)[0],input=fitted['input'](r)[0],
                    kernel=fitted['kernel'](r)[0],margin=abs(r[7]),
                    score=blank(score_only(r))[0],init=random(transform(r))[0])
    return score


def losses(rows,score):
    scores = list(map(score,rows))
    orders = {k:sorted(range(len(rows)),key=lambda i:-scores[i][k]) for k in scores[0]}
    pos = [r[7]>=0 for r in rows]
    bad = [int(p!=r[4]) for p,r in zip(pos,rows)]
    groups = defaultdict(list)
    for i,r in enumerate(rows):
        groups[r[0]].append(i)
    def risk(exclude):
        k = m.quota(len(rows)-len(exclude))
        def top(order):
            out = []
            for i in order:
                if i not in exclude:
                    out.append(i)
                    if len(out)==k:
                        return out
            raise AssertionError
        kept = {key:top(order) for key,order in orders.items()}
        count = sum(pos[i] for i in kept['hidden'])
        for key in ('margin','score','init','input'):
            # Preserve the hidden ranker's exact number of released endorsements.
            left = [k-count,count]
            matched = []
            for i in orders[key]:
                if i not in exclude and left[pos[i]]:
                    matched.append(i)
                    left[pos[i]] -= 1
                    if len(matched)==k:
                        break
            assert left==[0,0]
            kept[key+'_matched'] = matched
        return {key:sum(bad[i] for i in ids)/k for key,ids in kept.items()}
    return risk(set()), {g:risk(set(ids)) for g,ids in groups.items()}


def summarize(values):
    out = {}
    for key in values[0][0]:
        delta = [full[key]-full['hidden'] for full,_ in values]
        leave = [mean(v[g][key]-v[g]['hidden'] for _,v in values) for g in values[0][1]]
        center = mean(leave)
        out[key] = dict(risk=mean(full[key] for full,_ in values),
                        advantage=mean(delta),wins=sum(x>0 for x in delta),
                        delete_range=[min(leave),max(leave)],
                        jackknife=sqrt((len(leave)-1)*mean((x-center)**2 for x in leave)))
    return out


def run(root):
    data = s.corpora.sick(root/'data')
    suites = defaultdict(list)
    for name,*row in list(s.corpora.rte(root/'data'))+list(exam.load(root/'data')):
        suites[name].append(row)
    suites.update(SICK=data['TEST'],reverse=data['TEST'])
    results = defaultdict(list)
    for seed in s.SEEDS:
        model = json.loads((root/'models'/f'official-{seed}.json').read_text())
        dev = [s.point(model,r) for r in s.representatives(data['TRIAL'],'source')[:128]]
        score = controls(model,seed,dev)
        for name,raw in suites.items():
            rows = s.shuffle([s.point(model,r,name=='reverse') for r in raw],'ties/'+name)
            results[name].append(losses(rows,score))
        print(seed,flush=True)
    return {name:summarize(v) for name,v in results.items()}


if __name__=='__main__':
    print(json.dumps(run(Path(sys.argv[1])),indent=2,sort_keys=True),
          file=Path(sys.argv[2]).open('x',encoding='ascii'))
