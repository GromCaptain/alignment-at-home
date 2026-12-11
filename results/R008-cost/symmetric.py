"""Count-only sequential audit optimizer. Uses exact finite stopping laws."""
from fractions import Fraction as Q
from functools import lru_cache
import json
from math import comb,lcm
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ALPHA = Q(1,20)

@lru_cache(maxsize=200000)
def C(n,k):
    return comb(n,k) if 0<=k<=n else 0


@lru_cache(maxsize=2048)
def greedy(n,l):
    """Earliest successive count thresholds. Entry e gives (reads, path count).

    At that number of reads stop if at most e mistakes have been seen.
    Correct all reads. Always stop by max(0,n-l). Use uniform sampling
    without replacement with this schedule fixed before seeing outcomes.
    """
    if n<0 or l<0:
        raise ValueError('negative size or allowance')
    result = []
    for e in range(n-l):
        w = e+l+1
        left = C(n,w)-20*sum(a*C(n-t,w-j) for j,(t,a) in enumerate(result))
        assert left>=0

        def alive(t):
            return C(t,e)-sum(a*C(t-s,e-j) for j,(s,a) in enumerate(result))

        lo,hi = result[-1][0] if e else 0,n-l
        while lo<hi:
            t = (lo+hi)//2
            if 20*alive(t)*C(n-t,l+1)<=left:
                hi = t
            else:
                lo = t+1
        if lo==n-l:
            break
        result.append((lo,alive(lo)))
    return tuple(result)


def performance(n,w,l,plan):
    """Exact (mean reads, failure probability) for a plan returned by greedy."""
    if not 0<=w<=n or l<0:
        raise ValueError('bad table')
    cap = max(0,n-l)
    saved = bad = 0
    for j,(t,a) in enumerate(plan[:w+1]):
        p = a*C(n-t,w-j)
        saved += p*(cap-t)
        if w-j>l:
            bad += p
    return cap-Q(saved,C(n,w)),Q(bad,C(n,w))


def inspect(order,check,l):
    """Run the schedule. Supply a uniform permutation and a checking callback.

    check(item) must read and correct the item, returning whether it was wrong.
    Returns the number of items checked. The permutation must be independent
    of the frozen release and truth. No error count is supplied to the rule.
    """
    n = len(order)
    plan = greedy(n,l)
    e = 0
    for t in range(max(0,n-l)):
        if e<len(plan) and t>=plan[e][0]:
            return t
        hit = check(order[t])
        if hit not in (0,1):
            raise ValueError('check must report whether the original was wrong')
        e += int(hit)
    return max(0,n-l)


def track(n,l,stops):
    """Count surviving ordered prefixes arriving at each stop."""
    keep = {0:1}
    selected = {}
    seen = set(stops)
    for t in range(n-l+1):
        more = {}
        for e,mass in keep.items():
            if t==n-l or (t,e) in seen:
                selected[t,e] = mass
            else:
                more[e] = more.get(e,0)+mass
                more[e+1] = more.get(e+1,0)+mass
        keep = more
    return selected


def risk(n,l,m,stops):
    return Q(sum(a*C(n-t,m-e) for (t,e),a in stops.items() if m-e>l),C(n,m))


def saved(n,m,stops):
    return Q(sum((n-t)*a*C(n-t,m-e) for (t,e),a in stops.items()),C(n,m))


def best(n,w,l,y):
    # Optimize saved reads minus risk prices. Work with value per ordered
    # prefix, removing counts not reachable under the objective scenario.
    p = [(m,z/C(n,m)) for m,z in y.items() if z]
    p0 = Q(1,C(n,w))
    den = lcm(p0.denominator,*(z.denominator for m,z in p))
    reward = int(p0*den)
    p = [(m,int(z*den)) for m,z in p]
    later = [0]*(w+2)
    stops = []
    for t in range(n-l,-1,-1):
        left = n-t
        for e in range(max(0,w-left),min(w,t)+1):
            value = left*reward*C(left,w-e)
            for m,z in p:
                if l<m-e<=left:
                    value -= z*C(left,m-e)
            go = later[e]+later[e+1]
            if value>go:
                later[e] = value
                if left>l:
                    stops.append((t,e))
            else:
                later[e] = go
    return Q(later[0],den),tuple(stops)


