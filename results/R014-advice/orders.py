# SPDX-License-Identifier: Apache-2.0
"""Construct compatible potential orders, check every route and the split test."""
from collections import defaultdict
from fractions import Fraction as F
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
from audit import test
from matching import ROUTES

# S, protected report, reference
PROTECTED = {(i>>2,(i>>1)&1,i&1):F(n,1000)
             for i,n in enumerate((241,55,259,45,51,245,49,55))}
XS = (F(".3"),F(".3"),F(".3"),F(".1"))


def orders(u,first):
    # Movement from protected report to ordinary report.
    moves = {(1,1,0):F(".004"), (0,1,int(first)):F(".004")+u,
             (0,0,int(not first)):u}
    joint = {}
    for (s,r,y),m in PROTECTED.items():
        a = moves.get((s,r,y),0)
        joint[r,s,r,y] = m-a
        joint[1-r,s,r,y] = a
    assert min(joint.values())>=0
    assert sum(m for (x,s,r,y),m in joint.items() if x and not r)==u
    assert all(sum(joint[x,s,r,y] for x in (0,1))==m
               for (s,r,y),m in PROTECTED.items())
    z = [sum(joint[i>>2,(i>>1)&1,r,i&1] for r in (0,1)) for i in range(8)]
    assert tuple(a+b for a,b in zip(z[::2],z[1::2]))==XS
    return z


def check(u,first):
    v = 4*(F(".010")-u)
    z = orders(u,first)
    blocked = (0,3) if first else (4,)
    assert all(z[i]>=v for i in blocked)
    def gain(x,r):
        ask = len(r)==2
        g = F(0)
        for i,m in enumerate(z):
            if i>>2!=x:
                continue
            a = r[(i>>1)&1] if ask else r
            g -= ask*m/20
            if a!="-":
                wrong = a!="AB"[i&1]
                returned = v if i in blocked and not wrong else 0
                g += (m-returned)*(F(1,4)-wrong)
        return g
    x = int(not first)
    best = {r for r in ROUTES if gain(x,r)==0}
    assert max(gain(x,r) for r in ROUTES)==0
    assert best==({"-"} if first else {"-","A-"})


def split():
    # Build (W,S,R,Y), then nest the events in both S=0 strata.
    strata = defaultdict(F)
    for (s,r,y),m in PROTECTED.items():
        moved = F(".004") if (s,r,y)==(0,1,0) else F(0)
        strata[r if not s else 0,s,r,y] += m-moved
        strata[0,s,r,y] += moved
    xs = [F(0)]*4
    t = F(0)
    for w,s,a in [(0,0,F(".004")),(1,0,F(".296")),(0,1,F(".1"))]:
        m = sum(v for (i,j,r,y),v in strata.items() if (i,j)==(w,s))
        b = sum(strata[w,s,r,1] for r in (0,1))
        if not s:
            assert m==F(".3") and b==(F(".055"),F(".045"))[w]
        both = min(a,b)
        # Allocate X within each Y proportionally across protected reports.
        for r in (0,1):
            for y in (0,1):
                mass = strata[w,s,r,y]
                x1 = mass*(both/b if y else (a-both)/(m-b))
                assert 0<=x1<=mass
                xs[s] += mass-x1
                xs[2+s] += x1
                if y and not s:
                    t += x1
    assert tuple(xs)==XS and t==F(".049")
    assert F(".055")-t-F(".012")/4==F(".003")


if __name__=="__main__":
    if not __debug__:
        raise SystemExit("enable assertions")
    for i in range(101):
        for first in (False,True):
            check(F(i,10000),first)
    split()
    print("202 adverse orders and the sharp split checked")
    for n in (10000,50000):
        test(n,F(".026"),F(".0245"))
    print("Preselected strata, conditional on known masses")
    for n in (10000,50000):
        test(n,F(13,150),F(49,600))
