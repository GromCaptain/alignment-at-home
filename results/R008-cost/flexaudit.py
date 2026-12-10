"""Adaptive audit of ordered risk bands, using only exact finite arithmetic.

The first band looks safest. The sequence, deferrals and original answers
must all be fixed independently of the unobserved table before drawing.
See flexaudit.md for the argument and the accounting convention.
"""
from collections import Counter
from fractions import Fraction as Q
from functools import lru_cache
from math import comb
from secrets import SystemRandom
from typing import NamedTuple


@lru_cache(maxsize=100000)
def C(n,k):
    return comb(n,k) if 0<=k<=n else 0


class Stop(NamedTuple):
    t: int
    e: int
    chance: Q   # probability of stopping if exactly e have been found at t
    mass: Q     # weighted number of stopping prefixes with those counts


def weight(n,w,s):
    return s.mass*C(n-s.t,w-s.e)


@lru_cache(maxsize=4096)
def boundary(n,caps,steps=24):
    """Bound Pr(residual errors >= k) by caps[k-1], on every table.

    A pair of adjacent times per error count allows exact randomization.
    We round *path mass* down on a fine grid to keep arithmetic small.
    The finite step cap trades some savings for planning speed.
    """
    if n<1 or not caps or not all(0<=a<=1 for a in caps) or steps<1:
        raise ValueError('invalid band')
    grid = 10**8
    stops = []
    ks = [(k,Q(a)) for k,a in enumerate(caps,1) if a<1]
    if not ks:
        return (Stop(0,0,Q(1),Q(1)),)
    for e in range(min(n,steps)):
        first = stops[-1].t if stops else 0
        # Every earlier stop is unsafe at w=e+k. More than e+k errors
        # only reduce the probability of stopping by this error count.
        credit = {k:a*C(n,e+k)-sum(weight(n,e+k,s) for s in stops)
                  for k,a in ks if e+k<=n}
        assert all(v>=0 for v in credit.values())

        def alive(t):
            return C(t,e)-sum(s.mass*C(t-s.t,e-s.e) for s in stops)

        def fits(t):
            m = alive(t)
            return all(m*C(n-t,k)<=v for k,v in credit.items())

        lo,hi = first,n
        while lo<hi:
            mid = (lo+hi)//2
            if fits(mid):
                hi = mid
            else:
                lo = mid+1
        t = lo
        if t>first:
            # Earlier stop replaces the same prefix followed by a clean
            # draw. Its incremental risk counts the next draw being wrong.
            m = alive(t)
            extra = min((v-m*C(n-t,k))/C(n-t,k-1)
                        for k,v in credit.items() if C(n-t,k-1))
            amount = Q(int(grid*extra),grid)
            if amount:
                before = alive(t-1)
                assert 0<amount<=before
                stops.append(Stop(t-1,e,amount/before,amount))
        if t==n:
            if not e:
                # Even a complete clean band can pass on to the next.
                stops.append(Stop(n,0,Q(1),Q(alive(n))))
            break
        m = alive(t)
        assert m>0
        stops.append(Stop(t,e,Q(1),Q(m)))
        if t==e:
            break
    return tuple(stops)


def next_caps(n,caps,stops):
    """Conditional tail budgets for the remaining bands on zero hits."""
    def clean(w):
        return sum(weight(n,w,s) for s in stops if not s.e)/C(n,w)
    result = []
    for j in range(1,len(caps)+1):
        choices = [Q(1)]
        for w in range(min(n,len(caps)-j)+1):
            p = clean(w)
            if p:
                choices.append(caps[j+w-1]/p)
        result.append(min(choices))
    return tuple(result)


def plan(sizes,limit,steps=24):
    if limit<0:
        raise ValueError('negative allowance')
    caps = (Q(1),)*limit+(Q(1,20),)
    out = []
    for n in sizes:
        stops = boundary(n,caps,steps)
        out.append(stops)
        caps = next_caps(n,caps,stops)
    return tuple(out)


def evaluate(counts,limit,steps=24):
    """Exact mean reads and law of final error count, given true band totals."""
    sizes = [n for n,w in counts]
    downstream = 0
    reads = Q(0)
    law = {0:Q(1)}
    for (n,w),stops in reversed(list(zip(counts,plan(sizes,limit,steps)))):
        if not 0<=w<=n:
            raise ValueError('invalid error count')
        new_law = Counter()
        new_reads = Q(0)
        left = Q(1)
        for s in stops:
            p = weight(n,w,s)/C(n,w)
            if not p:
                continue
            left -= p
            if s.e:
                new_reads += p*(s.t+downstream)
                new_law[w-s.e] += p
            else:
                new_reads += p*(s.t+reads)
                for k,v in law.items():
                    new_law[w+k] += p*v
        assert left>=0
        new_reads += left*(n+downstream)
        new_law[0] += left
        downstream += n
        reads,law = new_reads,new_law
    assert sum(law.values())==1 and sum(v for k,v in law.items() if k>limit)<=Q(1,20)
    return reads,dict(law)


def group(scores,confidence,d=0):
    """Freeze the transfer rule from integer risk percentages, before audit."""
    if not 0<=d<=16 or len(scores)!=len(confidence) or len(scores)<80:
        raise ValueError('bad batch or deferrals')
    if not all(isinstance(s,int) and 0<=s<=100 for s in scores):
        raise ValueError('expected integer risk percentages')
    order = sorted(range(len(scores)),key=lambda i:(-scores[i],abs(confidence[i]),i))
    bands = {}
    for i in order[d:]:
        s = scores[i]
        bands.setdefault(0 if s<7 else 1+s//5,[]).append(i)
    return list(reversed(bands.values())),order[:d]


def replay(errors,scores,confidence,d=0):
    """Evaluate the frozen design retrospectively. Only audit() can release."""
    if len(errors)!=len(scores) or any(x not in (0,1) for x in errors):
        raise ValueError('expected a binary error table')
    bands,_ = group(scores,confidence,d)
    return evaluate([(len(b),sum(errors[i] for i in b)) for b in bands],(80-d)//20)


def audit(answers,bands,defer,inspect,rng=None,steps=24):
    """Return corrected answers (None if deferred) and distinct read count.

    Inputs partition integer indices, with safest band first. inspect(i)
    pays for one exact label. Leave rng unset for fresh system randomness.
    A reproducible test seed is unsuitable for an actual release.
    """
    rng = SystemRandom() if rng is None else rng
    out = list(answers)
    bands = tuple(tuple(b) for b in bands)
    defer = tuple(defer)
    if len(out)<80 or len(defer)>16 or any(x not in (0,1) for x in out):
        raise ValueError('expected >=80 binary answers and <=16 deferrals')
    if sorted(list(defer)+[i for band in bands for i in band])!=list(range(len(out))):
        raise ValueError('bands and deferrals must partition the batch')
    for i in defer:
        out[i] = None
    schedules = plan(tuple(map(len,bands)),(80-len(defer))//20,steps)
    def read(i):
        y = inspect(i)
        if y not in (0,1):
            raise ValueError('expected binary reference label')
        return int(y)

    census = False
    paid = 0
    for band,stops in zip(bands,schedules):
        order = list(band)
        rng.shuffle(order)
        t = e = 0
        for s in (() if census else stops):
            while t<s.t:
                i = order[t]
                y = read(i)
                e += y!=out[i]
                out[i] = y
                t += 1
            q = s.chance
            if e==s.e and rng.randrange(q.denominator)<q.numerator:
                census = bool(e)
                break
        else:
            for i in order[t:]:
                out[i] = read(i)
            t = len(order)
            census = True
        paid += t
    return out,paid
