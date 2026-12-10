# SPDX-License-Identifier: Apache-2.0
"""Reproduce fresh.md, or replay ordered private replies. Standard library only."""
from argparse import ArgumentParser
from fractions import Fraction as Q
from functools import lru_cache
from itertools import product
import sys

if not __debug__:
    raise SystemExit("Run without -O to enable all certificate checks.")

A, B, H = Q("19.013"), Q(".05259"), Q(20)
LOW, HIGH, OTHER = Q(".988"), Q("1.011"), Q("1.027")
CAP = 12_000_000
TINY = Q(1,10**18)


def series(x):
    """Log bounds for 1 <= x <= 2."""
    assert 1 <= x <= 2
    r = (x-1)/(x+1)
    lo = 2*sum(r**j/j for j in range(1,66,2))
    return lo,lo+2*r**67/(67*(1-r*r))


@lru_cache(None)
def log(x):
    x = Q(x)
    assert x>0
    k = 0
    while x<1:
        x *= 2
        k -= 1
    while x>=2:
        x /= 2
        k += 1
    l,h = series(x)
    a,b = sorted(k*y for y in series(Q(2)))
    return l+a,h+b


def root_up(x,n):
    """Upper bound on a positive nth root by integer comparisons."""
    scale = 10**22
    lo,hi = 0,scale
    target = x.numerator*scale**n
    def below(a):
        return a**n*x.denominator < target
    while below(hi):
        hi *= 2
    while hi-lo>1:
        m = (lo+hi)//2
        if below(m):
            lo = m
        else:
            hi = m
    return Q(hi,scale)


def plan(g):
    """Group index 0 is the first (.20 on plan), 1 the other."""
    p = (Q(".35"),Q(".65"))[g]
    return [(z,prob*Q(m,200),cell) for z,prob in [(1,p),(0,1-p)]
            for cell,m in enumerate([144,5,23,28])]


def weight(z):
    return (Q(-1,2),Q(3,2))[z]


def balance(t,z):
    w = t*weight(z)
    base,add = 1-w/5,9*w/5
    l,h = Q("-.1"),Q(".1")
    def gap(v):
        return 5/(base-v)+23/(base-v+add)-28/(base+v)
    assert gap(l)<0<gap(h)
    for _ in range(104):
        m = (l+h)/2
        if gap(m)>0:
            h = m
        else:
            l = m
    return l,h


def factors(t,z,v):
    w = t*weight(z)
    b = 1-w/5
    return (b,b-v,b-v+9*w/5,b+v)


def moment(t,g):
    """Enclose the signed adverse moment at exactly balanced offsets."""
    boxes = [[factors(t,z,v) for v in balance(t,z)] for z in (0,1)]
    lo = hi = 0
    for z,p,j in plan(g):
        d = weight(z)*Q(-8 if j==2 else 1,5)
        values = [p*d/row[j] for row in boxes[z]]
        lo += min(values)
        hi += max(values)
    return lo,hi


@lru_cache(None)
def tuning(g):
    scale = 10**22
    l,h = (8,9) if g==0 else (20,21)
    l,h = l*scale//1000,h*scale//1000
    assert moment(Q(l,scale),g)[1]<0<moment(Q(h,scale),g)[0]
    while h-l>1:
        m = (l+h)//2
        a,b = moment(Q(m,scale),g)
        assert b<0 or a>0
        if b<0:
            l = m
        else:
            h = m
    t = Q(l,scale)
    return t,tuple(Q(int(balance(t,z)[0]*scale),scale) for z in (0,1))


@lru_cache(None)
def factor(g,branch,hurt,extra,loss,z):
    """hurt denotes any earlier loss, loss the final loss, z noisy membership."""
    t,v = tuning(g)
    target = Q(1,10) if branch=="L" else Q(1)
    prob = target if extra else 1-target
    d = Q(1,5)-2*prob*(not hurt and not loss)
    offset = (2*extra-1)*v[z] if branch=="L" and not hurt else 0
    return 1-t*weight(z)*d+offset


def withheld_input(g,branch,hurt,extra,loss):
    """Local only. Then privatize this bit like every actual disclosure."""
    return int(factor(g,branch,hurt,extra,loss,1) <
               factor(g,branch,hurt,extra,loss,0))


def tab(g):
    t,v = tuning(g)
    return {(z,j):(p,factors(t,z,v[z])[j]) for z,p,j in plan(g)}


def check_group(g):
    table = tab(g)
    numerators = [(83679941690705568832,-30973183979331439911,92417778232965566570),
                  (206625497049856502604,-76629656383974091513,226806211743681323706)]
    t,v = tuning(g)
    assert tuple(x*10**22 for x in (t,*v))==numerators[g]
    assert all(Q(".96")+TINY<e<Q("1.04")-TINY for _,e in table.values())
    for branch in "LR":
        for bits in product((0,1),repeat=4):
            e = factor(g,branch,*bits)
            assert e>0 and (g or e>=LOW)
            hurt,extra,loss,z = bits
            if not hurt and extra and not loss:
                continue  # zero planning probability
            cell = 0 if hurt or branch=="R" else 3 if extra else 2-loss
            assert table[z,cell][1]==e
    assert max(e for _,e in table.values()) <= (HIGH,OTHER)[g]
    assert abs(sum(p/e for p,e in table.values())-1)<TINY
    lo,hi = [sum(p*log(e)[j] for p,e in table.values()) for j in (0,1)]
    assert lo>0 and hi-lo<TINY
    # Tail bound at CAP under planning via the inverse square root.
    r = sum(p*root_up(1/e,2) for p,e in table.values())
    assert log(H)[1]/2+CAP*(r-1)<log(Q(1,10**6))[0]
    print("group",g,"t and offsets",tuning(g),"log growth",float(lo))
    return lo,hi


