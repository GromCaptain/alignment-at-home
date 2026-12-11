# SPDX-License-Identifier: Apache-2.0
"""Independent formulation of the adverse completions. Shares the exact LP routine."""
from fractions import Fraction as F
from itertools import product
from pathlib import Path
import random
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
import decide as d
from linear import dot, maximize

STATES = tuple(product(d.FULL,d.FULL,"01"))


def payoff(s,x):
    n,p,y = s
    risk = [F(0)]*4
    for i,probability in enumerate(x):
        if not probability:
            continue
        r = (n,p)[i//4]
        ask = (False,r[0]=="0",r[0]=="1",True)[i%4]
        out = r[1] if ask else r[0]
        if out != y:
            risk[0] += probability
            if n[0]==y:
                risk[1+int(y)] += probability
        risk[3] += probability*ask
    risk[3] += 1-sum(x)
    return risk


def full_lp(g,values):
    # The dual bound t - sum(lower*price) uses t=1+u-v for a feasible start.
    mass = sum(g[2].values())
    cells = [(i,c) for i,a in enumerate(g) for c in sorted(a) if c!="?"]
    rows = [((-1,1)+tuple(int(s[i]==c) for i,c in cells),1-v)
            for s,v in zip(STATES,values,strict=True)]
    obj = [-1,1]+[g[i][c]/mass for i,c in cells]
    saving,_,weights = maximize(rows,obj)
    assert sum(weights)==1 and min(weights)>=0
    for i,c in cells:
        assert sum(w for w,s in zip(weights,STATES) if s[i]==c)*mass>=g[i][c]
    assert dot(weights,values)==1-saving
    return (1-saving)*mass


def full(groups,x):
    table = [payoff(s,x) for s in STATES]
    return tuple(sum(full_lp(g,v) for g in groups) for v in zip(*table))


def parity(groups):
    v = [sum(map(int,(n[0],p[0],y)))%2 for n,p,y in STATES]
    hi = sum(full_lp(g,v) for g in groups)
    lo = 1-sum(full_lp(g,[1-b for b in v]) for g in groups)
    return lo,hi


def realize(groups,kind,target):
    """Produce one common adverse world for a whole supporting row, including unused plans."""
    cells = [(w,s) for w in range(len(groups)) for s in STATES]
    limits = []
    def require(row,b,exact=False):
        if exact:
            limits.append((tuple(row)+(0,),b))
        limits.append((tuple(-v for v in row)+(b,),0))
    for w,g in enumerate(groups):
        require([int(i==w) for i,s in cells],sum(g[2].values()),True)
        for j,arm in enumerate(g):
            for c,m in arm.items():
                if c!="?":
                    require([int(i==w and s[j]==c) for i,s in cells],m)
    k = ("error","holder","applicant","saving").index(kind)
    for plan,b in enumerate(target):
        policy = [int(i==plan) for i in range(8)]
        vals = {s:payoff(s,policy)[k] for s in STATES}
        require([1-vals[s] if k==3 else vals[s] for w,s in cells],b,True)
    value,x,_ = maximize(limits,[0]*len(cells)+[1])
    assert value==1 and sum(x[:-1])==sum(sum(g[2].values()) for g in groups)
    return [(w,"".join(s),str(m)) for (w,s),m in zip(cells,x[:-1],strict=True) if m]


def proof(groups):
    x,r,dual = d.solve(groups)
    bound = [F(0)]*9
    rhs = F(0)
    for kind,weight,row,c in dual:
        assert weight>0 and kind in ("error","holder","applicant","saving")
        k = ("error","holder","applicant","saving").index(kind)
        assert c==(*d.CAPS,0)[k] and row[-1]==int(k==3)
        raw = tuple(-v if k==3 else v for v in row[:8])
        witness = realize(groups,kind,raw)
        print(kind,"weight",weight,"witness atoms",len(witness))
        bound = d.add(bound,row,weight)
        rhs += weight*c
    assert min(bound[:8])>=0 and bound[-1]==1 and rhs==1-r[3]
    assert full(groups,x)==r
    print("minimum forms certified",1-rhs)


def main():
    g = d.load(Path(__file__).with_name("case.json"))
    x,r,_ = d.solve(g)
    assert r == full(g,x)
    print("full LP optimum-policy risks",*r)
    print("sharp odd interval",*parity(g))
    rng = random.Random(190414)
    tests = 0
    for i in range(32):
        raw = []
        for j in range(3):
            keys = ("0","1","?") if j==2 else (*d.FULL,"?")
            a = {k:0 for k in keys}
            for _ in range(9):
                a[rng.choice(keys)] += 1
            if i<8:
                a = {("?" if i>>j&1 else keys[0]):9}
            raw.append(a)
        groups = d.parse([dict(zip("NPY",raw))])
        weights = [rng.randrange(10) for _ in range(9)]
        policies = [[F(w,sum(weights)) for w in weights[:8]]]
        if i<8:
            policies.append(d.solve(groups)[0])
        for x in policies:
            a = full(groups,x)
            b = d.evaluate(groups,x)
            assert a==b, (raw,x,a,b)
            tests += 1
    print("other comparisons including all missing patterns",tests)
    proof(g)


if __name__=="__main__":
    if not __debug__:
        raise SystemExit("Assertions required")
    main()