def solve(n,w,l,active=None):
    if not (0<=w<=n and 0<=l<=n):
        raise ValueError('invalid population, error count or allowance')
    if l==n:
        return dict(n=n,w=w,limit=l,reads='0',dual={},plans=[['1',[]]])
    sys.path.insert(0,str(HERE.parent/'R008-transfer'))
    import optimum
    if active is None:
        active = list(range(l+1,min(n,w+l+1)+1))
    seen = {}
    def assign(y):
        return dict(zip(active,y[1:]))
    def choose(y):
        reward,key = best(n,w,l,assign(y))
        if key not in seen:
            counts = track(n,l,key)
            seen[key] = (counts,[Q(1)]+[risk(n,l,m,counts) for m in active])
            assert reward==saved(n,w,counts)-sum(v*q for v,q in zip(y[1:],seen[key][1][1:]))
        return reward-y[0],(0,key)
    y,lot = optimum.simplex(len(active)+1,lambda pair:seen[pair[1]][1],choose)
    lot = [(pair[1],v) for pair,v in lot]
    total = sum(v for _,v in lot)
    assert total==1
    worst,m = max((sum(v*risk(n,l,m,seen[key][0]) for key,v in lot),m) for m in range(l+1,n+1))
    if worst>Q(1,20):
        return solve(n,w,l,active+[m])
    plans = []
    for key,v in lot:
        counts = seen[key][0]
        plans.append([str(v),[list(pair) for pair in counts if pair[0]<n-l]])
    return dict(n=n,w=w,limit=l,reads=str(n-y[-1]),dual={str(m):str(v) for m,v in assign(y).items() if v},
                plans=plans)


def require(condition,message):
    if not condition:
        raise ValueError(message)


def integer(x,bound):
    require(type(x) is int and 0<=x<=bound,'invalid count')
    return x


def unique(pairs):
    result = dict(pairs)
    require(len(result)==len(pairs),'duplicate key')
    return result


def verify(row):
    """Check the lottery against every total and match a Bellman lower bound."""
    n = integer(row['n'],row['n'])
    w = integer(row['w'],n)
    l = integer(row['limit'],n)
    prices = {integer(int(m),n):Q(v) for m,v in row['dual'].items()}
    require(len(prices)==len(row['dual']) and all(v>=0 for v in prices.values()),'prices')
    value,_ = best(n,w,l,prices)
    lower = n-value-ALPHA*sum(prices.values())
    mass = reward = Q(0)
    failure = [Q(0)]*(n+1)
    for prob,plan in row['plans']:
        p = Q(prob)
        require(p>0,'mass')
        states = [(integer(t,n-l-1),integer(e,t)) for t,e in plan]
        stops = track(n,l,states)
        require(len(states)==len(set(states)) and all(s in stops for s in states),'unreachable stops')
        mass += p
        reward += p*saved(n,w,stops)
        for m in range(l+1,n+1):
            failure[m] += p*risk(n,l,m,stops)
    require(mass==1 and max(failure)<=ALPHA,'infeasible lottery')
    require(n-reward==lower==Q(row['reads']),'primal/dual mismatch')
    return lower


GROUPS = [[(335,6),(35,6),(14,7)],[(463,4),(86,15),(43,14),(6,2)]]
CASES = [(n,w,3) for group in GROUPS for n,w in group]


def source_counts(data):
    sys.path.insert(0,str(HERE))
    import batches
    result = []
    for rows in batches.original(data):
        counts = {}
        for *_,x,y in sorted(rows,key=lambda row:-abs(row[-2]))[:-16]:
            n,w = counts.get(abs(x),(0,0))
            counts[abs(x)] = n+1,w+((x>0)!=y)
        result.append(list(counts.values()))
    return result


def main():
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--rebuild',action='store_true',help='also regenerate the exact certificates')
    parser.add_argument('--data',type=Path,help='check aggregate counts against local source files')
    args = parser.parse_args()
    if args.data:
        require(source_counts(args.data)==GROUPS,'source counts differ')
    rows = json.loads((HERE/'symmetric.json').read_text(encoding='ascii'),object_pairs_hook=unique)
    require([(r['n'],r['w'],r['limit']) for r in rows]==CASES,'wrong scenarios')
    print('n w optimum greedy excess max_greedy_failure')
    floors = {}
    for (n,w,l),row in zip(CASES,rows):
        floor = verify(row)
        floors[n,w] = floor
        if args.rebuild:
            require(solve(n,w,l)==row,'rebuild differs')
        plan = greedy(n,l)
        cost,_ = performance(n,w,l,plan)
        worst = max(performance(n,m,l,plan)[1] for m in range(n+1))
        require(worst<=ALPHA and cost>=floor,'greedy check')
        print(n,w,*(f'{float(x):.9f}' for x in (floor,cost,cost-floor,worst)),flush=True)
    print('release floor census_plus_greedy relative_excess_percent')
    for group in GROUPS:
        k = sum(n for n,w in group)
        n,w = group[0]
        floor = sum(floors[pair] for pair in group)
        cost = k-n+performance(n,w,3,greedy(n,3))[0]
        print(k,*(f'{float(x):.9f}' for x in (floor,cost,100*(cost/floor-1))))


if __name__=='__main__':
    main()
