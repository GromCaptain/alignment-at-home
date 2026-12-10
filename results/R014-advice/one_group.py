# SPDX-License-Identifier: Apache-2.0
"""Exact minimum fixed sample size for the protected routing problem."""
from fractions import Fraction as F
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
from audit import numerators, cdf


def best(n,bias):
    """Maximize the chance of serving A at the low boundary, at size .05."""
    low,high = F(".15")+bias,F(".20")-bias
    assert 0<low<high<1
    # Admit small counts first. Spend remaining size on the boundary count.
    den = high.denominator**n
    used = 0
    for k,m in enumerate(numerators(n,high)):
        if 20*(used+m)>den:
            coin = F(den-20*used,20*m)
            break
        used += m
    assert 0<=coin<=1
    assert F(used,den)+coin*F(m,den)==F(1,20)
    a = cdf(n,low,k-1)
    return a+coin*(cdf(n,low,k)-a),k,coin


def minimum(bias):
    if not 0<=bias<F(".025"):
        raise ValueError("need a nonnegative bridge below .025")
    lo,hi = 0,1
    goal = F(".95")
    while best(hi,bias)[0]<goal:
        lo,hi = hi,2*hi
    while hi-lo>1:
        mid = (lo+hi)//2
        if best(mid,bias)[0]>=goal:
            hi = mid
        else:
            lo = mid
    below = best(hi-1,bias)[0]
    power,k,coin = best(hi,bias)
    assert below<goal<=power
    print(str(bias),hi,k,*(format(float(x),".9f") for x in (coin,below,power)))
    return hi,k,coin


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("enable assertions")
    print("bridge n boundary coin power(n-1) power(n)")
    for b in map(F,("0",".005",".010",".015")):
        minimum(b)
