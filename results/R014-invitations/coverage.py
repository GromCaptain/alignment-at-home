# SPDX-License-Identifier: Apache-2.0
"""Combine a second-source count with the invitation test, using a fixed design."""
from fractions import Fraction as F
import json
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
import audit as a
from bounds import high,low,ceiling
from limits import G,H,M,P
from power import sufficient

RISK = F(1,40)
TARGETS = {"total":F(1,200),"outside":F(1,400)}
PLAN = F(1,500)
RATE = F(1,10)
DELTA = F(1,200)
GRID = [F(1,2**j) for j in range(18)]


def odds(t):
    return t/(1-t)


def costs(l,u,x):
    assert 0<l<=u<=1 and x>0
    # Lower tail for soundness, upper tail for power. One fixed x for each.
    return high(1+x),-high(1-l*x/(1+x)),low(1+x),high(1+u*x)


def required(mode,l,u,x,y,plan=PLAN,target=None):
    # Compose two time-uniform count bounds to prove the coverage test will pass.
    if target is None:
        target = TARGETS[mode]
    offset = int(mode=="total")
    lam,d,_,_ = costs(l,u,x)
    _,_,eta,b = costs(l,u,y)
    slope = d*(offset+odds(target))-lam*b*(offset+odds(plan))/eta
    fixed = high(40)*(1+lam/eta)
    return ceiling(fixed/slope) if slope>0 else None


def best(mode,l,u):
    choices = [(n,x,y) for x in GRID for y in GRID
               if (n:=required(mode,l,u,x,y)) is not None]
    return min(choices) if choices else None


def spare(mode,l,u,t=PLAN):
    offset = int(mode=="total")
    m0 = odds(t)
    m1 = (offset+m0)*u/l-offset
    assert (offset+m1)*l==(offset+m0)*u
    boundary = (G-(H-G)*m0-M*m1)*a.separation(0)/M
    # One common registered table per registered case, before shifting losses.
    loss = P*(1+m0)/4
    good = (1-P)*(1+m0)/4-m0
    move = max(F(0),boundary)/a.separation(0)
    assert 0<=move<loss and good>0
    assert M*loss-H*(good+m0)==-G*(1+m0)
    alt = M*(loss+m1+move)-H*good
    assert alt>=0 and (alt==0)==(boundary>=0)
    return boundary


def cap(mode,n,c,l,x):
    lam,d,_,_ = costs(l,l,x)
    return max(0,(lam*c+high(40))//d-int(mode=="total")*n)


def run(mode,path):
    if mode not in ("total","outside"):
        raise ValueError("use total or outside")
    # Frozen ex ante for the one-tenth source. The observed data do not tune x.
    x = best(mode,RATE,RATE)[1]
    test = a.Monitor(alpha=RISK,missing=TARGETS[mode])
    n = c = 0
    with Path(path).open(encoding="utf-8") as f:
        for i,line in enumerate(f,1):
            row = json.loads(line,object_pairs_hook=a.unique)
            if set(row)!={"hits","batch"}:
                raise ValueError("expected hits and batch")
            c += a.integer(row["hits"])
            result = test.add(row["batch"])
            n = result["registered"]
            top = cap(mode,n,c,RATE,x)
            print(json.dumps({"end":i,"registered":n,"outside_upper":top,
                              "coverage_pass":top<=result["unregistered_cap"],
                              "loss_pass_with_cap":result["pass"],
                              "pass":top<=result["unregistered_cap"] and result["pass"]}))
    if n==0:
        raise ValueError("empty study")


def check():
    for mode in ("total","outside"):
        size,j = sufficient(RATE,RATE,DELTA,missing=TARGETS[mode],risk=RISK)
        print("loss test with split risk",size,j)
        n,x,y = best(mode,RATE,RATE)
        print(mode,"coverage size and stakes",n,x,y,"joint size",max(size,n))
        # Verify the boundary in the composed sufficient inequality.
        lam,d,_,_ = costs(RATE,RATE,x)
        _,_,eta,b = costs(RATE,RATE,y)
        z = int(mode=="total")
        for m in (n-1,n):
            c = (high(40)+m*(z+odds(PLAN))*b)/eta
            assert ((lam*c+high(40))/d<=(z+odds(TARGETS[mode]))*m)==(m==n)
        for e in map(F,("0",".01",".05")):
            l,u = RATE*(1-e),RATE*(1+e)
            print(mode,"relative error",e,"exact refusal boundary",spare(mode,l,u),
                  "coverage size and stakes",best(mode,l,u))
        assert cap(mode,10000000,0,RATE,x)>=0
    assert spare("total",F(".099"),F(".101"))<0
    assert spare("outside",F(".095"),F(".105"))>DELTA
    assert required("outside",RATE,RATE,F(1,2),F(1),target=TARGETS["total"])==99723


if __name__=="__main__":
    if not __debug__:
        raise SystemExit("Assertions required")
    if len(sys.argv)==1:
        check()
    else:
        run(sys.argv[1],sys.argv[2])
