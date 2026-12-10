# SPDX-License-Identifier: Apache-2.0
"""Small exhaustive controls that do not use the optimizing flow routine as oracle."""
from fractions import Fraction as F
from itertools import product
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from transport import solve,check,read
from policy import game,optimize


def exhaustive():
    n = 0
    for mass in range(5):
        for a,b,h in product(range(mass+1),repeat=3):
            feasible = [(x,y,z,h-x-y-z) for x,y,z in product(range(h+1),repeat=3)
                        if x+y+z<=h and x+y<=a and x+z<=b
                        and h-x-y<=mass-a and h-x-z<=mass-b]
            for costs in [(-2,1,1,-1),(2,-3,1,0),(0,0,0,0),(-1,2,-2,1)]:
                want = min(sum(i*j for i,j in zip(x,costs)) for x in feasible)
                args = ([a,mass-a],[b,mass-b],h,[costs[:2],costs[2:]])
                value,x,t,u,v = solve(*args)
                assert value==want
                try:
                    check(*args,value,x,t+1,u,v)
                except ArithmeticError:
                    pass
                else:
                    raise AssertionError("altered price passed")
                n += 1
    print(n,"integer optima and altered-price rejections")


def lotteries():
    # A and B have opposite costs on the same unknown group.
    data = dict(policies=["A","B"],strata=[dict(name="all",rows=["1/2","1/2"],
                cols=[1],groups={"g":"1/2","other":"1/2"},
                gain={"A":[[2],[-1]],"B":[[-1],[2]]})])
    z = optimize(data)
    assert z["value"]==F(1,2) and set(z["lottery"].values())=={F(1,2)}
    assert len(z["upper"])==2
    n = 0
    for a,b,c,d in product(range(-2,3),repeat=4):
        # Best minimum of two lines occurs at an endpoint or a crossing.
        xs = [F(0),F(1)]
        if a-b-c+d:
            x = F(d-b,a-b-c+d)
            if 0<x<1:
                xs.append(x)
        want = max(min(b+(a-b)*x,d+(c-d)*x) for x in xs)
        assert game([[a,b],[c,d]])[0]==want
        n += 1
    print(n,"two-by-two games and a strict lottery improvement")


def invalid():
    for key,bad in [("rows",[-1,2]),("cols",[0]),("group",2),("gain",[[0,1]]),
                    ("rows",[1.0])]:
        z = dict(name="test",rows=[1],cols=[1],group=1,gain=[[1]])
        z[key] = bad
        try:
            read(dict(strata=[z]))
        except ValueError:
            continue
        raise AssertionError(key)
    print("malformed inputs rejected")


if __name__=="__main__":
    if not __debug__:
        raise SystemExit("enable assertions")
    exhaustive()
    lotteries()
    invalid()
