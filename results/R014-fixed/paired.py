# SPDX-License-Identifier: Apache-2.0
"""Exact witnesses for paired.md. Standard library only."""
import sys
from pathlib import Path
from fractions import Fraction as Q
from functools import lru_cache
from argparse import ArgumentParser

sys.path.insert(0,str(Path(__file__).resolve().parent))
import fresh

if not __debug__:
    raise SystemExit("Run without -O to enable all certificate checks.")

P = list(map(Q,(".72",".025",".115",".14")))
D = [Q(1,5),Q(1,5),Q(-8,5),Q(1,5)]
SIGN = [0,-1,-1,1]
INPUT = [Q(".2"),Q(".8"),Q(0)]
LAM = Q(".9808035342063135")
# Channel columns give probabilities on disclosed first, disclosed second,
# withheld. Messages in a column are distinguished by their channel tag.
K = []
for j in range(3):
    col = [Q(1+2*(i==j),4) for i in range(3)]
    K.append([col,[1-z for z in col]])
for a,b in [(3,1),(1,3)]:
    K.append([[Q(a if i==j else b,a+2*b) for i in range(3)]
              for j in range(3)])
RARE = list(map(Q,(".04731681391122855",".03880073673879464",
                   ".07915591970798097",".0443113033784126")))
BINARY = [1,1,0,0]
SCALE = 1+Q(1,10**12)


def dot(a,b):
    return sum(u*v for u,v in zip(a,b))


def witness(g):
    # Relative to each planning row. Enforce exact boundary, action
    # balance and unit total rather than relying on decimal roundoff.
    data = [
        (".20159461029227355 .2075217141812135",
         ".798736747021412 .7940647630757284 .8054200508447827",
         ".0006368078456953 .0030018411378454 .0018127205282718 .0011316583940249"),
        (".8067063354223382 .831502280238946",
         ".1936229980747008 .1700597223090616 .2254572094727074",
         ".006223680971179 .029444979974618 .0243397570604959 .0152463778462533")]
    own,other,missing = [list(map(Q,s.split())) for s in data[g]]
    own.append((144*own[0]+10*own[1])/161)
    for v in (own,other):
        v.append((5*v[1]+23*v[2])/28)
    assert dot(own,[p*d for p,d in zip(P,D)])==0
    mass = dot(own,P)+dot(other,P)
    labels = [own,other] if g==0 else [other,own]
    rows = []
    for h in range(4):
        r = [v[h]/mass for v in labels]+[missing[h]/mass]
        r[g if h<2 else 1-g] -= r[2]
        assert min(r)>0
        rows.append(r)
    assert dot(P,list(map(sum,rows)))==1
    return rows


QROW = [witness(0),witness(1)]


def modes(h):
    return [(BINARY[h],1-RARE[h]),(3,RARE[h])]


def plan(h):
    for j,w in modes(h):
        for c in K[j]:
            yield c,w*dot(c,INPUT)


def ratio(g,h,c):
    return dot(c,INPUT)/dot(c,QROW[g][h])


def avg(g,h,y):
    return sum(w*c[y]*ratio(g,h,c) for j,w in modes(h) for c in K[j])


def controls(g):
    t = 5*(1-avg(g,0,g))
    v = [avg(g,3,y)-1+t*D[3]*(y==g) for y in range(2)]
    assert t>0
    return t,v


CONTROL = [controls(0),controls(1)]


def limit(g,h,y,d):
    t,v = CONTROL[g]
    return 1-t*d*(y==g)+SIGN[h]*v[y]


def off(g,h,d):
    return min(limit(g,h,y,d) for y in (0,1))


def log(x):
    a,b = fresh.bounds(x)
    return Q(a,fresh.SCALE),Q(b,fresh.SCALE)


def rates():
    logs = [0,0]
    upper = 0
    for h,p in enumerate(P):
        for g in (0,1):
            for y in (0,1):
                assert max(avg(g,h,y),avg(g,h,2))/SCALE<=limit(g,h,y,D[h])
            for c,w in plan(h):
                logs[g] += p*w*log(ratio(g,h,c)/SCALE)[0]
        # Include every three-input private mechanism via the five refinements.
        worst = []
        for channel in K:
            worst.append(sum(l*dot(c,INPUT)*log(ratio(g,h,c))[1]
                             for g,l in enumerate((LAM,1-LAM)) for c in channel))
        upper += p*max(worst)
    return logs,upper


def bet(e):
    return 1+Q(".6")*(e-1)


RESERVE = Q(".01")
EXTRA_CAP = 2_000_000
I = Q(".0000057457333")
J = Q(".0000057457344")


