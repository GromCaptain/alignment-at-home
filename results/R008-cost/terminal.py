"""Close an inspection with a lottery under exact residual tail caps."""
from collections import Counter
from fractions import Fraction as Q
from functools import lru_cache
from math import comb,lcm
from pathlib import Path
from secrets import SystemRandom
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
import rank


def lottery(caps,h,gamble=False):
    """Distribution of (defer, serve unchecked) counts for h final rows.

    caps[j-1] bounds P(penalty >= j), j=1..5. Penalty counts residual
    errors plus one for any deferral. This accepts the caps passed along
    by flexaudit.next_caps after any sequence of clean bands.
    """
    if h<0 or len(caps)!=5 or any(not 0<=b<=1 for b in caps):
        raise ValueError('bad size or caps')
    tail = [Q(1)]
    for b in caps:
        tail.append(min(tail[-1],Q(b)))
    if not gamble:
        tail[-1] = Q(0)
    tail.append(Q(0))
    out = Counter()
    for j in range(6):
        d = min(16,h) if j else 0
        extra = h-d if j==5 else min(h-d,max(0,j-1))
        if tail[j]>tail[j+1]:
            out[d,extra] += tail[j]-tail[j+1]
    return dict(out)


def actions(h,gamble):
    """Penalty tier, deferrals, additional unchecked high-risk answers."""
    if h<16:
        raise ValueError('need at least sixteen high-risk rows')
    yield 0,0,0
    for k in range(min(3,h-16)+1):
        yield 1+k,16,k
    if gamble and h>19:
        yield 5,16,h-16


@lru_cache(maxsize=256)
def plan(n,h,gamble):
    """Joint lottery on skip size and terminal tier. Verify both LP bounds."""
    sibling = str(Path(__file__).resolve().parents[1]/'R008-transfer')
    if sibling not in sys.path:
        sys.path.insert(0,sibling)
    from optimum import simplex
    tiers = list(actions(h,gamble))
    flips = range(min(5,n)+1)

    def column(atom):
        i,j,d,k = atom
        return [Q(1)]+[Q(comb(i,s),comb(n,s)) if j+s>=5 else Q(0) for s in flips]

    def price(y):
        # Within each tier the reduced reward has nonincreasing increments.
        candidates = []
        for j,d,k in tiers:
            lo,hi = 0,n
            while lo<hi:
                i = (lo+hi)//2
                penalty = sum(y[s+1]*comb(i,s-1)/comb(n,s)
                              for s in flips if s and j+s>=5)
                if penalty>=1:
                    hi = i
                else:
                    lo = i+1
            atom = lo,j,d,k
            candidates.append((lo+d+k-sum(a*b for a,b in zip(y,column(atom))),atom))
        return max(candidates)

    dual,lot = simplex(len(flips)+1,column,price)
    y = dual[:-1]
    value = sum((i+d+k)*p for (i,j,d,k),p in lot)
    feasible = (sum(p for _,p in lot)==1 and all(p>0 for _,p in lot) and
                all(sum(p*column(atom)[s+1] for atom,p in lot)<=rank.ALPHA for s in flips))
    # Check every column independently of the binary search.
    priced = all(i+d+k<=sum(a*b for a,b in zip(y,column((i,j,d,k))))
                 for i in range(n+1) for j,d,k in tiers)
    if not (feasible and priced and min(y)>=0 and value==y[0]+rank.ALPHA*sum(y[1:])):
        raise ArithmeticError('joint lottery failed primal or dual check')
    return tuple(lot)


def split(confidence,risk,cutoff):
    if len(confidence)<80:
        raise ValueError('need at least 80 rows')
    ids = rank.order(confidence,risk,0)
    h = max(19,sum(v>=cutoff for v in risk))
    return ids[:h],ids[h:]


def draw(dist,rng):
    den = lcm(*(p.denominator for p in dist.values()))
    ticket = rng.randrange(den)
    for value,p in dist.items():
        ticket -= int(p*den)
        if ticket<0:
            return value
    raise ArithmeticError('incomplete distribution')


