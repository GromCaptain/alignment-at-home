# SPDX-License-Identifier: Apache-2.0
"""A two-record payment for lower bounds from unlinked tables."""
import argparse
from copy import deepcopy
from fractions import Fraction as F
import json
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
import reward
from transport import parse,solve


def menu(data):
    """Trusted gains only. Never read masses to verify a bid or pay it."""
    gains={}
    for z in data["strata"]:
        name=z["name"]
        if type(z["gain"])!=list or any(type(row)!=list for row in z["gain"]):
            raise ValueError("gain must be an array of arrays")
        c=[[parse(x) for x in row] for row in z["gain"]]
        if (type(name)!=str or not name or name in gains or not c or not c[0]
                or any(len(row)!=len(c[0]) for row in c)
                or any(abs(x)>1 for row in c for x in row)):
            raise ValueError("invalid or duplicate stratum, shape or gain")
        gains[name]=c
    if not gains:
        raise ValueError("empty menu")
    return gains


def verify(gains,bid):
    t=parse(bid["declaration"])
    if not 0<=t<=2 or set(bid["prices"])!=set(gains):
        raise ValueError("bad declaration or stratum coverage")
    prices={}
    for name,c in gains.items():
        pairs=bid["prices"][name]
        if type(pairs)!=list or len(pairs)!=2:
            raise ValueError("need prices for both groups")
        out=[]
        for row in pairs:
            s=parse(row["s"])
            if any(type(row[k])!=list for k in ("u","v")):
                raise ValueError("expected price vectors")
            u,v=([parse(x) for x in row[k]] for k in ("u","v"))
            if (not -1<=s<=1 or len(u)!=len(c) or len(v)!=len(c[0])
                    or any(not 0<=x<=2 for x in u+v)
                    or any(s-a-b>c[i][j] for i,a in enumerate(u) for j,b in enumerate(v))):
                raise ValueError("infeasible price")
            out.append((s,u,v))
        prices[name]=out
    return t,prices


def observation(prices,record):
    if type(record)!=list or len(record)!=3:
        raise ValueError("expected a three-field array")
    name,source,k=record
    if type(k)!=int or k<0 or source not in ("entry","row","col"):
        raise ValueError("bad observation")
    def score(g,s,u,v):
        if source=="entry":
            if k>1:
                raise ValueError("entry group must be 0 or 1")
            return s if k==g else F(0)
        return -(u if source=="row" else v)[k]/2
    return tuple(score(g,*args) for g,args in enumerate(prices[name]))


def pay(gains,bid,records):
    t,prices=verify(gains,bid)
    if type(records)!=list or len(records)!=2:
        raise ValueError("need two records")
    return reward.declaration(t,*(observation(prices,r) for r in records))


def best(data):
    """Given hypothetical masses, construct tight prices and enumerate payments."""
    gains=menu(data)
    scores=[F(0),F(0)]
    mass=[F(0),F(0)]
    prices={}
    law=[]
    for z in data["strata"]:
        name=z["name"]
        if any(type(z[k])!=list for k in ("rows","cols")):
            raise ValueError("planning margins must be arrays")
        a,b=([parse(x) for x in z[k]] for k in ("rows","cols"))
        h=parse(z["group"])
        sizes=[h,sum(a)-h]
        for source,w,values in [("entry",1,sizes),("row",2,a),("col",2,b)]:
            law.extend((p*w/5,[name,source,j]) for j,p in enumerate(values) if p)
        prices[name]=[]
        for g,size in enumerate(sizes):
            value,_,s,u,v=solve(a,b,size,gains[name])
            s-=min(u)+min(v)
            u=[min(F(2),x-min(u)) for x in u]
            v=[min(F(2),x-min(v)) for x in v]
            if s < -1:
                s,u,v=F(-1),[F(0)]*len(a),[F(0)]*len(b)
            prices[name].append(dict(s=s,u=u,v=v))
            mass[g]+=size
            scores[g]+=value/5
    if sum(mass)!=1 or min(mass)<=0:
        raise ValueError("need two positive groups in population of mass one")
    bid=dict(declaration=max(F(0),sum(scores)),prices=prices)
    t,verified=verify(gains,bid)
    obs=[(p,observation(verified,r)) for p,r in law]
    assert sum(p for p,r in obs)==1
    assert scores==[sum(p*r[g] for p,r in obs) for g in (0,1)]
    mean=sum(p*q*reward.declaration(t,r,s) for p,r in obs for q,s in obs)
    assert 14*mean==t*t-sum(x*x for x in scores)
    assert (mean>0)==(min(scores)>0)
    return dict(bid=bid,joint_floors=[5*x for x in scores],expected_payment=mean)


def load(path):
    def unique(items):
        d=dict(items)
        if len(d)!=len(items):
            raise ValueError("duplicate key")
        return d
    return json.loads(path.read_text(encoding="utf-8-sig"),object_pairs_hook=unique)


def check():
    data=load(Path(__file__).with_name("case.json"))
    result=best(data)
    bid=result["bid"]
    assert result["joint_floors"]==[F(7,5000)]*2
    schema=dict(strata=[dict(name=z["name"],gain=z["gain"]) for z in data["strata"]])
    pair=[[schema["strata"][0]["name"],s,0] for s in ("entry","row")]
    assert pay(menu(schema),bid,pair)==pay(menu(data),bid,pair)
    for malformed in [[{"1":-1}],["1"],{"1":[1]}]:
        try:
            menu(dict(strata=[dict(name="test",gain=malformed)]))
        except ValueError:
            continue
        raise AssertionError("malformed gain interpreted as a matrix")
    bad=deepcopy(bid)
    bad["prices"][pair[0][0]][0]=dict(s=1,u=[0]*3,v=[0]*3)
    for offer in [bad,dict(bid,declaration=3),dict(bid,prices={})]:
        try:
            pay(menu(schema),offer,pair)
        except ValueError:
            continue
        raise AssertionError("invalid declaration accepted")
    for z in data["strata"]:
        z["gain"]=[[parse(x)-F(".0028") for x in row] for row in z["gain"]]
    assert best(data)["expected_payment"]==0
    print("both joint floors",result["joint_floors"],"expected",result["expected_payment"])
    print("schema-only replay, false prices and binding boundary checked")


if __name__=="__main__":
    if not __debug__:
        raise SystemExit("enable assertions")
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("files",type=Path,nargs="*")
    paths=parser.parse_args().files
    if not paths:
        check()
    elif len(paths)==1:
        print(json.dumps(best(load(paths[0])),default=str,indent=2))
    elif len(paths)==3:
        print(pay(menu(load(paths[0])),load(paths[1])["bid"],load(paths[2])))
    else:
        parser.error("use no files, a planning table, or trusted menu, bid file and record pair")
