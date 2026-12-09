# SPDX-License-Identifier: Apache-2.0
"""Cover continuous persistence ranges by verified subintervals."""
from fractions import Fraction as F
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from runs import S,TARGET,bound,rho


def cover(a,b,good,s=S,depth=0):
    q = bound(a,b,good,s)
    v = s*q**(100 if good else 99)
    if (v>=TARGET)==good:
        return [(a,b,v)]
    if depth>=24:
        raise ArithmeticError((float(a),float(b),float(v)))
    m = (a+b)/2
    return cover(a,m,good,s,depth+1)+cover(m,b,good,s,depth+1)


def report():
    for a,b,good,s in [(F(0),rho('6.163'),True,S),(rho('6.186'),F(1),False,S),
                       (F(0),rho('8.3'),True,F('.018066'))]:
        rows = cover(a,b,good,s)
        print(float(a),float(b),good,float(s),len(rows),
              float((min if good else max)(v for _,_,v in rows)),flush=True)


if __name__=='__main__':
    report()
