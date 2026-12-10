"""Exploratory finite-batch triage. Exact integer calculations, no text inputs."""
from functools import lru_cache
import json
from math import comb
from fractions import Fraction as F
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import monitor


def excess(n, wrong):
    k = monitor.quota(n)
    return wrong - (n-k) - k//20


def likelihood(n, total, t, e):
    if e > total or t-e > n-total:
        return 0
    return comb(total, e)*comb(n-total, t-e)


def first(lo, hi, yes):
    """First true, or hi+1. Predicate must be increasing."""
    while lo <= hi:
        mid = (lo+hi)//2
        if yes(mid):
            hi = mid-1
        else:
            lo = mid+1
    return lo


@lru_cache(None)
def rejection(n, slack=0, factor=20, cap=240):
    """Stop when even the best veto needs > slack changed answers."""
    null = slack-excess(n, 0)
    if null >= n:
        return ()
    alternatives = [min(n, max(null+1, (n*i+99)//100)) for i in (30,40,50,60)]
    def rejects(t, e):
        if e > null:
            return True
        if t-e > n-null:
            return False
        return sum(likelihood(n, a, t, e) for a in alternatives) >= (
            factor*len(alternatives)*likelihood(n, null, t, e))
    return tuple((t, first(0, t, lambda e: rejects(t, e))) for t in range(1, min(n, cap)+1))


@lru_cache(None)
def correction(k, reserve=0):
    """Stop when all k can be served after correcting a random prefix."""
    allowance = k//20-reserve
    if allowance < 0:
        raise ValueError("review error allowance exceeds total allowance")
    looks = sorted({(k*i+9)//10 for i in range(1, 11)})
    alpha = F(1, 20*(len(looks)-1)) if len(looks)>1 else F(1,20)
    def enough(t, e):
        # Reject the first unsafe total e + allowance + 1 by the lower tail.
        residual = allowance+1
        if residual > k-t:
            return True
        total = e+residual
        j = max(0, total+t-k)
        tail = term = likelihood(k,total,t,j)
        while j < e:
            term = term*(total-j)*(t-j)//((j+1)*(k-total-t+j+1))
            tail += term
            j += 1
        return tail*alpha.denominator <= comb(k,t)*alpha.numerator
    # Conditional on total=e+residual, P(at most e seen) is the chance
    # the complement contains >= residual. Increasing in e by coupling.
    return tuple((t, first(0,t,lambda e: not enough(t,e))-1) for t in looks)


def paths(n, total, looks, high):
    """Exact counts of compatible binary strings by first crossing and truth."""
    alive = {0: 1}
    prev = 0
    for t, cut in looks:
        nxt = {}
        ways = [comb(t-prev,j) for j in range(min(total,t-prev)+1)]
        for e, count in alive.items():
            for j in range(max(0,t-prev-(n-total-prev+e)), min(t-prev,total-e)+1):
                nxt[e+j] = nxt.get(e+j,0)+count*ways[j]
        hit = unsafe = 0
        alive = {}
        for e, count in nxt.items():
            if (e >= cut if high else e <= cut):
                mass = count*comb(n-t,total-e)
                hit += mass
                if not high and total-e > n//20:
                    unsafe += mass
            else:
                alive[e] = count
        yield t, hit, unsafe
        prev = t


@lru_cache(None)
def operating(n, total, looks, high):
    den = comb(n,total)
    crossed = spent = unsafe = early = 0
    median = None
    for t, hit, bad in paths(n,total,looks,high):
        crossed += hit
        spent += t*hit
        unsafe += bad
        if t <= (120 if high else n//2):
            early += hit
        if median is None and 2*crossed >= den:
            median = t
    cap = looks[-1][0] if looks else 0
    assert 0 <= crossed <= den and (high or crossed == den and unsafe*20 <= den)
    return dict(stop=crossed/den, early=early/den, median=median,
                reads=(spent+cap*(den-crossed))/den, unsafe=unsafe/den)


def triage(n, wrong):
    result = {}
    for key, slack, factor in [('single',0,20),('family',0,1400),('dispute',n//20,20)]:
        looks = rejection(n,slack,factor)
        boundary = operating(n,slack-excess(n,0),looks,True)['stop']
        assert boundary <= 1/factor
        result[key] = dict(operating(n,wrong,looks,True), null_size=boundary)
    return result


def repair(k, bad):
    return {name:operating(k,bad,correction(k,reserve),False)
            for name,reserve in [('perfect',0),('reserve',k//50)]}


def case(row):
    m = row['frozen']['methods']
    n,k,w = (m['margin'][j] for j in ('n','kept','wrong'))
    return dict(minimum=max(0,excess(n,w)),triage=triage(n,w),
                review={key:repair(k,m[key]['bad']) for key in ('hidden','margin','input')})


def main(root, out):
    out.mkdir(exist_ok=True)
    for folder in ('external','known'):
        for seed in range(100,110):
            file = root/folder/f'seed-{seed}.json'
            dst = out/(folder+'-'+file.name)
            if dst.exists():
                continue  # Resume only within the same immutable run.
            data = {k:case(r) for k,r in json.loads(file.read_text()).items()}
            dst.write_text(json.dumps(data,sort_keys=True),encoding='ascii')
            print(dst.name,flush=True)


if __name__ == '__main__':
    main(Path(sys.argv[1]),Path(sys.argv[2]))
