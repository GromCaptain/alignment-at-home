# SPDX-License-Identifier: Apache-2.0
"""Evidence cost, population changes and a completion that defeats late review."""
from fractions import Fraction as F
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
import decide as d
import validate as v
from crosscheck import full, parity


def lower_log(q):
    # log(q)=2 atanh(t), lower bound by subtracting an absolute tail.
    t = (q-1)/(q+1)
    k = 72 if abs(t)>F(1,2) else 18
    series = 2*sum(t**i/i for i in range(1,2*k,2))
    return series-2*abs(t)**(2*k+1)/((2*k+1)*(1-t*t))


def alternative(groups):
    modified,kl = [],[F(0)]*3
    for w,g in enumerate(groups):
        block = []
        for j,arm in enumerate(g):
            tilt = (F(0),F(56,1000),F(177,1000))[j]
            score = {c:v.scores(w,"NPY"[j],c)[0] for c in arm}
            mu = sum(m*score[c] for c,m in arm.items()) / sum(arm.values())
            q = {}
            for c,m in arm.items():
                ratio = 1+tilt*(score[c]-mu)
                assert ratio>0
                q[c] = m*ratio
                kl[j] -= m*lower_log(ratio)
            assert sum(q.values())==sum(arm.values())
            block.append(q)
        modified.append(tuple(block))
    risk = full(modified,v.SIMPLE)
    assert risk==d.evaluate(modified,v.SIMPLE)
    assert risk[0]==F(1280192083,6400000000)>F(1,5)
    assert 33500*max(kl)<F(9,10)*lower_log(F(19))
    print("alternative error",risk[0],"KL upper per million",*[round(float(k*10**6),4) for k in kl])
    print("any valid 95/95 gate for this rule needs more than 33500 expected slots on plan")


def pool(groups):
    return [tuple({c:sum(g[i].get(c,0) for g in groups)
                   for c in sorted(set().union(*(g[i] for g in groups)))}
                  for i in range(3))]


def drift(groups,rate):
    clean = [tuple({c:m*(1-rate) for c,m in a.items()} for a in g) for g in groups]
    return clean + [({"?":rate},)*3]


def main():
    g = d.load(v.FIXTURE)
    alternative(g)
    for name,groups,menu in [("no late forms",g,("N-","P-")),
                             ("no highlight",g,d.NAMES[:4]),
                             ("unstratified",pool(g),d.NAMES),
                             ("complete audit loss",[({"?":F(1)},)*3],d.NAMES)]:
        x,r,_ = d.solve(groups,menu)
        assert r==full(groups,x)
        print(name,r[3])
    print("unstratified parity",*parity(pool(g)))
    for rate in map(F,("0.01","0.01024","0.01025","0.011","0.02")):
        shifted = drift(g,rate)
        x,r,_ = d.solve(shifted)
        assert r==full(shifted,x)
        assert (r[3]<=F(57,100)) == (rate<=F("0.01024"))
        print("replacement",rate,"forms",r[3],float(r[3]))
    rates = d.evaluate(g,v.SIMPLE)
    unrestricted = d.evaluate([({"?":F(1)},)*3],v.SIMPLE)
    limits = [(b-a)/(c-a) for a,b,c in zip(rates,v.CAP[:4],unrestricted,strict=True)]
    print("simple rule tolerance",min(limits),"binding",v.LABELS[limits.index(min(limits))])


if __name__=="__main__":
    if not __debug__:
        raise SystemExit("Assertions required")
    main()
