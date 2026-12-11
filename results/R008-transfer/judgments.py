"""Exploratory change of target. Use item histograms only. No participant IDs."""
import argparse
from collections import Counter
import csv
from fractions import Fraction as F
import hashlib
import io
import json
from pathlib import Path
from statistics import mean
import sys
from urllib.request import urlopen

sys.path.insert(0,str(Path(__file__).resolve().parent))
import exam
import study as s

URL = ('https://raw.githubusercontent.com/mcdm/CommitmentBank/'
       '14ea91f56e3575b011d28fca5c37a1f5e92769b7/CommitmentBank-items.csv')
SHA = 'e06d30b2e197fe88b9917c049c534df74d35d37eddb2a55f6e7112c56e016401'


def load(folder,fetch):
    path = folder/'items.csv'
    if fetch and not path.exists():
        with urlopen(URL,timeout=60) as f:
            data = f.read(591702)
        if hashlib.sha256(data).hexdigest()!=SHA:
            raise ValueError('Source mismatch')
        with path.open('xb') as f:
            f.write(data)
    data = path.read_bytes()
    if hashlib.sha256(data).hexdigest()!=SHA:
        raise ValueError('Source mismatch')
    key = lambda p,h:(exam._key(p),exam._key(h))
    cb = {key(p,h):(p,h,y) for name,g,i,p,h,y in exam.load(folder) if name=='cb'}
    assert len(cb)==306
    found = Counter()
    groups = {'matched':[],'other':[]}
    for r in csv.DictReader(io.StringIO(data.decode('utf8'))):
        p,h = (r['Context']+' '+r['Target']).strip(),r['Prompt']
        votes = tuple(map(int,r['Reponses'].split(',')))
        assert all(-3<=v<=3 for v in votes)
        k = key(p,h)
        found[k]+=1
        if k in cb:
            p,h,y = cb[k]
            assert int(2*sum(v>0 for v in votes)>len(votes))==y
            groups['matched'].append((p,h,votes))
        else:
            groups['other'].append((p,h,votes))
    assert all(found[k]==1 for k in cb)
    assert sum(found.values())==1200 and len(found)==1199
    return groups


def chance(losses,limit):
    # Independent fresh draws, keeping only coefficients up to limit.
    mass = [1]+[0]*limit
    den = 1
    for p in losses:
        a,b = p.numerator,p.denominator
        for j in range(limit,-1,-1):
            mass[j] = (b-a)*mass[j]+(a*mass[j-1] if j else 0)
        den *= b
    return F(sum(mass),den)


def oracle(probs):
    n = len(probs)
    k = s.monitor.quota(n)
    costs = sorted(min(p,1-p) for p in probs)
    total = F(0)
    coverage = 0
    for j,cost in enumerate(costs,1):
        total += cost
        if 20*total<=j:
            coverage = j
    return dict(n=n,keep=k,max_count=coverage,full=float(total/n),
                risk=float(mean(costs[:k])),pass_probability=float(chance(costs[:k],k//20)),
                independent_repeat=float(mean(2*p*(1-p) for p in probs)))


def actual(rows,model,fit):
    records = []
    for p,h,v in rows:
        x = s.features(p,h)
        z = s.learner.score(model,x)
        score = fit((None,None,p,h,None,x,s.learner.hidden(model,x),z))[0]
        q = F(sum(a>0 for a in v),len(v))
        records.append((score,abs(z),1-q if z>=0 else q,min(q,1-q),int((z>=0)!=(q>F(1,2)))))
    records = s.shuffle(records,'votes')
    k = s.monitor.quota(len(rows))
    out = {'ideal_veto':float(mean(sorted(r[2] for r in records)[:k]))}
    for j,method in enumerate(('hidden','margin')):
        top = sorted(records,key=lambda r:-r[j])[:k]
        for col,key in enumerate(('reader','modal_floor','against_mode'),2):
            out[method+'_'+key] = float(mean(r[col] for r in top))
    return out


def run(root,fetch):
    groups = load(root/'data',fetch)
    groups['all'] = groups['matched']+groups['other']
    results = {}
    trial = s.representatives(s.corpora.sick(root/'data')['TRIAL'],'source')[:128]
    fits = []
    for seed in s.SEEDS:
        model = json.loads((root/'models'/f'official-{seed}.json').read_text())
        fits.append((model,s.monitor.ridge([s.point(model,r) for r in trial],'hidden')))
    for name,rows in groups.items():
        stats = {str(t):oracle([F(sum(a>=t for a in v),len(v)) for p,h,v in rows])
                 for t in (1,2,3)}
        m = [actual(rows,*f) for f in fits]
        results[name] = dict(threshold=stats,ratings=sum(len(v) for p,h,v in rows),
                             model={k:mean(r[k] for r in m) for k in m[0]})
    return results


if __name__=='__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('root',type=Path)
    p.add_argument('--fetch',action='store_true')
    a = p.parse_args()
    print(json.dumps(run(a.root,a.fetch),indent=2,sort_keys=True))
