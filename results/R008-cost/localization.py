"""Sharp fixed-release price when h errors have unknown locations.

A nomination marks b likely errors, c likely correct answers, and leaves
n anonymous. Cost is evaluated when nominations are right and the anonymous
part has h errors. Safety is checked on every table, including wrong guesses.
"""
import argparse
from fractions import Fraction as Q
import json
from math import factorial,lcm,perm
from pathlib import Path
from secrets import SystemRandom
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import rank
from symmetric import ALPHA,C,greedy,integer,performance,require,unique

LIMIT = 3
PANELS = {'A':(384,19),'D':(598,35),'E':(384,25),'F':(384,13),'K':(289,14),'M':(519,24)}


def states(n,h):
    for t in range(n,-1,-1):
        for e in range(max(0,h-(n-t)),min(h,t)+1):
            yield t,e


def best(n,h,b,c,l,prices):
    """Integer Bellman maximization of saved reads minus priced failures."""
    terms = [(m,s,v/(C(n,m)*C(c,s))) for (m,s),v in prices.items() if v]
    scale = lcm(C(n,h),*(v.denominator for m,s,v in terms))
    terms = [(m,s,int(v*scale)) for m,s,v in terms]
    unit = scale//C(n,h)
    # Once j exceeds the allowance, only the largest j can improve savings.
    js = list(range(min(l,b)+1))+([b] if b>l else [])
    choices = [(i,j,[C(i,s) if d+s+j>l else 0
                      for d in range(l+2) for s in range(c+1)])
               for i in range(c+1) for j in js]
    later = [0]*(h+2)
    stops = {}
    for t,e in states(n,h):
        left = n-t
        value = later[e]+later[e+1]
        reward = unit*C(left,h-e)
        charges = [(min(m-e,l+1)*(c+1)+s,z*C(left,m-e))
                   for m,s,z in terms if e<=m<=e+left]
        for i,j,penalty in choices:
            now = (left+i+j)*reward-sum(z*penalty[d] for d,z in charges)
            if now>value:
                value = now
                stops[t,e] = i,j
        later[e] = value
    return Q(later[0],scale),stops


def counts(n,h,stops):
    """Reachable early stops, with ordered prefix counts. Default is census."""
    mass = {0:1}
    selected = []
    for t in range(n+1):
        more = {}
        for e,a in mass.items():
            if not e<=h<=e+n-t:
                continue
            if (t,e) in stops:
                selected.append((t,e,*stops[t,e],a))
            elif t<n:
                more[e] = more.get(e,0)+a
                more[e+1] = more.get(e+1,0)+a
        mass = more
    return tuple(selected)


def risk(n,c,l,m,s,plan):
    return Q(sum(a*C(n-t,m-e)*C(i,s)
                 for t,e,i,j,a in plan if m-e+j+s>l),C(n,m)*C(c,s))


def saved(n,h,plan):
    return Q(sum((n-t+i+j)*a*C(n-t,h-e) for t,e,i,j,a in plan),C(n,h))


def alternatives(n,c):
    return [(m,s) for s in range(c+1) for m in range(n+1)]


def solve(n,h,b,c,l,active=None):
    """Column and constraint generation. Verification does not run simplex."""
    sys.path.insert(0,str(HERE.parent/'R008-transfer'))
    import optimum
    if active is None:
        active = [(m,s) for m,s in alternatives(min(n,h+l+1),c)]
    columns = {}

    def choose(y):
        score,stops = best(n,h,b,c,l,dict(zip(active,y[1:])))
        plan = counts(n,h,stops)
        if plan not in columns:
            columns[plan] = [Q(1)]+[risk(n,c,l,m,s,plan) for m,s in active]
        return score-y[0],(0,plan)

    y,lot = optimum.simplex(len(active)+1,lambda key:columns[key[1]],choose)
    lot = [(key[1],v) for key,v in lot]
    worst,m,s = max((sum(v*risk(n,c,l,m,s,p) for p,v in lot),m,s)
                    for m,s in alternatives(n,c))
    if worst>ALPHA:
        require((m,s) not in active,'infeasible basis')
        return solve(n,h,b,c,l,active+[(m,s)])
    return dict(n=n,h=h,b=b,c=c,limit=l,reads=str(n+b+c-y[-1]),
                prices=[[m,s,str(v)] for (m,s),v in zip(active,y[1:]) if v],
                plans=[[str(v),[list(row[:-1]) for row in p]] for p,v in lot])


