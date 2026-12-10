"""One virtual mistake pays for up to 16 adaptive deferrals at m=80."""
from collections import Counter
from fractions import Fraction as Q
from math import comb
from pathlib import Path
import re
from secrets import SystemRandom
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
import rank


def units(confidence,risk,cutoff=15):
    """High risk first. None stands for an always-wrong virtual answer."""
    if len(confidence)<80:
        raise ValueError('need at least 80 rows')
    ids = rank.order(confidence,risk,0)
    bundle,rest = ids[:16],ids[16:]
    j = sum(risk[i]>=cutoff for i in rest)
    return bundle,rest[:j]+[None]+rest[j:]


def _release(confidence,bundle,ids,skip,inspect):
    out = [int(x>0) for x in confidence]
    paid = []

    def read(i):
        y = inspect(i)
        if y not in (0,1):
            raise ValueError('need exact binary reference')
        paid.append(i)
        hit = out[i]!=y
        out[i] = int(y)
        return hit

    def check(i):
        if i is not None:
            return read(i)
        for k in bundle:
            read(k)
        return True

    last = -1
    for j,i in enumerate(ids):
        if i not in skip and check(i):
            last = j
    for i in ids[:last+1]:
        if i in skip:
            check(i)
    if None in skip and ids.index(None)>last:
        for i in bundle:
            out[i] = None
    return out,paid


def audit(confidence,risk,inspect,cutoff=15,rng=None):
    """Return decisions and distinct paid indices. Use fresh private coins.

    Freeze signed confidence and integer risk scores before the draw.
    inspect(i) must return the exact binary reference. Pass rng only for tests.
    An incomplete run gives no release.
    """
    confidence = tuple(confidence)
    bundle,ids = units(confidence,risk,cutoff)
    rng = SystemRandom() if rng is None else rng
    u,p = rank.sizes(len(ids),5)[0]
    u += rng.randrange(p.denominator)>=p.numerator
    return _release(confidence,bundle,ids,set(rng.sample(ids,u)),inspect)


def _compressed(errors,confidence,risk,cutoff):
    if len(errors)!=len(confidence) or any(e not in (0,1) for e in errors):
        raise ValueError('need one error indicator per row')
    _,ids = units(confidence,risk,cutoff)
    bits = [1 if i is None else errors[i] for i in ids]
    return bits,sum(bits[ids.index(None):])


def law(errors,confidence,risk,cutoff=15):
    """Exact (reads, remaining wrong among served, deferred) distribution."""
    return _expand(*_compressed(errors,confidence,risk,cutoff))


def _expand(bits,b):
    out = Counter()
    for (t,e),p in rank.law(bits,5).items():
        if e>=b:
            out[t,e-1,16] += p
        else:
            out[t+15,e,0] += p
    return dict(out)


def mean(errors,confidence,risk,cutoff=15):
    """Exact expected paid reads."""
    bits,b = _compressed(errors,confidence,risk,cutoff)
    n = len(bits)
    defer = sum(p*Q(comb(u,b),comb(n,b)) for u,p in rank.sizes(n,5))
    return rank.mean(bits,5)+15*(1-defer)


def key(source,task,p,h,x):
    def words(t):
        return set(re.findall('[a-z0-9]+',t.lower()))
    claim = words(h)
    return source,task,x>0,2*len(words(p)&claim)>=len(claim)


def keys(folder,rows,split,confidence):
    """Local linkage. Uses task metadata, texts and signs only."""
    from context import tasks
    codes = tasks(folder,split)
    return [key(s,codes[s,i] if s.startswith('RTE') else '',p,h,x)
            for (s,_,i,p,h,_),x in zip(rows,confidence,strict=True)]


def fit(groups,scores,errors,cutoff=15):
    """Only for previously labeled development data."""
    offsets = {}
    for g,v,e in zip(groups,scores,errors,strict=True):
        if e and v<cutoff:
            offsets[g] = max(offsets.get(g,0),cutoff-v)
    return offsets


def adjust(groups,risk,offsets):
    return [v+offsets.get(g,0) for g,v in zip(groups,risk,strict=True)]


def development(folder):
    import inputs
    import fresh
    pairs = [fresh.panel.batch(folder),fresh.replication.batch(folder),*fresh.batches(folder)]
    for raw,(name,rows,risk,_) in zip(pairs,inputs.load(folder),strict=True):
        x = [r[-2] for r in rows]
        errors = [int((r[-2]>0)!=r[-1]) for r in rows]
        groups = keys(folder,raw,'dev' if name=='E' else 'test',x)
        yield name,groups,x,risk,errors


def training(folder,names='ADEF',cutoff=15):
    selected = [r for r in development(folder) if r[0] in names]
    if {r[0] for r in selected}!=set(names):
        raise ValueError('unknown training panels')
    return fit(*([v for row in selected for v in row[j]] for j in (1,3,4)),cutoff)


def report(folder):
    offsets = training(folder,'AD')
    print('offsets from A,D',sorted(offsets.items()))
    print('offsets from A,D,E,F',sorted(training(folder).items()))
    print('panel raw raw_bundle adjusted adjusted_bundle defer_probability unsafe_probability')
    for name,g,x,risk,errors in development(folder):
        shifted = adjust(g,risk,offsets)
        costs = []
        for v in (risk,shifted):
            ids = rank.order(x,v,0)
            costs.extend([rank.mean([errors[i] for i in ids],5),mean(errors,x,v)])
        dist = law(errors,x,shifted)
        assert costs[-1]==sum(t*p for (t,e,d),p in dist.items())
        defer = sum(p for (t,e,d),p in dist.items() if d)
        unsafe = sum(p for (t,e,d),p in dist.items() if e>(80-d)//20)
        assert unsafe<=rank.ALPHA
        print(name,*(f'{float(v):.6f}' for v in [*costs,defer,unsafe]))


if __name__=='__main__':
    report(Path(sys.argv[1]))
