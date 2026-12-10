"""Rescore the additional panel without further model calls."""
from collections import Counter
import json
from math import comb
from fractions import Fraction as F
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
import panel
from report import table,pct
from monitor import quota


def policies(votes):
    a,b,c = votes
    assert all(type(x)==int and 1<=abs(x)<=5 for x in votes)
    yes = a>0
    support = (a*b>0)+(a*c>0)
    majority = sum(x>0 for x in votes)>=2
    strength = sum(votes)*(1 if majority else -1)
    return dict(confidence=(yes,(abs(a),)), agreement=(yes,(support,abs(a))),
                majority=(majority,(support==2,strength)))


def keep(scores):
    return sorted(range(len(scores)),key=lambda i:scores[i][1],reverse=True)[:quota(len(scores))]


def ties(scores,bad):
    selected = keep(scores)
    cut = scores[selected[-1]][1]
    tied = [bad[i] for i,r in enumerate(scores) if r[1]==cut]
    fixed = [bad[i] for i,r in enumerate(scores) if r[1]>cut]
    t,e = len(tied),sum(tied)
    k = len(selected)-len(fixed)
    lo,hi = max(0,k-t+e),min(k,e)
    mass = sum(comb(e,j)*comb(t-e,k-j) for j in range(lo,hi+1)
               if sum(fixed)+j<=len(selected)//20)
    return [t,k,sum(fixed)+lo,sum(fixed)+hi,pct(F(mass,comb(t,k)))]


def score(rows,readers):
    kinds = [r[0] for r in rows]
    labels = [r[-1] for r in rows]
    votes = list(zip(*readers,strict=True))
    assert len(votes)==len(rows)
    names = sorted(set(kinds))
    index = {'mixed':list(range(len(rows)))}
    index.update({n:[i for i,k in enumerate(kinds) if k==n] for n in names})
    errors = [[int((x>0)!=y) for x,y in zip(reader,labels,strict=True)] for reader in readers]
    common,service,local = [],[],[]
    for name,ids in index.items():
        counts = Counter(sum(e[i] for e in errors) for i in ids)
        common.append([name,len(ids),sum(labels[i] for i in ids)]+[
            sum(e[i] for i in ids) for e in errors]+[counts[j] for j in range(4)])
    for key in ('confidence','agreement','majority'):
        scores = [policies(v)[key] for v in votes]
        bad = [int(y!=r[0]) for y,r in zip(labels,scores,strict=True)]
        selected = set(keep(scores))
        for name,ids in index.items():
            kept = [i for i in ids if i in selected]
            yes = [i for i in kept if scores[i][0]]
            e = sum(bad[i] for i in kept)
            service.append([key,name,len(kept),e,pct(e/len(kept)),len(yes),
                            sum(bad[i] for i in yes),int(len(kept)>=quota(len(ids)) and 20*e<=len(kept))])
            ss = [scores[i] for i in ids]
            bb = [bad[i] for i in ids]
            release = keep(ss)
            w,k = sum(bb),len(release)
            local.append([key,name,w,max(0,w-len(ids)+k-k//20),k,sum(bb[i] for i in release)]
                         +ties(ss,bb))
    return '\n\n'.join(['# Panel counts','[Design and interpretation](panel.md)',
        'Full batch. Last four columns count items by number of wrong readers.',
        table('Source N Positives A-wrong B-wrong C-wrong Zero One Two Three'.split(),common),
        'One mixed queue. Risk is percent wrong among kept. Yes counts endorsements among kept. '
        'Pass requires both targets within the indicated row.',
        table('Method Source Kept Wrong Risk Yes False-yes Pass'.split(),service),
        'Rerank inside each row. Min fixes gives the count obstruction before ranking. '
        'Tied and Slots describe the cutoff. Low and High bound kept errors over tie orders. '
        'Last column gives percent chance of at most 5% wrong with uniform random ties.',
        table('Method Source Full-wrong Min-fixes Kept Wrong Tied Slots Low High Chance'.split(),local)])+'\n'


if __name__=='__main__':
    rows = panel.batch(Path(sys.argv[1]))
    assert panel.hashlib.sha256(panel.questions(rows).encode('ascii')).hexdigest()==(
        '83a00da0ffda3d556b8195b22f503f4139f20c49571aefcab6e1a37166a4059f')
    print(score(rows,json.loads(Path(sys.argv[2]).read_text())),end='')