def verify(row):
    """Check all null counts exactly and match the dual to the lottery."""
    n,h,b,c,l = [row[key] for key in ('n','h','b','c','limit')]
    for x in (n,h,b,c,l):
        integer(x,x)
    integer(h,n)
    prices = {(integer(m,n),integer(s,c)):Q(v) for m,s,v in row['prices']}
    require(len(prices)==len(row['prices']) and all(v>=0 for v in prices.values()),'prices')
    bound,_ = best(n,h,b,c,l,prices)
    mass = gain = Q(0)
    failure = dict.fromkeys(alternatives(n,c),Q(0))
    for prob,plan in row['plans']:
        p = Q(prob)
        require(p>0,'mass')
        stops = {(integer(t,n),integer(e,t)):(integer(i,c),integer(j,b)) for t,e,i,j in plan}
        hist = counts(n,h,stops)
        require(len(hist)==len(stops)==len(plan),'unreachable or repeated stops')
        mass += p
        gain += p*saved(n,h,hist)
        for m,s in failure:
            failure[m,s] += p*risk(n,c,l,m,s,hist)
    require(mass<=1 and max(failure.values())<=ALPHA,'infeasible lottery')
    require(bound+ALPHA*sum(prices.values())==gain,'primal/dual mismatch')
    cost = n+b+c-gain
    require(cost==Q(row['reads']),'wrong cost')
    return cost


def execute(plan,tail,nominees,holes,check):
    """Run one plan on pre-shuffled tail and holes. The callback corrects.

    check(item) must read its exact reference, correct the released answer
    and return whether the original answer was wrong. Charge distinct reads.
    """
    def read(item):
        wrong = check(item)
        require(wrong in (0,1),'need a correctness bit')
        return int(wrong)

    stops = {(t,e):(i,j) for t,e,i,j in plan}
    t = e = 0
    while (t,e) not in stops and t<len(tail):
        e += read(tail[t])
        t += 1
    i,j = stops.get((t,e),(0,0))
    contradicted = False
    for item in holes[i:]:
        if read(item):
            contradicted = True
    for item in nominees[j:]:
        read(item)
    if contradicted:
        for item in tail[t:]+holes[:i]+nominees[:j]:
            read(item)
        return len(tail)+len(nominees)+len(holes)
    return t+len(nominees)-j+len(holes)-i


def audit(row,tail,nominees,holes,check):
    """Execute a verified lottery. Freeze row and disjoint item IDs first."""
    verify(row)
    tail,nominees,holes = map(list,(tail,nominees,holes))
    require((len(tail),len(nominees),len(holes))==(row['n'],row['b'],row['c']),'sizes')
    ids = tail+nominees+holes
    require(len(set(ids))==len(ids),'duplicate ID')
    rng = SystemRandom()
    rng.shuffle(tail)
    rng.shuffle(holes)
    scale = lcm(*(Q(p).denominator for p,_ in row['plans']))
    draw = rng.randrange(scale)
    for p,plan in row['plans']:
        draw -= int(scale*Q(p))
        if draw<0:
            return execute(plan,tail,nominees,holes,check)
    return execute([],tail,nominees,holes,check)


def rank_average(n,h,b,c,l):
    """Mean cost of rank.audit for order b errors, c holes, anonymous tail."""
    k = n+b+c
    total = Q(0)
    for u,p in rank.sizes(k,l+1):
        def read(r):
            return 1-Q(C(u,r+1),C(k,r+1))
        front = sum(read(h+j) for j in range(b))
        if c:
            front += c*read(h)
        tail = sum(read(j) for j in range(h))
        if n>h:
            tail += Q(n-h,h+1)*sum(read(j) for j in range(h+1))
        total += p*(front+tail)
    return total


def cases(k,w):
    for h in (0,1,2,4):
        if h<=w:
            yield k-w+h,h,w-h,0,LIMIT
    if 0<w<k:
        yield k-w,1,w-1,1,LIMIT


def generate(k,w):
    rows = []
    for case in cases(k,w):
        row = solve(*case)
        cost = verify(row)
        print(k,w,case,float(cost),flush=True)
        rows.append(row)
    return rows


def source_counts(data):
    import inputs
    result = {}
    for name,rows,*_ in [*inputs.load(data),*inputs.final(data)]:
        kept = sorted(rows,key=lambda r:-abs(r[-2]))[:-16]
        result[name] = len(kept),sum((x>0)!=y for *_,x,y in kept)
    return result


def report(name,k,w,rows,rebuild):
    require(len(rows)==len(list(cases(k,w))),'missing cases')
    for case,row in zip(cases(k,w),rows):
        require(tuple(row[key] for key in ('n','h','b','c','limit'))==case,'case mismatch')
        cost = verify(row)
        if rebuild:
            require(row==solve(*case),'rebuild differs')
        n,h,b,c,l = case
        if h==0:
            baseline = cost
        simple = b+c+performance(n,h,l,greedy(n,l))[0]
        cleanup = rank_average(*case)
        require(min(simple,cleanup)>=cost>=baseline,'cost order')
        print(name,k,w,h,c,*(f'{float(x):.6f}' for x in (cost,cost-baseline,simple,cleanup)))


