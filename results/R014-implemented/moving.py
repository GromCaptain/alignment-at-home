# SPDX-License-Identifier: Apache-2.0
"""Check switch witnesses, slope bounds and fixed bridge sample minima."""
from fractions import Fraction as F
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
from linked import ENTRY as a, TARGET, formula, rates

s = F(".20")
t = F(".17")
D = F(".10")


def floor(q):
    return formula(q,rates(q),rates(q))


def check_exchange():
    # Conditional W=0, rows (mass, Y, R, entry report, executes, exchange).
    v = F(".005")
    rows = [(F(".04"),1,1,0,1,0),(F(".02"),1,0,0,1,0),
            (v,0,0,0,1,1),(F(".228")-v,0,0,0,1,0),
            (F(".672"),0,0,0,0,0),(v,0,0,1,1,1),
            (F(".012")-v,0,0,1,1,0),(F(".028"),0,0,1,0,0)]
    def evaluate(exchange):
        current = {}
        cost = 0
        for mass,y,r,x,e,flip in rows:
            now = x ^ (exchange*flip)
            key = (now,y,r,e)
            current[key] = current.get(key,0)+mass
            if x==0:
                cost += mass*e*s*((now!=y)-F(1,4))
        return current,cost
    first,before = evaluate(0)
    second,after = evaluate(1)
    assert sum(first.values())==1 and first==second
    assert after-before==floor(s)==s*v
    assert sum(m*f for m,_,_,_,_,f in rows)/2==v
    # Uniform derivative and curvature bounds for the joint theorem.
    assert F(".001")/(s-a)/s<F(".04")
    assert F(".001")/(s-a)/(1-s)<F(".01")
    assert -F(".25")*F(".60")/(s-a)+F(".01")<0
    right = -F(".12")+F(".20")*rates(s)+6*(F(".20")*s+F(".01"))
    assert right-F(".04")*(2*s-a)-F(".01")*(1+a-2*s)>0
    # One bridge. Both pieces on the left are concave. The right is convex.
    assert floor(a)>0 and floor(t)>D*t*(t-a)
    assert floor(t)>t*F(".002")
    assert floor(s)==s*(F(".002")+D*(s-t))
    assert right-F(".002")-D*(2*s-t)>0 and F("1.2")>D
    assert s-v/D==F(".15")
    print("identical current tables, fixed-group gain change",before-after)


def audit(miss):
    eta = F(".025")
    power = 1-eta
    signal = F(".002")-miss
    if signal<=0:
        print("miss",miss,"no finite test")
        return
    lo,hi = 0,1
    def size(n):
        return power*(1-signal)**n
    while size(hi)>eta:
        hi *= 2
    while hi-lo>1:
        mid = (lo+hi)//2
        if size(mid)>eta:
            lo = mid
        else:
            hi = mid
    assert size(lo)>eta>size(hi)
    # Strict slack allows a publicly fixed upper confidence bound below .002.
    u = F(".002")-F(1,10**9)
    assert power*(1-u+miss)**hi<=eta
    print("miss",miss,"minimum",hi,"adjacent sizes",float(size(lo)),float(size(hi)))


if __name__=="__main__":
    if not __debug__:
        raise SystemExit("enable assertions")
    check_exchange()
    for miss in (0,F(".001"),F(".002")):
        audit(miss)
