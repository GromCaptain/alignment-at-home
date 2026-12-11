# SPDX-License-Identifier: Apache-2.0
"""Can the old pair tables coexist with these first-reply records?"""
from fractions import Fraction as F
from itertools import product
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
import decide as d
from crosscheck import parity
from radius import answer


def first(arm,value):
    return sum(m for c,m in arm.items() if c[0]==value)


def witness(groups,upper):
    # Nonnegative masses over W and the eight potential first replies.
    cells = list(product(range(4),map("".join,product("01",repeat=3))))
    bounds = []
    def require(a,b):
        bounds.append((a,b))
    for w,g in enumerate(groups):
        require([int(i==w) for i,s in cells],sum(g[0].values()))
        for j,arm in enumerate(g):
            for value in "01":
                require([int(i==w and s[j]==value) for i,s in cells],first(arm,value))
    for i,j,same in ((0,1,4),(0,2,4),(1,2,6)):
        for a,b in product("01",repeat=2):
            require([int(s[i]==a and s[j]==b) for w,s in cells],F(same if a==b else 10-same,20))
    vals = [int(sum(map(int,s))%2==upper) for w,s in cells]
    rows = [((-1,1)+tuple(a[i] for a,b in bounds),1-v) for i,v in enumerate(vals)]
    result,_,x = d.maximize(rows,[-1,1]+[b for a,b in bounds])
    assert sum(x)==1 and min(x)>=0 and all(d.dot(x,a)>=b for a,b in bounds)
    assert d.dot(vals,x)==1-result
    odd = 1-result if upper else result
    print("odd",odd,"compatible t",(odd-F(1,10))*F(5,4))
    for w in range(4):
        print(format(w,"02b"),"per thousand",*(v*1000 for v in x[8*w:8*w+8]))
    return odd


def main():
    g = d.load(Path(__file__).with_name("case.json"))
    z = bias = F(0)
    for w,(n,p,y) in enumerate(g):
        a,b = format(w,"02b")
        m = sum(y.values())
        z += first(p,str(int(a==b)))+p.get("?",0)/2
        bias += 2*m-first(n,a)-first(y,b)+p.get("?",0)/2
    print("proxy",z,"bias bound",bias)
    assert (z-bias,z+bias)==parity(g)
    lo,hi = (witness(g,k) for k in (0,1))
    print("old model using proxy alone",answer(z,bias),"with pairs and all first margins",answer((lo+hi)/2,(hi-lo)/2))


if __name__=="__main__":
    if not __debug__:
        raise SystemExit("Assertions required")
    main()
