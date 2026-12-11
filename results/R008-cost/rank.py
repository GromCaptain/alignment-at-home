"""One random sample and one cleanup. No corpus dependencies."""
from collections import Counter
from fractions import Fraction as Q
from math import comb
from secrets import SystemRandom

ALPHA = Q(1,20)


def sizes(n,r):
    """Distribution of initial skip count. Failure means >=r misses."""
    if n < 0 or r < 1:
        raise ValueError('invalid population or threshold')
    if n < r:
        return [(n,Q(1))]
    target = ALPHA*comb(n,r)
    lo,hi = r-1,n
    while hi-lo>1:
        mid = (lo+hi)//2
        if comb(mid,r)<=target:
            lo = mid
        else:
            hi = mid
    p = (target-comb(lo,r))/comb(lo,r-1)
    return [(lo,1-p),(hi,p)]


def order(confidence,risk,d):
    if len(confidence)!=len(risk) or not 0<=d<=len(risk):
        raise ValueError('bad sizes')
    if any(type(x)!=int or not 1<=abs(x)<=5 for x in confidence):
        raise ValueError('need nonzero signed confidence from -5 to 5')
    if any(type(s)!=int for s in risk):
        raise ValueError('need integer risk scores')
    keep = sorted(range(len(risk)),key=lambda i:-abs(confidence[i]))
    return sorted(keep[:len(keep)-d],key=lambda i:(-risk[i],abs(confidence[i]),i))


def audit(confidence,risk,inspect,d=16,m=80,rng=None):
    """Return decisions and distinct paid indices. Freeze inputs before fresh coins.

    inspect(i) must give the exact binary reference. Pass rng only for tests.
    A failed or interrupted audit gives no release.
    """
    risk = tuple(risk)
    if len(risk)!=len(confidence) or any(type(v)!=int for v in risk):
        raise ValueError('need one integer score per answer')
    return lazy(confidence,risk.__getitem__,inspect,d,m,rng)


def lazy(confidence,score,inspect,d=16,m=80,rng=None):
    """Same audit. score(i) must be a fixed function independent of the audit."""
    confidence = tuple(confidence)
    if not 1<=m<=len(confidence) or not 0<=d<=m//5:
        raise ValueError('infeasible service')
    ids = order(confidence,[0]*len(confidence),d)
    rng = SystemRandom() if rng is None else rng
    u,p = sizes(len(ids),1+(m-d)//20)[0]
    u += rng.randrange(p.denominator)>=p.numerator
    return release(confidence,score,inspect,ids,set(rng.sample(ids,u)))


def release(confidence,score,inspect,ids,skip):
    """Internal execution on an already randomized plan (also for resumption)."""
    out = [None]*len(confidence)
    for i in ids:
        out[i] = int(confidence[i]>0)
    paid = []

    def read(i):
        y = inspect(i)
        if y not in (0,1):
            raise ValueError('need exact binary reference')
        paid.append(i)
        changed = out[i]!=y
        out[i] = int(y)
        return changed

    def key(i):
        v = score(i)
        if type(v)!=int:
            raise ValueError('need integer risk')
        return -v,abs(confidence[i]),i

    hits = []
    for i in ids:
        if i not in skip and read(i):
            hits.append(i)
    if hits:
        last = max(map(key,hits))
        for i in sorted(skip):
            if key(i)<last:
                read(i)
    return out,paid


def calls(n,w,r):
    """Expected lazy score requests, given w original mistakes among n kept."""
    return sum(p*((n-u)*Q(w,n)+u*(1-Q(comb(u,w),comb(n,w))))
               for u,p in sizes(n,r)) if n else Q(0)


def mean(errors,r):
    """Exact cost in decreasing suspicion order, from item survival."""
    n = len(errors)
    if any(x not in (0,1) for x in errors):
        raise ValueError('nonbinary error')
    total = Q(0)
    for u,p in sizes(n,r):
        b = 0
        for e in reversed(errors):
            total += p*(1-Q(comb(u,b+1),comb(n,b+1)))
            b += e
    return total


def law(errors,r):
    """Joint distribution of distinct reads and residual errors, no simulation."""
    n,w = len(errors),sum(errors)
    out = Counter()
    for u,p in sizes(n,r):
        unit = p/comb(n,u)
        # No sampled error.
        if u>=w:
            out[n-u,w] += unit*comb(n-w,u-w)
        remaining = w
        for j,e in enumerate(errors):
            if not e:
                continue
            remaining -= 1
            # Last sampled error at j. Later errors must be skipped.
            correct = n-j-1-remaining
            for extra in range(max(0,u-remaining-j),min(correct,u-remaining)+1):
                ways = comb(correct,extra)*comb(j,u-remaining-extra)
                out[n-remaining-extra,remaining] += unit*ways
    assert sum(out.values())==1
    assert sum(p for (_,e),p in out.items() if e>=r)==ALPHA*(w>=r)
    assert sum(p*t for (t,_),p in out.items())==mean(errors,r)
    return out


def quantile(dist,q):
    acc = Q(0)
    for (t,_),p in sorted(dist.items()):
        acc += p
        if acc>=q:
            return t
    raise ValueError('invalid quantile')
