"""Calibrate rank cleanup for any guessed error count, even below 16."""
from fractions import Fraction as Q
from functools import lru_cache
from math import comb
from pathlib import Path
from secrets import SystemRandom
import sys
HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import rank
import terminal
sys.path.insert(0,str(HERE.parent/'R008-transfer'))
import certificates
import flexible
import optimum


def contains(n,u,s):
    return Q(comb(u,s),comb(n,s))


def risks(n,r,s,i,d,v):
    """No-hit worst-case failure and incremental failure if cleaning on hits."""
    a = max(0,d-v)
    t = r-int(d>0)-max(0,v-d)
    base = Q(flexible.count(a,i,t,s),comb(n,s))
    extra = Q(0)
    if s>=r and i>=r:
        extra = contains(n,i,r)*(1-contains(n-r,i+a-r,s-r))
    return base,extra


def throttle(n,r,lot):
    prob = Q(1)
    for s in range(n+1):
        base = extra = Q(0)
        for key,p in lot.items():
            b,e = risks(n,r,s,*key)
            base += p*b
            extra += p*e
        if base>rank.ALPHA:
            raise ArithmeticError('unsafe lottery')
        if extra:
            prob = min(prob,(rank.ALPHA-base)/extra)
    return prob


@lru_cache(maxsize=128)
def plan(k,h,adaptive,sure=True):
    """k includes all eligible items, after any compulsory fixed deferrals."""
    if adaptive:
        row = flexible.solve(k,80,h,sure)
        lot = {(i,d,v):Q(p) for d,v,i,p in row['lottery']}
    else:
        row = optimum.solve(k,h,3,sure)
        lot = {(i,0,v):Q(p) for i,v,p in row['lottery']}
    floor = certificates.verify(row,adaptive,sure)
    if sum(lot.values())!=1:
        raise ArithmeticError('missing mass')
    return lot,throttle(k-h,5 if adaptive else 4,lot),floor


def groups(x,risk,adaptive,cutoff):
    if len(x)<80:
        raise ValueError('need at least 80 rows')
    ids = rank.order(x,risk,0 if adaptive else 16)
    h = sum(risk[i]>=cutoff for i in ids)
    return ids[:h],ids[h:]


def execute(x,high,low,skip,defer,d,v,cleanup,inspect):
    out = [None]*len(x)
    for i in high+low:
        out[i] = int(x[i]>0)
    paid = []

    def read(i):
        y = inspect(i)
        if y not in (0,1):
            raise ValueError('expected an exact binary label')
        paid.append(i)
        hit = y!=out[i]
        out[i] = int(y)
        return hit

    last = -1
    for j,i in enumerate(low):
        if i not in skip and i not in defer and read(i):
            last = j
    if last<0:
        for i in defer:
            out[i] = None
        for i in high[:min(d,v)]:
            out[i] = None
        for i in high[min(d,v):len(high)-max(0,v-d)]:
            read(i)
    else:
        for i in high:
            read(i)
        for j,i in enumerate(low):
            if i in defer and read(i):
                last = max(last,j)
        for j,i in enumerate(low):
            if i in skip and (not cleanup or j<last):
                read(i)
    return out,paid


def audit(confidence,risk,inspect,adaptive=True,cutoff=50,sure=True,rng=None):
    """Default omits deliberate gambling on the guessed table."""
    x = tuple(confidence)
    high,low = groups(x,risk,adaptive,cutoff)
    lot,q,_ = plan(len(high)+len(low),len(high),adaptive,sure)
    rng = SystemRandom() if rng is None else rng
    i,d,v = terminal.draw(lot,rng)
    mask = rng.sample(low,i+max(0,d-v))
    cleanup = rng.randrange(q.denominator)<q.numerator
    return execute(x,high,low,set(mask[:i]),set(mask[i:]),d,v,cleanup,inspect)


def replay(x,risk,errors,adaptive=True,cutoff=50,sure=True):
    """Mean reads, failure probability and cleanup probability on a fixed table."""
    high,low = groups(x,risk,adaptive,cutoff)
    if len(errors)!=len(x) or any(t not in (0,1) for t in errors):
        raise ValueError('bad error table')
    n,h = len(low),len(high)
    lot,q,_ = plan(n+h,h,adaptive,sure)
    r = 5 if adaptive else 4
    s = sum(errors[j] for j in low)
    saved = fail = Q(0)
    for (i,d,v),p in lot.items():
        a = max(0,d-v)
        residual = sum(errors[j] for j in high[h-max(0,v-d):])
        base = Q(flexible.count(a,i,r-int(d>0)-residual,s),comb(n,s))
        fail += p*(base+q*risks(n,r,s,i,d,v)[1])
        saved += p*contains(n,i+a,s)*(i+max(d,v))
        later = 0
        for j in reversed(low):
            b = later+1
            later += errors[j]
            if b<=i:
                saved += p*q*contains(n,i,b)*(1-contains(n-b,i+a-b,s-later))
    assert fail<=rank.ALPHA
    return n+h-saved,fail,q
