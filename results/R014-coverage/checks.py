# SPDX-License-Identifier: Apache-2.0
"""Tiny exact models, input rejection, wrong vacancy reports and CLI replay."""
from fractions import Fraction as F
from itertools import product,combinations
import json
from math import comb,prod
from pathlib import Path
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
import monitor as mon


def small():
    count = 0
    for n in range(1,6):
        for k in range(1,n+1):
            p = F(k,n)
            for vals in product((0,1,2),repeat=n):
                for lam in (p/3,p/8):
                    factors = [1-lam*v/p for v in vals]
                    mean = sum(prod(s) for s in combinations(factors,k))/comb(n,k)
                    # Below the exp(-lambda*total) bound by elementary arithmetic.
                    assert mean<=(1-lam*sum(vals)/k)**k
                    count += 1
    print("subset moment checks",count)


def row(n,c,k,tab):
    return dict(blocks=n,capacity=c,take=k,reports=tab)


def repaired():
    # Exhaustively replace up to one of four returned values by its full cap.
    rows = [row(3,3,2,{"0":1,"1":1}),row(4,5,2,{"0":1,"3":1})]
    robust = mon.Capacity(F(1,4))
    got = robust.add(rows)
    actual = [[0,1],[0,3]]
    for i in range(4):
        corrected = []
        for j,r in enumerate(rows):
            tab = {}
            for z,b in enumerate(actual[j]):
                v = str(r["capacity"] if 2*j+z==i else b)
                tab[v] = tab.get(v,0)+1
            corrected.append({**r,"reports":tab})
        pure = mon.Capacity()
        expected = pure.add(corrected)
        assert expected<=got
        assert pure.deterministic<=robust.deterministic+robust.repair(robust.count_repairs)
        for c,upper,hist in zip(pure.costs,robust.costs,robust.repairs):
            # Lower log approximation in each code path may differ by its
            # Taylor remainder. Allow for this when comparing the counters.
            assert c<=upper+robust.repair(hist)+F(1,10**16)
    for k in (0,1,2,3):
        mc = mon.Capacity(F(1))
        assert mc.add([row(3,5,k,{"0":k})])==15
    c = mon.Capacity()
    c.add([row(9000,1,900,{"0":900}),row(1000,11,100,{"0":80,"?":20}),
           row(3,100,0,{})])
    assert c.weighted_refusal/c.offered_capacity==F(11,100) and c.uninspected==300
    a = mon.Capacity(F(1,4))
    a.add([row(4,10,2,{"0":2})])
    assert a.add([row(4,1,2,{"0":2})])==32
    c = mon.Capacity(track_units=True)
    c.unit_cap = 2
    cap = c.add(rows)
    for parts in product(range(3),repeat=4):
        if sum(parts)>2:
            continue
        corrected = []
        for j,r in enumerate(rows):
            tab = {}
            for z,b in enumerate(actual[j]):
                v = str(min(r["capacity"],b+parts[2*j+z]))
                tab[v] = tab.get(v,0)+1
            corrected.append({**r,"reports":tab})
        pure = mon.Capacity()
        assert pure.add(corrected)<=cap
        for v,w,u in zip(pure.costs,c.costs,c.unit_repairs):
            assert v<=w+c.repair(u,2)+F(1,10**16)
    print("corrupt declarations and cumulative accounting passed")


def reject(call):
    try:
        call()
    except (ValueError,TypeError,KeyError):
        return
    raise AssertionError("invalid input accepted")


def interface():
    for bad in (row(0,1,0,{}),row(2,1,3,{"0":3}),row(2,1,1,{}),row(2,1,1,{"2":1}),
                row(2,False,1,{"0":1}),row(1,3,1,{"-1":1}),row(2,1,1,{"00":1}),
                row(2,1,1,{"?":False}),row(3,1,2,{"0":-1,"1":3})):
        reject(lambda:mon.parse(bad))
    reg = [dict(mode="quota",nominated=False,n=n,take=n//10,loss=b,
                reports={q+"/"+s:n//60 for q in mon.groups.Q for s in "01"})
           for n,b in ((10800000,0),(1200000,1))]
    a = dict(registered=reg,control=[row(120000,100,120000,{"0":120000})],outside_cap=0)
    reject(lambda:mon.Joint().add({**a,"outside_cap":-1}))
    reject(lambda:mon.Capacity(F(-1,10)))
    reject(lambda:json.loads('{"x":0,"x":1}',object_pairs_hook=mon.groups.unique))
    with tempfile.TemporaryDirectory() as d:
        path = Path(d)/"study.jsonl"
        path.write_text(json.dumps(a)+"\n"+json.dumps(a)+"\n",encoding="utf-8")
        for frac,cap,answer in (("0",0,True),("1/10",2400000,False)):
            out = subprocess.check_output([sys.executable,"-I","-B","monitor.py",path,
                                           "--invalid-share",frac],cwd=ROOT,text=True)
            data = [json.loads(v) for v in out.splitlines()]
            assert len(data)==2 and data[-1]["omission_upper"]==cap
            assert data[-1]["passed"]==answer and data[-1]["registered"]==24000000
        out = subprocess.check_output([sys.executable,"-I","-B","monitor.py",path,
                                       "--unit-rate","1/50"],cwd=ROOT,text=True)
        end = json.loads(out.splitlines()[-1])
        assert end["individual_unit_cap"]==end["omission_upper"]==480000 and not end["passed"]
    print("CLI, malformed data, error budget and opposite decisions passed")


if __name__=="__main__":
    if not __debug__:
        raise SystemExit("Assertions required")
    small()
    repaired()
    interface()