class Box:
    """Closed rational intervals for the asymptotic proof."""
    def __init__(self,a,b=None):
        self.lo,self.hi = Q(a),Q(a if b is None else b)
        require(self.lo<=self.hi,'empty interval')

    def __neg__(self):
        return Box(-self.hi,-self.lo)

    def __add__(self,x):
        x = box(x)
        return Box(self.lo+x.lo,self.hi+x.hi)

    __radd__ = __add__

    def __sub__(self,x):
        return self+(-x)

    def __rsub__(self,x):
        return x+(-self)

    def __mul__(self,x):
        x = box(x)
        products = [a*b for a in (self.lo,self.hi) for b in (x.lo,x.hi)]
        return Box(min(products),max(products))

    __rmul__ = __mul__

    def __truediv__(self,x):
        x = box(x)
        require(x.lo>0,'nonpositive denominator')
        return self*Box(1/x.hi,1/x.lo)

    def __pow__(self,p):
        require(p>=0,'negative power')
        value = Box(1)
        for _ in range(p):
            value = value*self
        return value

    def decimal(self):
        require(round(self.lo,9)==round(self.hi,9),'ambiguous rounding')
        return f'{float(round(self.lo,9)):.9f}'


def box(x):
    return x if isinstance(x,Box) else Box(x)


def polynomial(coeff,x):
    return sum(a*x**i for i,a in enumerate(coeff))


def dual_signs(h,x):
    # excess holds H_{e+1} on [x_{e+1},1]. There it is one polynomial.
    excess = [Box(0)]*4
    for e in range(h,-1,-1):
        a = perm(h,e)
        u = x[e]
        b = (a*u**(h-e)-polynomial(excess,u))/u**3
        require(b.lo>0,'price sign')
        derivative = excess.copy()
        derivative[3] += b
        derivative[h-e] -= a
        if h-e==4:
            # Exceptional initial state. Translate D by the second threshold.
            v = x[1]
            shifted = [sum(z*C(j,i)*v**(j-i) for j,z in enumerate(derivative) if j>=i)
                       for i in range(len(derivative))]
            require(len(shifted)==8 and all(z.hi<0 for z in shifted[:3])
                    and all(z.lo>0 for z in shifted[3:]),'Descartes signs')
            require((b*v**4/4-v**5/5).hi<0,'endpoint integral')
        excess = [Box(0)]+[z/(i+1) for i,z in enumerate(derivative)]
        excess[0] = -polynomial(excess,u)


def limits():
    """Prove the threshold brackets and dual signs. See localization.md."""
    centers = ['.47287080450158790665084805994360751028509840130587',
               '.31622776601683793319988935444327185337195551393252',
               '.25662012961202221198943056981642917759187530599514',
               '.21701622611258073495732287212450501111381978389842',
               '.18804173644626020406006192908526603706030435904446']
    xs,volumes = [],[]
    for e,center in enumerate(centers):
        radius = Q(1,10**(46-5*e))
        u = Box(Q(center)-radius,Q(center)+radius)
        require(0<u.lo<u.hi<(xs[-1].lo if xs else 1),'threshold order')

        def volume(v,d):
            return ((1-v)**d/factorial(d)
                    -sum(volumes[j]*(xs[j]-v)**(d-j)/factorial(d-j) for j in range(d)))

        m = e+4
        prior = sum(perm(m,j)*a*x**(m-j) for j,(a,x) in enumerate(zip(volumes,xs)))
        def risk_at(v):
            return prior+perm(m,e)*volume(v,e)*v**4
        require(risk_at(Box(u.lo)).hi<ALPHA<risk_at(Box(u.hi)).lo,'root bracket')
        a = volume(u,e)
        derivative = volumes[e-1]-volume(u,e-1) if e else Box(0)
        require(a.lo>0 and (4*a+u*derivative).lo>0,'simple root')
        xs.append(u)
        volumes.append(a)
        dual_signs(e,xs)
        cost = 1-sum(perm(e,j)*v*x**(e-j+1) for j,(v,x) in enumerate(zip(volumes,xs)))
        yield u.decimal(),cost.decimal()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--rebuild',action='store_true',help='also regenerate and compare every witness')
    parser.add_argument('--data',type=Path,help='check aggregate release counts against local sources')
    parser.add_argument('--new',nargs=3,metavar=('K','W','OUTPUT'),help='solve another release')
    args = parser.parse_args()
    if args.new:
        k,w = map(int,args.new[:2])
        require(0<=w<=k,'release counts')
        rows = generate(k,w)
        report('new',k,w,rows,False)
        with Path(args.new[2]).open('x',encoding='ascii',newline='\n') as out:
            print(json.dumps(rows,indent=1),file=out)
        return
    if args.data:
        require(source_counts(args.data)==PANELS,'source counts differ')
    data = json.loads((HERE/'localization.json').read_text(encoding='ascii'),object_pairs_hook=unique)
    require(set(data)==set(PANELS),'panel mismatch')
    print('panel k w dispersed holes optimum premium census_plus_greedy rank_average')
    for name,(k,w) in PANELS.items():
        report(name,k,w,data[name],args.rebuild)
    print('dispersed threshold_unread_fraction limiting_cost_fraction')
    for h,(x,cost) in enumerate(limits()):
        print(h,x,cost)


if __name__=='__main__':
    main()
