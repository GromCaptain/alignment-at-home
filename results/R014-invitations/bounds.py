# SPDX-License-Identifier: Apache-2.0
"""Conservative rational log bounds, including for large threshold denominators."""
from fractions import Fraction as F
from functools import lru_cache


@lru_cache(maxsize=4096)
def small(x):
    assert 1<=x<=2
    t = (x-1)/(x+1)
    n = 20
    lower = sum(2*t**i/i for i in range(1,2*n,2))
    return lower,lower+2*t**(2*n+1)/((2*n+1)*(1-t*t))


@lru_cache(maxsize=4096)
def logs(x):
    x = F(x)
    if x<=0:
        raise ValueError("positive log argument required")
    if x<1:
        lo,hi = logs(1/x)
        return -hi,-lo
    b = x.numerator.bit_length()-x.denominator.bit_length()
    if x<2**b:
        b -= 1
    a,c = small(x/2**b)
    u,v = small(F(2))
    return a+b*u,c+b*v


def low(x):
    return logs(x)[0]


def high(x):
    return logs(x)[1]


def ceiling(x):
    return -(-x.numerator//x.denominator)
