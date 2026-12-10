# SPDX-License-Identifier: Apache-2.0
"""Replay fictional bit streams under one of two predeclared study designs."""
from fractions import Fraction as F
import json
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
from adaptive import CAP,RULE


def cap_path():
    count = 0
    checkpoints = {n:(k,j) for k,(n,j) in enumerate(RULE)}
    for n in range(1,RULE[-1][0]+1):
        count += yield "protected"
        if count>=len(RULE):
            return "stop without trial"
        if n in checkpoints:
            k,j = checkpoints[n]
            if count<=k:
                break
    else:
        return "stop without trial"
    m = CAP-n
    count = 0
    for i in range(1,m+1):
        count += yield "trial"
        if count>j:
            return "stop without certificate"
        if i-count>=m-j:
            return "certificate"
    raise AssertionError("exhausted second stage")


def mean_path():
    for stage,p,q,low,n in [
        ("protected",F(".0013"),F(".0032"),F(".07075"),25000),
        ("trial",F(".0408"),F(".0762"),F(".0001"),3500)
    ]:
        num = den = 1
        factor = [(1-p)/(1-q),p/q]
        for _ in range(n):
            x = factor[(yield stage)]
            num *= x.numerator
            den *= x.denominator
            if num>=19*den:
                break
            if num*low.denominator<=low.numerator*den:
                return "stop without trial" if stage=="protected" else "stop without certificate"
        else:
            return "stop without trial" if stage=="protected" else "stop without certificate"
    return "certificate"


def replay(data):
    """The output names the next required stream or the terminal decision."""
    if set(data)!={"design","protected","trial"} or data["design"] not in ("cap","mean"):
        raise ValueError("specify design cap or mean and both bit strings")
    if any(type(data[s])!=str or set(data[s])-set("01") for s in ("protected","trial")):
        raise ValueError("use only binary strings in observation order")
    rule = cap_path() if data["design"]=="cap" else mean_path()
    need = next(rule)
    for stream in ("protected","trial"):
        for bit in data[stream]:
            if need!=stream:
                raise ValueError("record after stopping or in the wrong stage")
            try:
                need = rule.send(int(bit))
            except StopIteration as end:
                need = end.value
    return need


def check():
    def run(a,b="",design="cap"):
        return replay(dict(design=design,protected=a,trial=b))
    for k,(n,j) in enumerate(RULE):
        a = "1"*k+"0"*(n-k)
        assert run(a[:-1])=="protected" and run(a)=="trial"
        assert run(a,"1"*(j+1))=="stop without certificate"
        assert run(a,"1"*j+"0"*(CAP-n-j))=="certificate"
        assert run(a,"1"*j+"0"*(CAP-n-j-1))=="trial"
    assert run("1"*14)=="stop without trial"
    try:
        run("1"*14,"0")
    except ValueError:
        pass
    else:
        raise AssertionError("accepted out-of-stage record")
    # Independent direct powers for the two likelihood ratios on all zeros.
    lengths = []
    for p,q in [(F(".0013"),F(".0032")),(F(".0408"),F(".0762"))]:
        a,b = 0,25000
        while b-a>1:
            m = (a+b)//2
            if ((1-p)/(1-q))**m>=19:
                b = m
            else:
                a = m
        lengths.append(b)
    x,y = ["0"*n for n in lengths]
    assert run(x[:-1],design="mean")=="protected"
    assert run(x,y[:-1],"mean")=="trial"
    assert run(x,y,"mean")=="certificate"
    assert run("111",design="mean")=="stop without trial"
    print("all cap checkpoints and mean-design controls passed",lengths)


if __name__=="__main__":
    if not __debug__:
        raise SystemExit("enable assertions")
    if len(sys.argv)==1:
        check()
    elif len(sys.argv)==2:
        print(replay(json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))))
    else:
        raise SystemExit("usage: python -I study.py [fictional.json]")
