# SPDX-License-Identifier: Apache-2.0
"""Invitation games. Exact shares use the full eligible population as the unit."""
from fractions import Fraction as F
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
from audit import H,M,Q,separation

P = F(1,10)
G = (H-P)/4
D = G/M
T = M*P+H*(1-P)


def repeated(beta,rho=F(1),flip=F(0),missing=F(0)):
    assert 0<beta<=rho<=1 and 0<=missing<=G
    d = (G-missing)/(M*(1-missing))
    return separation(flip)*beta*d/(rho*(1-d)+beta*d)


def pooled(beta,flip=F(0)):
    return separation(flip)*G/max(M,(T+H*beta)**2/(4*H*beta))


def blind(beta,flip=F(0)):
    return separation(flip)*D*4*beta/(1+beta)**2


def allocate(beta,bad,good):
    cost = M*bad+H*good
    c = min(1/M,beta/cost) if cost else 1/M
    return c*M,c*H


def paired(flip):
    # Proposals from two different labels, with the disagreement mass removed.
    for x in range(4):
        for y in range(x):
            tabs = []
            for w in (x,y):
                tabs.append({(j,z):((1-flip) if j[w]==z else flip)/3 for j in Q for z in "01"})
            def erase(a,b):
                out = {}
                for (j,z),v in a.items():
                    keep = min(v,b[j,z])
                    out[j,z] = keep
                    out[j,"?"] = out.get((j,"?"),0)+v-keep
                return out
            a,b = tabs
            common = erase(a,b)
            assert common==erase(b,a)
            assert sum(v for (j,z),v in common.items() if z=="?")==separation(flip)


def witness():
    # One cycle is 680*j blocks of a common size. The skip blocks have
    # identical public loss flags and differ only in their private group.
    for j in (1,2,7,100):
        n = 680*j
        moved = n*D+1
        assert moved.denominator==1 and moved<=n*P/4
        plan = {(b,w):n*(P if b else 1-P)/4 for w in range(4) for b in (0,1)}
        common = dict(plan)
        common[1,1] -= moved
        bad = dict(common)
        bad[1,0] += moved
        assert min(common.values())>=0
        assert sum(common.values())+moved==n and sum(bad.values())==n
        assert all(M*plan[1,w]-H*plan[0,w]==-n*G for w in range(4))
        assert M*bad[1,0]-H*bad[0,0]==M
    for f in (F(0),F(1,4)):
        paired(f)


def grid():
    # Cross-check the pooled design and the exact adversarial choice.
    count = 0
    for beta in map(F,("0.01","0.05","0.10","0.11","0.20","0.50","1")):
        for i in range(11):
            for j in range(91):
                bad,good = F(i,100),F(j,100)
                r,s = allocate(beta,bad,good)
                spend = r*bad+s*good
                volume = 1-bad-good+spend
                assert 0<r<=1 and 0<s<=1 and spend<=beta
                assert min(r/M,s/H)*G*separation(0)>=pooled(beta)*volume
                count += 1
        risk = (T+H*beta)**2/(4*H*beta)
        if risk>M:
            good = (1-P+beta-M*P/H)/2
            assert G/H<good<1-P
            r,s = allocate(beta,P,good)
            assert r*P+s*good==beta
            assert M/r==H/s
            assert (1-P-good+beta)*M/r==risk
            assert D<P/4 and G/H<(1-P)/4
        z = (1+beta)/2
        assert z>=D and z>=beta
        assert separation(0)*D*(beta/z)/(1-z+beta)==blind(beta)
        print("budget",beta,"repeated, pooled blind, pooled stratified",
              *[round(float(f(beta)*100),6) for f in (repeated,blind,pooled)],"percent")
    print("pooled designs checked",count)


def dilution():
    beta = F(1,10)
    for rho in map(F,("1","1/2","1/4","1/10")):
        d = repeated(beta,rho)
        assert d*(rho*(1-D)+beta*D)==separation(0)*beta*D
        assert 1-d*(rho-beta)/(separation(0)*rho)>0
        print("nomination rate",rho,"critical refusal",d,float(100*d),"percent")
    assert repeated(beta,beta)==F(1,102)
    assert repeated(beta,F(1),F(1,4))*2==repeated(beta)
    # The worst common disclosure pattern occurs at s=D at the boundary.
    d = repeated(beta)
    for j in range(1001):
        s = F(j,1000)
        v = (1-s)+beta*s
        r = d*v/separation(0)
        assert min(r/beta,s+(r-beta*s))<=D


def unregistered():
    # Plan omits good outcomes of label zero. Their loss flags change off plan.
    beta = F(1,10)
    for t in map(F,("0",".002",".005",".01","1/80")):
        moved = (G-t)/M
        assert t<(1-P)/4 and moved<P/4
        assert M*(P/4+moved+t)-H*((1-P)/4-t)==0
        for r in (F(1),beta):
            cap = repeated(beta,r,missing=t)
            assert cap*(r*(1-t-moved)+beta*moved)==separation(0)*beta*moved
        print("unregistered",t,"repeated, equal rates",
              *[round(float(100*repeated(beta,r,missing=t)),6) for r in (F(1),beta)],"percent")


if __name__=="__main__":
    if not __debug__:
        raise SystemExit("Assertions required")
    witness()
    dilution()
    grid()
    unregistered()
