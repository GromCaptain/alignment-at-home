# SPDX-License-Identifier: Apache-2.0
"""Count calibration and subsequent expert work against one list budget."""
import json
from fractions import Fraction as Q
from math import comb
from pathlib import Path
import runpy

HERE = Path(__file__).resolve().parent
cert = runpy.run_path(str(HERE/'certify.py'))


def loss(g,d,m,n,k,switch):
    """Expected remaining errors under a uniform lottery within priority tiers."""
    assert 0<g and 0<d and 0<=k<=g+d
    ig = min(g,k) if switch else max(0,k-d)
    return Q(m*(g-ig),g)+Q((n if switch else d-n)*(d-k+ig),d)


def compare(g,d,m,n,t,k):
    assert 2*t<=k
    h = cert['design'](g,d,t,t)[0]
    mass = issue = worse = fixed = changed = best = Q()
    den = comb(g,t)*comb(d,t)
    for x in range(t+1):
        for y in range(t+1):
            p = Q(comb(m,x)*comb(g-m,t-x)*comb(n,y)*comb(d-n,t-y),den)
            if not p:
                continue
            args = g-t,d-t,m-x,n-y,k-2*t
            old,new = loss(*args,False),loss(*args,True)
            yes = x>=h[y]
            if cert['claim'](g,d,t,t,m,n,x,y):
                assert new<=old
            mass += p
            issue += p*yes
            worse += p*(yes and new>old)
            fixed += p*old
            changed += p*(new if yes else old)
            best += p*min(old,new)
    assert mass==1 and worse<=Q(1,20) and best<=min(fixed,changed)
    return (loss(g,d,m,n,k,False),loss(g,d,m,n,k,True),Q((g+d-k)*(m+n),g+d),
            issue,worse,fixed,changed,best)


if __name__=='__main__':
    data = json.loads((HERE/'cells.json').read_text(encoding='utf-8'))
    print('split order budget pairs direct-P direct-A uniform-A issue worse paired-P gated paired-oracle')
    for split,orders in data.items():
        for order,item in orders.items():
            c = item['cells']
            g = sum(c[i] for i in [0,1,4,5])
            d = sum(c)-g
            k = (g+d)//6
            for t in (k//3,k//2):
                out = compare(g,d,sum(c[4:6]),sum(c[2:4]),t,k)
                print(split,order,k,t,*(f'{float(v):.7g}' for v in out))
