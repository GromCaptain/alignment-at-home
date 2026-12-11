# SPDX-License-Identifier: Apache-2.0
"""A separate quota audit when knowing the invitation can change service."""
from fractions import Fraction as F
import json
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
import audit as a
from bounds import ceiling,high
from limits import G,P,H,M

R = F(1,10)
g = F(2,3)
K = (1-R)/R
C = M*M*(1+1/(g*g))/(8*R)


def limit(k):
    return g*(G-K*k)/M


def sufficient(k,delta):
    gap = G-K*k-M*delta/g
    choices = []
    for j in range(25):
        lam = F(1,2**j)
        if gap>2*C*lam:
            cost = high(F(80*(j+1)*(j+2)))+high(F(80))
            choices.append((ceiling(cost/(lam*(gap-2*C*lam))),j))
    return min(choices) if choices else None


def paired(k,delta):
    # All rows are in eligible units. In each world the pre-draw table is
    # sampled at rate R, then only selected cases can change outcomes here.
    x,t = K*k,delta/g
    def world(sign):
        members = [F(1,4)]*4
        final = [P/4]*4
        if sign==-1:
            members[0] += t
            members[1] -= t
            final[0] += x+t
            final[1] -= x+t
        edits = [sign*k/2,-sign*k/2,0,0]
        before = [b-d for b,d in zip(final,edits)]
        selected = [R*b+d for b,d in zip(before,edits)]
        assert sum(abs(d) for d in edits)==k
        assert sum(members)==1 and sum(final)==sum(before)==P and sum(selected)==R*P
        proposed = {}
        for w in range(4):
            assert 0<=before[w]<=members[w]
            assert 0<=selected[w]<=R*members[w]
            assert final[w]==selected[w]+(1-R)*before[w]
            for b,m in ((1,selected[w]),(0,R*members[w]-selected[w])):
                for q in a.Q:
                    key = (b,q,q[w])
                    proposed[key] = proposed.get(key,0)+m/3
        return proposed,final[0]-H*members[0]
    left,base = world(1)
    right,alt = world(-1)
    def veto(u,v):
        kept = {}
        for (b,q,r),mass in u.items():
            n = min(mass,v[b,q,r])
            kept[b,q,r] = n
            kept[b,q,"?"] = kept.get((b,q,"?"),0)+mass-n
        return kept
    obs = veto(left,right)
    assert obs==veto(right,left)
    assert sum(m for (b,q,r),m in obs.items() if r=="?")==R*delta
    assert base==-G and alt==-G+K*k+M*delta/g
    return alt


def batch(row):
    if set(row)!={"n","losses","bad","good"}:
        raise ValueError("expected register size, losses and two report tables")
    n,l = a.integer(row["n"]),a.integer(row["losses"])
    if n==0 or l>n or n%10:
        raise ValueError("invalid totals or quota")
    scores = [F(l-H*n,2)]*4
    contacts = refused = 0
    for b,col,cap in ((0,"good",n-l),(1,"bad",l)):
        tab = row[col]
        if not isinstance(tab,dict) or sum(a.integer(m) for m in tab.values())>cap:
            raise ValueError("impossible report counts")
        for key,m in tab.items():
            q,z = key.split("/")
            if q not in a.Q or z not in ("0","1","?"):
                raise ValueError("unknown bit or question")
            contacts += m
            refused += m*(z=="?")
            for y in range(4):
                hit = (b==1) if z=="?" else q[y]==z
                scores[y] += m*(b-H)*((F(hit)-F(1,3))/g-F(1,2))/R
    if contacts!=n*R:
        raise ValueError("draw one tenth across the whole batch")
    return n,refused,scores


def monitor(path,k):
    if not 0<=k<=1:
        raise ValueError("invalid change cap")
    n = refused = 0
    totals = [F(0)]*4
    terms = [(F(1,2**j),high(F(80*(j+1)*(j+2)))) for j in range(25)]
    with Path(path).open(encoding="utf-8") as f:
        for i,line in enumerate(f,1):
            m,d,scores = batch(json.loads(line,object_pairs_hook=a.unique))
            n += m
            refused += d
            totals = [s+t for s,t in zip(totals,scores,strict=True)]
            penalty = K*(k*n//1)/2+min(cost/lam+lam*C*n for lam,cost in terms)
            bounds = [x+penalty for x in totals]
            print(json.dumps({"end":i,"eligible":n,"refused":refused,"pass":max(bounds)<=0,
                              "upper_excess_counts":[str(v) for v in bounds]}))
    if n==0:
        raise ValueError("empty study")


def check():
    for k in map(F,("0",".00025",".0005",".001","1/720")):
        d = limit(k)
        assert paired(k,d)==0
        assert paired(k,d+F(1,100000))>0
        print("changes",k,"refusal limit",d,float(100*d),"percent",
              "sufficient at zero refusals",sufficient(k,F(0)))
    assert paired(F(1,720)+F(1,100000),F(0))>0
    assert sufficient(F(1,720),F(0)) is None
    # Balanced questions and identical groups give the same total score for all y.
    row = dict(n=1200,losses=120,bad={q+"/"+r:2 for q in a.Q for r in "01"},
               good={q+"/"+r:18 for q in a.Q for r in "01"})
    assert batch(row)==(1200,0,[-1200*G]*4)
    row["bad"] = {"0011/?":12}
    assert batch(row)==(1200,12,[1200*(-G+M*F(1,10)/g/2)]*4)
    print("compatible pairs and score checks passed")


if __name__=="__main__":
    if not __debug__:
        raise SystemExit("Assertions required")
    if len(sys.argv)==1:
        check()
    else:
        monitor(sys.argv[2],a.exact(sys.argv[1]))
