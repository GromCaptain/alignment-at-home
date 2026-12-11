# SPDX-License-Identifier: Apache-2.0
"""Some eligible people never receive a question. Exact witnesses and a fixed test."""
from fractions import Fraction as F
import json
from math import factorial,isqrt
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
import evidence as e

G,M,R = F(1,80),F(17,20),F(2,3)


def tolerance(tau):
    return R*(G-tau)/(M*(1-tau))


def witness(tau,delta):
    # Eligible masses. The target is 0 and the donor 1. Public questions are
    # drawn only after invitations, independently of everything else.
    s = (1-tau)*delta/R
    p = {(b,w):F(1 if b else 9,40) for b in (0,1) for w in range(4)}
    q = dict(p)
    q[0,0] -= tau
    q[1,0] += tau+s
    q[1,1] -= s
    assert min(q.values())>=0
    assert q[1,0]-F(3,20)*(q[1,0]+q[0,0])==tau+M*s-G
    def invite(law,hidden_outcome):
        tab = {}
        for (c,w),m in law.items():
            mass = m-tau*int(c==hidden_outcome and w==0)
            for j in e.QUESTIONS:
                key = c,j,j[w]
                tab[key] = tab.get(key,0)+mass/(3*(1-tau))
        assert sum(tab.values())==1
        return tab
    left,right = invite(p,0),invite(q,1)
    def obs(a,b):
        seen = {}
        for (c,j,z),m in a.items():
            kept = min(m,b[c,j,z])
            seen[c,j,z] = kept
            seen[c,j,None] = seen.get((c,j,None),0)+m-kept
        return seen
    observed = obs(left,right)
    assert observed==obs(right,left)
    assert sum(m for (c,j,r),m in observed.items() if r is None)==delta
    return q[1,0]/(q[1,0]+q[0,0])


def bound(tau,hist):
    if not 0<=tau<1:
        raise ValueError("use a fraction in [0,1)")
    n = sum(hist)
    # log 20 < 3. Round upwards.
    scale = 10**15
    radius = F(1+isqrt(3*scale**2//(2*n)),scale)*M
    return sum(z*m for z,m in zip(e.Z,hist,strict=True))/n+radius+R*M*tau/(1-tau)


def joint(tau,data):
    return all(bound(tau,h)<=0 for h in e.counts(data))


def sufficient(tau,delta):
    gap = R*(G-tau)/(1-tau)-M*delta
    if gap<=0:
        return None
    n = F("7.35")*M**2/gap**2
    return -(-n.numerator//n.denominator)


def check():
    for x,target in ((F(3),20),(F("4.4"),80)):
        assert sum(x**i/factorial(i) for i in range(25))>target
    for tau in map(F,("0",".002",".005",".010",".0125")):
        d = tolerance(tau)
        assert witness(tau,d)==F(3,20)
        assert witness(tau,d+F(1,10**5))>F(3,20)
        print("omitted",tau,"threshold",d,"sufficient at .006",sufficient(tau,F(".006")))
    print("joint counterexample loss",witness(F(".005"),F(".006")))
    assert joint(F(0),e.example()) and not joint(F(".005"),e.example())


if __name__=="__main__":
    if not __debug__:
        raise SystemExit("Assertions required")
    if len(sys.argv)==1:
        check()
    else:
        data = json.loads(Path(sys.argv[2]).read_text(encoding="utf-8"),object_pairs_hook=e.unique)
        print("joint pass",joint(F(sys.argv[1]),data))
