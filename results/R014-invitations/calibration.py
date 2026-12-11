# SPDX-License-Identifier: Apache-2.0
"""Sensitivity to within-stratum invitation bias. The nominal coin is one tenth."""
from fractions import Fraction as F
import json
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
import audit as a
from limits import P,H,M
from bounds import high,low

RATE = F(1,10)
D = F(2,3)


def limit(e):
    k = (1+e)/(1-e)
    return D*(1-e)*(H*(1-P)/k-M*P*k)/(4*M)


def masks(e,delta):
    # All quantities in the two rows are conditional on B. Contact frequencies
    # are divided by RATE. Public outcome masses and contact frequencies agree.
    k = (1+e)/(1-e)
    def split(t):
        return [t]+[(1-t)/3]*3
    base = {b:split(F(1,4)) for b in (0,1)}
    other = {0:split(1/(4*k)),1:split(k/4+delta/(D*(1-e)*P))}
    selected = {0:split((1-e)/4),1:split((1+e)/4)}
    altered = {0:selected[0],1:split((1+e)/4+delta/(D*P))}
    def proposal(law,seen):
        out = {}
        for b in (0,1):
            mass = P if b else 1-P
            assert sum(law[b])==sum(seen[b])==1
            for w in range(4):
                rate = RATE*seen[b][w]/law[b][w]
                assert RATE*(1-e)<=rate<=RATE*(1+e)<=1
                for j in a.Q:
                    key = (b,j,j[w])
                    out[key] = out.get(key,0)+mass*seen[b][w]/3
        return out
    left,right = proposal(base,selected),proposal(other,altered)
    def overlap(x,y):
        out = {}
        for (b,j,r),m in x.items():
            kept = min(m,y[b,j,r])
            out[b,j,r] = kept
            out[b,j,"?"] = out.get((b,j,"?"),0)+m-kept
        return out
    obs = overlap(left,right)
    assert obs==overlap(right,left)
    assert sum(m for (b,j,r),m in obs.items() if r=="?")==delta
    return M*P*other[1][0]-H*(1-P)*other[0][0]


def check():
    for e in map(F,("0",".025",".05",".10",".11",".115",".12")):
        d = limit(e)
        if d>=0:
            assert masks(e,d)==0
            assert masks(e,d+F(1,100000))>0
        else:
            assert masks(e,F(0))>0
        print("relative error",e,"limit",d,"percent",float(100*d) if d>=0 else "no guarantee")
    assert limit(F(".11514294"))>0>limit(F(".11514295"))
    k = F(14,11)
    assert P*k/(P*k+(1-P)/k)==F(196,1285)
    # Check every true group, question, attribution and extreme propensity.
    for e in (F(0),F(".05"),F(".12")):
        for b in (0,1):
            divider = RATE*(1-e if b else 1+e)
            for w in range(4):
                for y in range(4):
                    avg = sum((F(j[w]==j[y])-F(1,3))/D for j in a.Q)/3
                    for rate in (RATE*(1-e),RATE*(1+e)):
                        assert rate*(b-H)*avg/divider >= (b-H)*int(w==y)
    print("extreme propensity checks passed")


def monitor(path,e):
    if not 0<=e<1 or RATE*(1+e)>1:
        raise ValueError("invalid relative error")
    levels = 18
    wealth = [[a.down(-high(F(4*(j+1)*(j+2))/a.ALPHA))]*4 for j in range(levels)]
    rows = 0
    with Path(path).open(encoding="utf-8") as f:
        for t,line in enumerate(f,1):
            batch = json.loads(line,object_pairs_hook=a.unique)
            if not isinstance(batch,list) or not batch:
                raise ValueError("expected nonempty batches")
            for row in batch:
                b,_,n,p,m,_,adverse = a.parse(row)
                if row["mode"]!="coin" or p!=RATE:
                    raise ValueError("only a nominal 1/10 conditional coin")
                rows += n
                divider = RATE*(1-e if b else 1+e)
                for j in range(levels):
                    lam = RATE*(1-e)/(2**(j+1)*M)
                    for y,k in enumerate(adverse):
                        # For a bad case the adverse value is 1. For a good one
                        # it is -1/2. Missing bits take the smaller factor.
                        aa,bb = (1,-F(1,2)) if b else (-F(1,2),1)
                        step = lam*(b-H)/divider
                        wealth[j][y] += k*a.down(low(1-step*aa))+(m-k)*a.down(low(1-step*bb))
            passed = all(max(w[y] for w in wealth)>=0 for y in range(4))
            print("batch",t,"eligible",rows,"pass",passed)
    if not rows:
        raise ValueError("empty study")


if __name__=="__main__":
    if not __debug__:
        raise SystemExit("Assertions required")
    if len(sys.argv)==1:
        check()
    else:
        monitor(sys.argv[2],a.exact(sys.argv[1]))
