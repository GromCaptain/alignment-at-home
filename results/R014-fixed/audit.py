# SPDX-License-Identifier: Apache-2.0
"""Replay the private collection design on ordered fictional observations."""
from argparse import ArgumentParser
from fractions import Fraction as F
from math import ceil
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
import collect as c
from fresh import Product


def replay(budget,stream):
    probs=c.design(budget)
    info=sum(l*m*probs[s,e,j] for l,h,m,s,e,j,a,b in c.cells(*c.vertices[0]))
    cap=ceil(50/info)
    pairs={(s,e,j):c.factor(s,e,j) for s in "LR" for e in (0,1) for j in range(4)}
    w=Product()
    status="continue"
    queries=0
    for n,line in enumerate(stream,1):
        if status!="continue":
            raise ValueError(f"record {n} after stopping")
        fields=line.split()
        if len(fields)!=5:
            raise ValueError(f"record {n} needs branch, earlier loss, extra, final loss, reply")
        side,early,extra,final,z=fields
        if side not in ("L","R") or {early,extra,final}-{"0","1"} or z not in ("0","1","-"):
            raise ValueError(f"invalid fields at record {n}")
        if side=="R" and extra=="1":
            raise ValueError("the collecting policy always uses basic on the right")
        key=(side,int(extra),2*int(early)+1-int(final))
        p=probs.get(key,0)
        a,b=pairs[key]
        if z=="-":
            if p==1:
                raise ValueError(f"missing private reply at record {n}")
            w.add(a if a==b else F(1))
        else:
            if not p:
                raise ValueError(f"unexpected private reply at record {n}")
            queries+=1
            w.add((a,b)[int(z)])
        if w.compare(c.high)>=0:
            status="certificate"
        elif w.compare(c.low)<=0 or n>=cap:
            status="stop without certificate"
    return status,w.n,queries


def check():
    budget=F(".20")
    up,down="L 1 1 1 0","L 1 1 1 1"
    for line,f,target in [(up,F(117,110),"certificate"),(down,F(".9"),"stop without certificate"),
                          ("R 1 0 1 -",F(".88"),"stop without certificate")]:
        n=1
        while c.low<f**n<c.high:
            n+=1
        assert replay(budget,[line]*(n-1))[0]=="continue"
        assert replay(budget,[line]*n)[0]==target
    assert replay(budget,["L 1 0 0 -","L 1 0 0 1"])==("continue",2,1)
    for stream in [["R 1 1 0 -"],["L 1 1 1 -"],["R 1 0 1 1"],["L 0 0 0 refused"],
                   [up]*100,[""]]:
        try:
            replay(budget,stream)
        except ValueError:
            continue
        raise AssertionError("invalid replay accepted")
    w=Product()
    for x in [F(3,4),F(4,3),c.high]:
        w.add(x)
    assert w.compare(c.high)==0
    print("both exits, skips, off-support outcomes, invalid records and exact tie checked")


if __name__=="__main__":
    if not __debug__:
        raise SystemExit("enable assertions")
    parser=ArgumentParser(description=__doc__)
    parser.add_argument("budget",nargs="?",type=F,help="query allowance, e.g. .20")
    args=parser.parse_args()
    if args.budget is None:
        check()
    else:
        try:
            print(*replay(args.budget,sys.stdin))
        except ValueError as exc:
            parser.error(str(exc))