def _release(confidence,high,low,skip,action,inspect):
    out = [int(x>0) for x in confidence]
    paid = []

    def read(i):
        y = inspect(i)
        if y not in (0,1):
            raise ValueError('expected binary reference')
        paid.append(i)
        hit = out[i]!=y
        out[i] = int(y)
        return hit

    last = -1
    for j,i in enumerate(low):
        if i not in skip and read(i):
            last = j
    for i in low[:last+1]:
        if i in skip:
            read(i)
    d,extra = action if last<0 else (0,0)
    for i in high[:d]:
        out[i] = None
    for i in high[d:len(high)-extra]:
        read(i)
    return out,paid


def audit(confidence,risk,inspect,cutoff=15,gamble=False,rng=None):
    """Return decisions and distinct paid indices at minimum group size 80.

    Freeze all inputs before fresh coins. Pass rng only for tests.
    gamble=True is a theoretical comparison that can intentionally
    release the whole nondeferred high-risk block unchecked.
    """
    confidence = tuple(confidence)
    high,low = split(confidence,risk,cutoff)
    return run(confidence,high,low,inspect,gamble,rng)


def run(confidence,high,low,inspect,gamble=False,rng=None):
    """Same audit with a custom partition, each list riskiest first."""
    confidence,high,low = tuple(confidence),tuple(high),tuple(low)
    n = len(confidence)
    if (n<80 or len(high)<16 or sorted(high+low)!=list(range(n)) or
            any(type(x)!=int or not 1<=abs(x)<=5 for x in confidence)):
        raise ValueError('bad partition or signed confidence')
    rng = SystemRandom() if rng is None else rng
    u,_,d,k = draw(dict(plan(len(low),len(high),gamble)),rng)
    return _release(confidence,high,low,set(rng.sample(low,u)),(d,k),inspect)


def _cost(high,low,gamble):
    n,h,w = len(low),len(high),sum(low)
    saved = failure = Q(0)
    for (u,j,d,k),p in plan(n,h,gamble):
        def skipped(s):
            return Q(comb(u,s),comb(n,s))
        b = 0
        for e in reversed(low):
            saved += p*skipped(b+1)
            b += e
        saved += p*skipped(w)*(d+k)
        if w>=5:
            failure += p*skipped(5)
        elif w+int(d>0)+sum(high[h-k:])>=5:
            failure += p*skipped(w)
    assert failure<=rank.ALPHA
    return n+h-saved,failure


def replay(errors,confidence,risk,cutoff=15,gamble=False):
    """Exact (mean physical reads, failure probability) on a fixed table."""
    if len(errors)!=len(confidence) or any(e not in (0,1) for e in errors):
        raise ValueError('need one error indicator per answer')
    high,low = split(confidence,risk,cutoff)
    return _cost([errors[i] for i in high],[errors[i] for i in low],gamble)


def perfect(n,w,gamble=False):
    """Perfect localization diagnostic. Pad to 16 high rows for small w."""
    if not 0<=w<=n or n<80:
        raise ValueError('bad counts')
    h = max(16,w)
    return _cost([1]*w+[0]*(h-w),[0]*(n-h),gamble)[0]


def report(folder):
    import improved
    import batches  # adds the pinned sibling result to sys.path
    import certificates
    import flexible
    offsets = improved.training(folder,'AD')
    print('panel wrong | sure floor, perfect | usual floor, perfect | '
          'raw default, gamble | adjusted default, gamble')
    for name,g,x,risk,errors in improved.development(folder):
        n,w = len(errors),sum(errors)
        values = []
        for gamble in (False,True):
            row = flexible.solve(n,80,w,not gamble)
            floor = certificates.verify(row,True,not gamble)
            estimate = perfect(n,w,gamble)
            assert floor<=estimate
            if w>=16:
                assert floor==estimate
            values.extend([floor,estimate])
        for v in (risk,improved.adjust(g,risk,offsets)):
            values.extend(replay(errors,x,v,gamble=b)[0] for b in (False,True))
        print(name,w,*(f'{float(v):.6f}' for v in values),flush=True)


if __name__=='__main__':
    report(Path(sys.argv[1]))