def plain():
    """Concave tangent bound when no action balance term is used."""
    t = Q(".00450102425")
    total = slope = 0
    for z,p,j in plan(0):
        x = weight(z)*Q(-8 if j==2 else 1,5)
        total += p*log(1-t*x)[1]
        slope -= p*x/(1-t*x)
    # A positive plain factor needs 0 <= t < 5/4 on this support.
    assert total+Q(5,4)*abs(slope)<Q(".000003144")


def checks():
    plain()
    i,j = check_group(0)
    k,l = check_group(1)
    assert j+TINY<k
    lower = Q(".9")*log(19)[0]/(j+TINY)
    assert lower>Q("452963.9")
    # Terminal values on success and failure and a stopped inverse estimate.
    assert (1-B*LOW)/(A-B*LOW)<Q(".05")
    crude = log(A*HIGH)[1]/i
    err = TINY*crude/B
    fmin = (1-err-1/A)/(1/(B*LOW)-1/A)
    fmax = (1+err-1/(A*HIGH))/(1/B-1/(A*HIGH))
    assert 0<fmin<fmax and fmax+Q(2,10**6)<Q(".05")
    first = ((1-fmin)*log(A*HIGH)[1]+fmin*log(B)[1])/i
    separate = first+(1-fmin)*log(H*OTHER)[1]/k
    # Joint moment for parallel observations. The same noisy bit is
    # complemented when interpreted as second-group membership.
    pair = 0
    second = tab(1)
    for (z,h),(p,e) in tab(0).items():
        q,d = second[1-z,h]
        assert p==q
        pair += p*root_up(e**72/d**35,100)
    assert pair<Q(".99999991")
    # exp(1) > 2.71828 by the log check below.
    assert log(Q("2.71828"))[1]<1
    delay = root_up((H*OTHER)**35/A**72,100)/(Q("2.71828")*Q(".35")*k)
    parallel = first+delay
    print("lower, first, parallel, separate",*[float(x) for x in
                                              (lower,first,parallel,separate)])
    print("first failure probability bounds",float(fmin),float(fmax))
    assert first<455490 and Q(".04936")<fmin<fmax<Q(".049991")
    assert parallel<461790 and parallel/lower<Q("1.02")
    assert separate<505331 and separate/lower<Q("1.12")


SCALE = 10**25


@lru_cache(None)
def bounds(x):
    a,b = log(x)
    return int(a*SCALE)-1,int(b*SCALE)+1


class Product:
    def __init__(self):
        self.n = self.lo = self.hi = 0
        self.counts = {}
        self.passed = False

    def add(self,e):
        a,b = bounds(e)
        self.lo += a
        self.hi += b
        self.counts[e] = self.counts.get(e,0)+1
        self.n += 1

    def compare(self,x):
        a,b = bounds(x)
        if self.lo>b:
            return 1
        if self.hi<a:
            return -1
        # Exact fallback for a tie or near tie. Usually never reached.
        value = Q(1)
        for e,n in self.counts.items():
            value *= e**n
        return (value>x)-(value<x)


def replay(mode,stream):
    """For separate tests the bit always names the currently tested group."""
    a,b = Product(),Product()
    for n,line in enumerate(stream,1):
        branch,*bits = line.split()
        if branch not in ("L","R") or len(bits)!=4 or set(bits)-{"0","1"}:
            raise ValueError(f"bad record {n}")
        hurt,extra,loss,z = map(int,bits)
        second = mode=="parallel" or a.passed
        if not a.passed:
            a.add(factor(0,branch,hurt,extra,loss,z))
            if a.compare(B)<=0:
                return "stop without certificate",n
            a.passed = a.compare(A)>=0
        if second and not b.passed:
            b.add(factor(1,branch,hurt,extra,loss,1-z if mode=="parallel" else z))
            b.passed = b.compare(H)>=0
        if a.passed and b.passed:
            return "certificate",n
        if (a.n>=CAP and not a.passed) or (b.n>=CAP and not b.passed):
            return "stop without certificate",n
    return "unfinished",a.n,b.n


if __name__=="__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("mode",nargs="?",choices=["parallel","separate"])
    args = parser.parse_args()
    if args.mode:
        print(*replay(args.mode,sys.stdin))
    else:
        checks()
        assert replay("parallel",["L 0 0 0 0"]*900)[0]=="stop without certificate"
        assert replay("separate",["L 0 0 0 1"]*500)[0]=="certificate"
