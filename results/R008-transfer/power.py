"""Best cap-limited detection using only a uniform error stream."""
from functools import lru_cache
from fractions import Fraction as F
from math import comb
from pathlib import Path
from statistics import mean
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
import audit
from report import read, table, pct, SUITES


def masses(n,b,t,start):
    """Descend from the highest possible error count through start."""
    e = min(b,t)
    if start>e:
        return
    m = audit.likelihood(n,b,t,e)
    while e>=max(start,t+b-n,0):
        yield e,m
        m = m*e*(n-b-t+e)//((b-e+1)*(t-e+1))
        e -= 1


@lru_cache(maxsize=1024)
def cutoff(n,t):
    b = -audit.excess(n,0)
    budget = comb(n,t)
    for e,m in masses(n,b,t,0):
        if 20*m>=budget:
            return e,F(budget,20*m)
        budget -= 20*m
    raise AssertionError


def power(n,w,t):
    assert audit.excess(n,w)>0
    e,q = cutoff(n,t)
    return sum(m*(q if j==e else 1) for j,m in masses(n,w,t,e))/comb(n,t)


def needed(n,w):
    return audit.first(1,n,lambda t:power(n,w,t)>=F(9,10))


def results(root):
    for name in SUITES[2:]:
        folder = 'external' if name in ('cad','cb') else 'known'
        v = [read(root/folder/f'seed-{i}.json')[name]['frozen']['methods']['margin']
             for i in range(100,110)]
        n = v[0]['n']
        ws = [r['wrong'] for r in v]
        counts = [needed(n,w) for w in ws]
        label = {'cad':'Human edits','cb':'CommitmentBank'}.get(name,name)
        yield [label,n]+[pct(mean(float(power(n,w,t)) for w in ws)) for t in (120,240)]+[
            min(counts),max(counts)]


if __name__=='__main__':
    print(table(['Suite','N','Best by 120 (%)','Best by 240 (%)','Smallest 90% cap',
                 'Largest 90% cap'],results(Path(sys.argv[1]))))
