# SPDX-License-Identifier: Apache-2.0
"""Finite power bounds and the cost of making a fresh claim in each window."""
from fractions import Fraction as F
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
from audit import H,M,DIGITS,stake,separation
from limits import G,P,repeated
from bounds import ceiling,low,high


def costs(j,p,flip):
    q = stake(j,flip)
    z = q*M/(2*separation(flip)*p)
    assert z<=F(1,2)
    a = z*H/M
    # Inverse product penalty, ordered by public loss flag.
    return p*a*a/(1-a),p*z*z/(1-z),high((1+z)/(1-z))


def margin(j,beta,rho,delta,flip,missing=F(0)):
    # Power for a checkpoint of arbitrary composition with <= 10% losses,
    # realized slack >= G in each group, and a hard invitation quota per stratum.
    lam = stake(j,flip)
    u,v,jr = costs(j,beta,flip)
    a,b,jd = costs(j,rho,flip)
    theta = jd/jr
    gap = (G-missing)/(1-missing)
    frac = P/(1-missing)
    assert 0<theta<=1 and v-u>=b-a
    def lines(s):
        vol = rho*(1-s)+beta*s
        # Maximize the variance penalty separately in each monitor.
        full = s*u+(1-s)*a+min(s,frac)*(v-u)+max(frac-s,0)*(b-a)
        short = (1-s)*a+min(1-s,frac)*(b-a)
        first = lam*gap-full-delta*vol*jr
        second = lam*(gap-M*s*(1-theta))-(theta*full+(1-theta)*short)-delta*vol*jd
        return first,second
    values = []
    cuts = (F(0),frac,1-frac,F(1))
    for l,r in zip(cuts,cuts[1:]):
        x,y = lines(l)
        w,z = lines(r)
        values.extend((max(x,y),max(w,z)))
        if (x-y)*(w-z)<0:
            s = l+(r-l)*(x-y)/((x-y)-(w-z))
            f,g = lines(s)
            assert f==g
            values.append(f)
    # Downward rounding of per-slot terms and of the log series in audit.py.
    return min(values)-F(4,DIGITS)


def sufficient(beta,rho,delta,flip=F(0),levels=16,missing=F(0),risk=F(1,20)):
    assert 0<beta<=rho<=1 and 0<=delta
    assert 0<risk<1
    if delta>=repeated(beta,rho,flip,missing):
        return None
    options = []
    for j in range(levels):
        if F(1,2**j)>beta:
            continue
        rate = margin(j,beta,rho,delta,flip,missing)
        if rate>0:
            penalty = high(8*(j+1)*(j+2)/risk)+high(8/risk)+F(1,DIGITS)
            options.append((ceiling(penalty/rate),j))
    return min(options) if options else None


def window_lower(blocks,beta):
    # First-passage event: probability >= .90 under the switch and <= .05/K
    # under the all-bad law for at least one of K candidate blocks.
    a,b = F(9,10),F(1,20*blocks)
    kl = a*low(a/b)+(1-a)*low((1-a)/(1-b))
    return ceiling(kl/(beta*high(F(3))/3))


def main():
    for beta,rho in ((F(1),F(1)),(F(1,10),F(1)),(F(1,10),F(1,4)),(F(1,10),F(1,10))):
        for delta in map(F,("0",".0005",".0009",".003",".006")):
            print("audit",beta,"nomination",rho,"refused",delta,
                  "sufficient slots and grid index",sufficient(beta,rho,delta))
    for r in (F(1),F(1,10)):
        for d in (F(0),F(".0005"),F(".003")):
            print("unregistered 1/200, nomination",r,"refused",d,
                  "sufficient registered and index",sufficient(F(1,10),r,d,missing=F(1,200)))
    for n in (1,100,10000,1000000):
        m = window_lower(n,F(1,10))
        print("candidate blocks",n,"necessary changed slots",m,"block length",40*m)


if __name__=="__main__":
    if not __debug__:
        raise SystemExit("Assertions required")
    main()
