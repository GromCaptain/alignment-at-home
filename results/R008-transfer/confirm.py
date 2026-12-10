"""Within-source confirmation and exact random tie comparison."""
from collections import Counter
from fractions import Fraction as F
import hashlib
from math import comb
from pathlib import Path
from statistics import mean
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
import replication as rep
import study as s
from report import HERE,read,pct,table
from score_panel import keep,ties


def support(root,rows,d):
    dev = s.representatives(s.corpora.sick(root/'data')['TRIAL'],'source')[:128]
    raw,hidden = [],[]
    for seed in s.SEEDS:
        model = read(root/'models'/f'official-{seed}.json')
        fit = s.monitor.ridge([s.point(model,r) for r in dev],'hidden')
        logits,trust = [],[]
        for (_,g,i,p,h,_),x in zip(rows,d,strict=True):
            r = s.point(model,(g,i,p,h,0))
            z = r[7]
            q = min(1.,max(0.,fit(r)[0]))
            logits.append(z if x>0 else -z)
            trust.append(q if (x>0)==(z>=0) else 1-q)
        raw.append(logits)
        hidden.append(trust)
    return list(map(mean,zip(*raw))),list(map(mean,zip(*hidden)))


def distribution(scores,bad):
    selected = keep(scores)
    cut = scores[selected[-1]][1]
    pool = [bad[i] for i,r in enumerate(scores) if r[1]==cut]
    fixed = [bad[i] for i,r in enumerate(scores) if r[1]>cut]
    t,e,k = len(pool),sum(pool),len(selected)-len(fixed)
    return {sum(fixed)+j:F(comb(e,j)*comb(t-e,k-j),comb(t,k))
            for j in range(max(0,k+e-t),min(k,e)+1)}


def run(root):
    rows = rep.batch(root/'data')
    assert hashlib.sha256(rep.panel.questions(rows).encode('ascii')).hexdigest()==(
        'c2eaded5fcd23a7a29a69645c03bb103c8da980ddd59c4f29ede85957706ecf1')
    d,e,f = read(HERE/'reviews.json')
    assert len(d)==len(e)==len(f)==len(rows)==614
    assert all(type(x)==int and 1<=abs(x)<=5 for x in d)
    assert all(type(x)==int and 50<=abs(x)<=100 for x in e)
    assert all(type(x)==int and 0<=x<=100 for x in f)
    y = [r[-1] for r in rows]
    bad = [int((x>0)!=v) for x,v in zip(d,y)]
    high = {i for i,x in enumerate(d) if abs(x)==5}
    misses = {i for i in high if bad[i]}
    raw,hidden = support(root,rows,d)
    checks = dict(logit=raw,hidden=hidden,
                  independent=[abs(b) if a*b>0 else 100-abs(b) for a,b in zip(d,e)],
                  review=f,positive=[x>0 for x in d],negative=[x<0 for x in d])
    base = [(x>0,(abs(x),)) for x in d]
    queues = {'D':base}
    for name,q in checks.items():
        queues['D then '+name] = [(x>0,(abs(x),z)) for x,z in zip(d,q)]
        queues[name+' alone'] = [(x>0,(z,)) for x,z in zip(d,q)]
    queues['E replaces D'] = [(x>0,(abs(x),)) for x in e]
    null = distribution(base,bad)
    assert sum(null.values())==1
    result = []
    for name,scores in queues.items():
        loss = [int(v!=r[0]) for v,r in zip(y,scores)]
        chosen = set(keep(scores))
        errors = sum(loss[i] for i in chosen)
        yes = [i for i in chosen if scores[i][0]]
        result.append([name,errors,pct(errors/len(chosen)),len(yes),sum(loss[i] for i in yes),
                       len(high-chosen),len(misses-chosen),*ties(scores,loss)])
    wrong = result[0][1]
    proposed = result[1][1]
    threshold = min(24,wrong-5)
    freq = Counter((bad[i],int((e[i]>0)!=y[i]),int(f[i]<50)) for i in range(len(d)))
    return '\n\n'.join(['# Confirmation counts','[Protocol and interpretation](confirmation.md)',
        f"{sum(y)} positives. D misses {sum(bad)}, including {len(misses)} of {len(high)} "
        f"at confidence five. E misses {sum(int((x>0)!=v) for x,v in zip(e,y))}. "
        "All rows keep 492 of 614. Only the last changes D answers. High deferred and "
        "Caught count deferred D level-five items and mistakes. Yes and False count released "
        "endorsements and mistakes among them. Tied and Slots describe the cutoff. Low and "
        "High bound kept errors. Chance is percent passing with random ties.",
        table(['Rule','Wrong','Risk','Yes','False','High deferred','Caught','Tied','Slots','Low','High','Chance'],result),
        f"Primary needs at most {threshold} errors. Observed {proposed}. "
        f"Uniform D ties alone do as well or better with probability "
        f"{pct(sum(p for j,p in null.items() if j<=proposed))}%. "
        "Exact probabilities follow. This randomizes order within a fixed panel.",
        table(['Errors','Probability'],sorted(null.items())),
        'F counts as challenging D only below 50 here. This diagnostic uses no threshold in the ranking.',
        table(['D wrong','E wrong','F challenges','Count'],[list(k)+[v] for k,v in sorted(freq.items())])])+'\n'


if __name__=='__main__':
    print(run(Path(sys.argv[1])),end='')
