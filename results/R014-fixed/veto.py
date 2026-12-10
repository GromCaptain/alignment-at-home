# SPDX-License-Identifier: Apache-2.0
"""A post-permission veto menu under explicit invariance. See policy.md."""
from fractions import Fraction as F
import json
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from marker import tables,A,S,Q,segment
from policy import prepare,evaluate,optimize


def menu(q,strength,masks=range(16)):
    names = [format(i,"04b") for i in masks]
    strata = []
    for k,(a,b,h,c) in enumerate(tables(q,strength)):
        w,flag = divmod(k,2)
        gain = {}
        for bits in names:
            gain[bits] = [c[i] if i<2 and bits[2*flag+(i!=w)]=="1" else c[2]
                          for i in range(3)]
        strata.append(dict(name=f"W={w}, flag={flag}",rows=a,cols=b,
                           groups={"0":h,"1":sum(a)-h},gain=gain))
    return dict(policies=names,strata=strata)


def compare(data):
    names,strata = prepare(data)
    scores = []
    for i,name in enumerate(names):
        bounds = evaluate(strata,[F(j==i) for j in range(len(names))])
        scores.append((min(row["mean"] for row in bounds),name))
    result = optimize(data)
    return max(scores),result["value"],[(x,v) for x,v in result["lottery"].items() if v]


K = F(331,807)


def constrained(q,k,masks=range(16)):
    data = menu(q,F(".5"),masks)
    for z in data["strata"]:
        full = z["gain"]["1111"]
        for key,c in z["gain"].items():
            z["gain"][key] = [[(1-k)*x+k*y for x,y in zip(row,all_row)]
                              for row,all_row in zip(c,full)]
    return data


def filtered(q,k):
    for z in constrained(q,k,[8,15])["strata"]:
        yield z["rows"],z["cols"],z["groups"]["0"],z["gain"]["1000"]


def main():
    result = optimize(constrained(S,K))
    assert result["value"]==0 and result["lottery"]["1000"]==1
    assert len(result["upper"])==1 and max(result["upper"][0]["world"]["pay"])==0
    print("common barrier witness in group",result["upper"][0]["world"]["group"])
    for k in (0,K):
        for left,right in ((A,S),(S,Q)):
            pieces = segment(left,right,k,source=filtered)
            for l,r,x,m,y in pieces:
                assert (x>0 or (l==S and k==K)) and (y>0 or (r==S and k==K))
            print("minimum pass probability",k,"interval",left,right,"pieces",len(pieces))
    for k in (F(".4"),F(".41"),F(".42")):
        print(k,compare(constrained(S,k)))
    # A two-policy menu with no universal coin floor imposed by the file.
    # The reader can mix these two rules after checking the disclosure premise.
    data = menu(S,F(".5"),[8,15])
    assert optimize(data)["value"]==F(".00331")
    print("two-policy menu checked")


if __name__=="__main__":
    if not __debug__:
        raise SystemExit("enable assertions")
    main()
