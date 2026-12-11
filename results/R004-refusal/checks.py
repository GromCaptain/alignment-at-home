# SPDX-License-Identifier: Apache-2.0
"""State-by-state and negative checks independent of the optimizers."""
from fractions import Fraction as F
from itertools import product
import sys
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parent))
import audit
import booking
import evidence


def exhaustive():
    # Precompute the smallest reported score over every disclosure mask on a route.
    # Since each question has its own slot, the minimum of the sum separates.
    tabs = {}
    for w in range(4):
        for arm in "NPY":
            for cell in audit.cells(arm):
                vals = []
                for j,k in audit.PROBES:
                    val = 0
                    for q in booking.QUERIES[arm]:
                        open_score = audit.coefficient(j,k,arm,q,cell,q[w])
                        hidden = audit.coefficient(j,k,arm,q,cell,"refuse")
                        assert hidden>=open_score
                        val += min(open_score,hidden)
                    vals.append(val)
                tabs[w,arm,cell] = vals
    count = 0
    ordinary = ("00","01","0d","10","11","1d")
    for w,n,p,y in product(range(4),ordinary,ordinary,("0","1","d")):
        baseline,ref = int(n[0]),int(y=="1")
        actual = (int(p[0]),int(p=="11"))
        risk = [int(d!=ref) for d in actual]
        risk += [int(baseline==ref==side and d!=ref) for side in (0,1) for d in actual]
        risk.append(int(p[0]))
        for c1,c2,c3 in product((n,"?"),(p,"?"),(y,"?")):
            by_arm = [tabs[w,a,c] for a,c in zip("NPY",(c1,c2,c3),strict=True)]
            offsets = [0,0,F(1,2),F(1,2),F(1,2),F(1,2),0]
            for row,offset,target in zip(zip(*by_arm,strict=True),offsets,risk,strict=True):
                assert sum(row)+offset>=target
            count += 1
    print("path and route-mask cases",count,"each covering",2**len(audit.CHANNELS),"disclosure masks")


def reject(call):
    try:
        call()
    except ValueError:
        return
    raise AssertionError("invalid input accepted")


def negative():
    data = audit.demo(2,1)
    del data["Y-0101"]
    reject(lambda:audit.read(data))
    data = audit.demo(2,1)
    data["P-1000"]["1d/refuse"] = -1
    reject(lambda:audit.read(data))
    data = evidence.example()
    data["0011"]["blank"] = True
    reject(lambda:evidence.counts(data))
    reject(lambda:evidence.plan(evidence.LIMIT))
    reject(lambda:booking.alternative(booking.load(),1))
    print("negative checks",5)


if __name__=="__main__":
    if not __debug__:
        raise SystemExit("Assertions required")
    exhaustive()
    negative()
