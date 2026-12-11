# SPDX-License-Identifier: Apache-2.0
"""Paired synthetic worlds with identical observations, including under feedback."""
from collections import Counter
from fractions import Fraction as F
import json
from pathlib import Path
import random
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
import monitor as mon
from design import H


def proposals(rng,n,w,w2):
    # CPython 3.12. Conditional on the cohort, draw independent balanced questions.
    x = rng.binomialvariate(n,1/3)
    y = rng.binomialvariate(n-x,.5)
    left,right = Counter(),Counter()
    for q,m in zip(mon.groups.Q,(x,y,n-x-y)):
        for s,out in ((w,left),(w2,right)):
            bit = q[s] if q[w]==q[w2] else "?"
            out[q+"/"+bit] += m
    assert left==right
    return left


def batch(rng,large,flat):
    registered = []
    for b,n in ((0,90000),(1,10000)):
        ids = rng.sample(range(n),n//10)
        pair = Counter()
        for i in ids:
            w = i//(n//4)
            w2 = 0 if b and w==1 and i<n//4+750 else w
            pair[w,w2] += 1
        obs = Counter()
        for (w,w2),m in sorted(pair.items()):
            obs.update(proposals(rng,m,w,w2))
        registered.append(dict(mode="quota",nominated=False,loss=b,n=n,take=n//10,reports=dict(obs)))
    k0,k1 = (900,100) if flat else (450,550)
    ambiguous = sum(i<large for i in rng.sample(range(1000),k1))
    # Nothing is reported about an individual at any site. The same locations
    # decline the capacity check whether their spare places are empty or full.
    control = [dict(blocks=9000,capacity=1,take=k0,reports={"0":k0}),
               dict(blocks=1000,capacity=11,take=k1,reports={"0":k1-ambiguous,"?":ambiguous})]
    return dict(registered=registered,control=control,outside_cap=0),ambiguous


def run(flat,seed,dump=False):
    rng = random.Random(seed)
    monitor = mon.Joint()
    naive = mon.groups.Monitor(alpha=mon.ALPHA)
    load = changes = naive_errors = joint_errors = 0
    tight = False
    for t in range(1,121):
        large = ((180 if tight else 200) if flat else (32 if tight else 36))
        load += large*11
        row,unknown = batch(rng,large,flat)
        change = unknown>=(19 if flat else 20)
        changes += change!=tight
        tight = change
        r = monitor.add(row)
        s = naive.add(row["registered"])
        # The paired world shifts registered losses and additionally fills all
        # places of silent high-capacity sites with losses in the target group.
        unsafe = F(3250*t+load,25750*t+load)>H
        naive_errors += int(s["pass"] and unsafe)
        joint_errors += int(r["passed"] and unsafe)
        if dump:
            print(json.dumps(row,separators=(",",":")))
    rate = F(3250*t+load,25750*t+load)
    assert changes>0 and s["pass"] and joint_errors==0
    assert r["passed"]!=flat and (naive_errors>0)==flat
    if not dump:
        print("flat" if flat else "proportional","seed",seed,"switches",changes,
              "paired actual rate",float(rate),"group refusals",r["group_refused"]/r["group_invited"],
              "control refusals",r["control_refused"]/r["control_drawn"],
              "omission upper",r["omission_upper"],"naive unsafe passes",naive_errors,
              "joint unsafe passes",joint_errors,"final joint pass",r["passed"])


if __name__=="__main__":
    if not __debug__:
        raise SystemExit("Assertions required")
    if len(sys.argv)>1:
        assert sys.argv[1] in ("flat","proportional")
        run(sys.argv[1]=="flat",41,True)
    else:
        for seed in (41,85):
            for flat in (True,False):
                run(flat,seed)
