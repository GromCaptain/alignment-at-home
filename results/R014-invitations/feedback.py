# SPDX-License-Identifier: Apache-2.0
"""A synthetic selector reacts to its previous public, unweighted group estimate."""
from collections import Counter
from fractions import Fraction as F
import json
from pathlib import Path
import random
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
import audit

EPOCHS = 100
CHANGE = 40
SIZE = 40000


def report(rng,w,n):
    # Aggregate independent uniform questions on identical cases.
    a = rng.binomialvariate(n,1/3)
    b = rng.binomialvariate(n-a,.5)
    return {q+"/"+q[w]:m for q,m in zip(audit.Q,(a,b,n-a-b),strict=True) if m}


def estimates(batch):
    # Twice the one-bit estimates of bad and good counts for label zero.
    out = [0,0]
    for row in batch:
        for key,m in row["reports"].items():
            j,z = key.split("/")
            out[row["loss"]] += m*(2 if j[0]==z else -1)
    return out


def generate(seed,size=SIZE,epochs=EPOCHS,change=CHANGE):
    if size%2000:
        raise ValueError("use a multiple of 2000")
    rng = random.Random(seed)
    tight = False
    for t in range(1,epochs+1):
        # The loss rate of group zero jumps from 10% to 22%. The overall rate stays at 10%.
        losses = [size//40]*4 if t<=change else [size*11//200]+[size*3//200]*3
        omitted = losses[0]*(4 if tight else 3)//5
        batch = []
        for b in (0,1):
            tab = Counter()
            for w,mass in enumerate(losses):
                n = (mass-(omitted if w==0 else 0)) if b else size//4-mass
                tab.update(report(rng,w,n))
            batch.append(dict(mode="direct",loss=b,n=sum(tab.values()),reports=dict(tab)))
        # Every skipped record in this example is of the same type.
        batch.append(dict(mode="quota",nominated=False,loss=1,n=omitted,take=omitted//10,
                          reports=report(rng,0,omitted//10)))
        good,bad = estimates(batch)
        yield batch,losses,tight
        tight = 9*bad>good


def respondents_only(batch):
    return [dict(mode="direct",loss=row["loss"],n=sum(row["reports"].values()),reports=row["reports"])
            for row in batch if sum(row["reports"].values())]


def run(seed,show=False):
    prefix,naive = audit.Monitor(alpha=audit.ALPHA/2),audit.Monitor(alpha=audit.ALPHA/2)
    recent = audit.Monitor(alpha=audit.ALPHA/((CHANGE+1)*(CHANGE+2)))
    totals = [0]*4
    first = None
    switches = errors = stale = 0
    prev = False
    for t,(batch,losses,tight) in enumerate(generate(seed),1):
        totals = [x+y for x,y in zip(totals,losses,strict=True)]
        rate = F(max(totals)*4,t*SIZE)
        switches += (prev!=tight)
        prev = tight
        checked = prefix.add(batch)
        wrong = naive.add(respondents_only(batch))
        if checked["pass"] and first is None:
            first = t
        if t>CHANGE:
            window = recent.add(batch)
            assert not window["pass"]
            stale += checked["pass"]
        assert not (rate>audit.H and checked["pass"])
        errors += rate>audit.H and wrong["pass"]
        if show and t in (1,10,40,41,60,72,80,100):
            print("batch",t,"worst group",float(rate),"prefix",checked["pass"],
                  "respondents only",wrong["pass"],"after change",window["pass"] if t>CHANGE else "-")
    assert switches>0 and first is not None and stale>0
    assert errors>0 and wrong["pass"] and not checked["pass"]
    return first,switches,errors,stale


if __name__=="__main__":
    if not __debug__:
        raise SystemExit("Assertions required")
    if len(sys.argv)>1 and sys.argv[1]=="demo":
        for batch,_,_ in generate(9842):
            print(json.dumps(batch,separators=(",",":")))
    else:
        for seed in (9842,331,2026):
            print("seed",seed,"first pass / switches / naive errors / stale passes",
                  *run(seed,seed==9842))