def finite():
    # Keep a marginally smaller second log drift coefficient than the true
    # drift ratio. The resulting difference walk has nonpositive drift.
    A,B,H = fresh.A,fresh.B,fresh.H
    low,high,other = fresh.LOW,fresh.HIGH,fresh.OTHER
    r = Q(".8389")
    mean = var = tail = inverse = 0
    for h,p in enumerate(P):
        for c,w in plan(h):
            e,f = [ratio(g,h,c)/SCALE for g in range(2)]
            assert low<=e<=high and f>0
            a,b = log(e)
            d,u = log(bet(f))
            mean += p*w*(r*b-d)
            var += p*w*max((r*a-u)**2,(r*b-d)**2)
            tail += p*w*fresh.root_up(1/e,2)
            inverse += p*w/e
    assert inverse==SCALE and mean<0
    for h,d in [(0,Q(-9,5)),(3,Q(0))]:
        assert off(0,h,d)>=low and off(1,h,d)>0
    crude = log(A*high)[1]/I
    fmin = (1-1/A)/(1/(B*low)-1/A)
    fmax = (1+(SCALE-1)*crude/B-1/(A*high))/(1/B-1/(A*high))
    assert (1-B*low)/(A-B*low)<Q(".05")
    assert log(A)[1]/2+fresh.CAP*(tail-1)<log(Q(1,10**6))[0]
    assert fmax+Q(2,10**6)<Q(".05")
    first = ((1-fmin)*log(A*high)[1]+fmin*log(B)[1])/I
    k = q = 0
    for p,e in fresh.tab(1).values():
        assert 0<e<=other
        k += p*log(e)[0]
        q += p*fresh.root_up(1/e,2)
    assert log(H/RESERVE)[1]/2+EXTRA_CAP*(q-1)<log(Q(1,10**6))[0]
    C = log(H*other/(1-RESERVE))[1]-r*log(A)[0]
    extra = (C+fresh.root_up(C*C+first*var,2))/(2*k)
    assert first<463783 and extra<27193 and var<Q(".0000137")
    print("first failure upper, mean first, additional, total",
          *map(float,(fmax,first,extra,first+extra)))
    return first+extra


def check():
    logs,upper = rates()
    assert min(logs)>I and upper<J and J/I<Q("1.0000002")
    lower = Q(".9")*log(19)[0]/J
    print("log growth lower bounds, information upper, mean necessary",
          *map(float,(*logs,upper,lower)))
    total = finite()
    assert lower>Q("461210.85") and total<490975 and total/lower<Q("1.0646")
    print("finite ratio upper",float(total/lower))


def row(branch,hurt,extra,loss):
    if branch!="L" or hurt:
        return 0
    return 3 if extra else 2-loss


@lru_cache(None)
def score(branch,hurt,extra,loss,msg):
    h = row(branch,hurt,extra,loss)
    # B1 reports yes on the randomized binary question. B0 reports no.
    # T0, T1, T2 are the direct ternary outputs, in input order.
    if msg in ("B1","B0"):
        c = K[BINARY[h]][int(msg=="B0")]
    elif msg in ("T0","T1","T2"):
        c = K[3][int(msg[1])]
    else:
        raise ValueError("expected B1, B0, T0, T1 or T2")
    if not hurt and extra and not loss:
        d = Q(0) if branch=="L" else Q(-9,5)
        return tuple(off(g,h,d) for g in (0,1))
    return tuple(ratio(g,h,c)/SCALE for g in (0,1))


def replay(stream):
    one,two,cash = fresh.Product(),fresh.Product(),fresh.Product()
    switched = False
    for n,line in enumerate(stream,1):
        branch,*bits,msg = line.split()
        if branch not in ("L","R") or len(bits)!=3 or set(bits)-{"0","1"}:
            raise ValueError(f"bad record {n}")
        history = (branch,*map(int,bits))
        if not switched:
            a,b = score(*history,msg)
            one.add(a)
            two.add(bet(b))
            if one.compare(fresh.B)<=0:
                return "stop without certificate",n
            switched = one.compare(fresh.A)>=0
            if not switched and one.n>=fresh.CAP:
                return "stop without certificate",n
        else:
            if msg not in ("0","1"):
                raise ValueError("expected second-group bit after switch")
            e = fresh.factor(1,*history,int(msg))
            cash.add(e)
            two.add(e)
        if switched and (two.compare(fresh.H/(1-RESERVE))>=0 or
                         cash.compare(fresh.H/RESERVE)>=0):
            return "certificate",n
        if cash.n>=EXTRA_CAP:
            return "stop without certificate",n
    return "unfinished",one.n,cash.n


if __name__=="__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--replay",action="store_true",help="read records in order from stdin")
    if parser.parse_args().replay:
        print(*replay(sys.stdin))
    else:
        check()
        assert replay(["L 0 0 0 B0"]*900)[0]=="stop without certificate"
        n = 1
        x = score("L",0,0,0,"B1")[0]
        while x**n<fresh.A:
            n += 1
        assert replay(["L 0 0 0 B1"]*n+["L 0 0 0 1"]*500)[0]=="certificate"
