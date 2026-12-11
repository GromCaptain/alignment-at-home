# SPDX-License-Identifier: Apache-2.0
"""Exact threshold and sufficient power checks from prices.md."""
from fractions import Fraction as F

if not __debug__:
    raise SystemExit("enable assertions")

s = F(".20")
entry = F(2,27)
target = F(".30")
path = F(".0014")/(1-s)
jump = target*F(".125")/(1-target)-F(".01")
last = F(".079")-F(".02")


def coarse(q,g,c):
    return (1-q)*(F(".01")+c)+q*(F(".21")*g-F(".11"))


assert coarse(s,target,path)==0 and coarse(entry,F(".90"),path)>0
# On the left the quadratic coefficient is negative. On the right
# it is positive and the initial derivative is already positive.
assert F(".21")*(target+6*s)-F(".12")-path>0
c = F(".045")
assert path<jump<c<last
assert (1-target)*(F(".01")+c)-target*F(".125")==F(".001")
assert F(".25")*F(".86")-F(".15")==F(".02")+c
n,cap = 5000,18000
mean = cap*target
assert 4400==n*F(".88")
assert 2*n*F(".02")**2==4 and (mean-n)**2/(2*mean)>4 and mean>n
assert 2/F("2.718")**4<F(".05")
print("path, jump, last",path,jump,last,"comparison cap",cap)
