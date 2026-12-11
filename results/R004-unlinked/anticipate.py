# SPDX-License-Identifier: Apache-2.0
"""Exact threshold for selected changes on the highlighted route."""
from fractions import Fraction as F
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
import decide as d
from crosscheck import full,realize

E = (590,348,352,110,416,238,246,68)
H = (0,22,0,22,161,161,17,17)
S = (1000,498,502,0,1000,502,498,0)


def margin(u):
    return 293790-37760*u-75*u*u


def check_point(u):
    # All rows are per 1,000. The quantities returned are polynomials
    # of degree at most two, before division by the common determinant.
    e = E[:4]+tuple(a+u for a in E[4:])
    h = H[:4]+tuple(a+u for a in H[4:])
    s = (*S[:5],502+u,498-u,0)
    den = e[6]*h[4]-e[4]*h[6]
    pe = s[6]*h[4]-s[4]*h[6]
    ph = s[4]*e[6]-s[6]*e[4]
    x,y = 4450-75*u,5700+75*u
    z = 16267-13*u
    assert den==2*z
    assert x*e[4]+y*e[6]==200*z
    assert x*h[4]+y*h[6]==50*z
    assert x*s[4]+y*s[6]-430*z==margin(u)
    slack = [pe*a+ph*b-den*c for a,b,c in zip(e,h,s,strict=True)]
    assert slack[4]==slack[6]==0
    return [den,pe,ph,x,y,z-x-y,50*z-x*(62+u)-y*(72+u),
            *(q for i,q in enumerate(slack) if i not in (4,6))]


def main():
    g = d.load(Path(__file__).with_name("case.json"))
    for j,new in ((4,62),(6,72)):
        rates = full(g,[int(i==j) for i in range(8)])
        assert tuple(1000*a for a in rates)==(E[j],H[j],new,1000-S[j])
    for name,row in (("error",E),("holder",H),("saving",S)):
        world = realize(g,name,tuple(F(a,1000) for a in row))
        mass = sum(F(m) for w,s,m in world if s=="00000")
        assert mass>=F(8,1000)
        print(name,"available all-zero mass",mass)
    for left,mid,right in zip(*(check_point(F(u)) for u in (0,4,8)),strict=True):
        # Bernstein coefficients on [0,8]. Strict positivity everywhere.
        assert min(left,2*mid-(left+right)/2,right)>0
    lo = F("7.6637967")
    hi = F("7.6637968")
    assert margin(lo)>0>margin(hi)
    print("57% feasible through the positive root of 75 u^2 + 37760 u - 293790")
    print("threshold as population fraction between",float(lo/1000),"and",float(hi/1000))


if __name__=="__main__":
    if not __debug__:
        raise SystemExit("Assertions required")
    main()
