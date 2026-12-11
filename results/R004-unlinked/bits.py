# SPDX-License-Identifier: Apache-2.0
"""A randomized one-bit observation per study record. No marker in service."""
from fractions import Fraction as F
from itertools import product
from pathlib import Path
import json
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
import decide as d
import validate as v
from stress import pool
from crosscheck import full

CHANNELS = tuple(product((2,1,3), (0,1)))  # high bit, low bit, xor. Report 0 or 1.


def sign(w,j):
    return (-1)**((w&j).bit_count())


def probability(w,j,r,kappa):
    return (1+(-1)**r*sign(w,j)*kappa)/6


def transform(arm,cell,kappa):
    src = [v.scores(w,arm,cell) for w in range(4)]
    out = []
    for j,r in CHANNELS:
        out.append(tuple(sum(s*(1+3*(-1)**r*sign(w,j)/kappa) for w,s in enumerate(row))/4
                         for row in zip(*src,strict=True)))
    for w in range(4):
        assert tuple(sum(s*probability(w,j,r,kappa) for s,(j,r) in zip(row,CHANNELS,strict=True))
                     for row in zip(*out,strict=True))==src[w]
    return out


def transmit(groups,kappa):
    result = []
    for j,r in CHANNELS:
        group = []
        for i in range(3):
            arm = {}
            for w,g in enumerate(groups):
                for cell,m in g[i].items():
                    arm[cell] = arm.get(cell,0)+m*probability(w,j,r,kappa)
            group.append(arm)
        result.append(tuple(group))
    return result


def histograms(received,kappa):
    hist = [[{} for _ in v.ARMS] for _ in v.CAP]
    for i,arm in enumerate(v.ARMS):
        for cell in (("0","1","?") if i==2 else (*d.FULL,"?")):
            for g,row in zip(received,transform(arm,cell,kappa),strict=True):
                for t,s in zip(hist,row,strict=True):
                    tab = t[i]
                    tab[s] = tab.get(s,0)+g[i].get(cell,0)
    return hist


def design(groups,kappa):
    tables = histograms(transmit(groups,kappa),kappa)
    assert list(map(v.means,tables))==list(map(v.means,v.distributions(groups)))
    out = []
    for t,b in zip(tables,v.CAP,strict=True):
        # Keep factors positive on the full support, even unseen records.
        def objective(a):
            f = v.factors(t,b,a,t)
            return v.rho(t,f),a
        limit = min(F(1),*(F(c)/max(tab) for tab,c in zip(t,v.RATIO,strict=True) if max(tab)>0))
        rho,stake = min(objective(limit*i/2**p) for p in (7,11,15) for i in range(1,128))
        assert rho<1
        n = F("6.11")/(1-rho)
        out.append((stake,-(-n.numerator//n.denominator),v.factors(t,b,stake,t)))
    return out


def read_counts(data):
    if len(data)!=6:
        raise ValueError("expected six blocks, by question and reported bit")
    result = []
    for block in data:
        if set(block)!=set(v.ARMS):
            raise ValueError("expected all three arms")
        row = []
        for i,a in enumerate(v.ARMS):
            arm = {}
            allowed = ("?","0","1","d") if i==2 else ("?",*d.FULL,"0d","1d")
            for c,m in block[a].items():
                if c not in allowed or type(m) is not int or m<0:
                    raise ValueError("invalid cell")
                cell = c.replace("d","0")
                arm[cell] = arm.get(cell,0)+m
            row.append(arm)
        result.append(tuple(row))
    totals = [sum(sum(g[i].values()) for g in result) for i in range(3)]
    if not totals[0] or totals!=[totals[0]*c for c in v.RATIO]:
        raise ValueError("include every slot, ratio 1:6:2")
    return result


def main():
    g = d.load(v.FIXTURE)
    if len(sys.argv)>1:
        k = {"clear":F(1),"noisy":F(1,2)}[sys.argv[1]]
        counts = read_counts(json.loads(Path(sys.argv[2]).read_text(encoding="utf-8"),object_pairs_hook=v.unique))
        verdict = v.check_histograms(histograms(counts,k),design(g,k))
        print("components",verdict,"joint pass",all(verdict))
        return
    costs = []
    for suffix in product("01",repeat=3):
        part = "0"+"".join(suffix)
        coarse = [pool([h for h,b in zip(g,part,strict=True) if b==label])[0] for label in sorted(set(part))]
        x,r,_ = d.solve(coarse)
        assert r==full(coarse,x)
        print("fixed audit partition",part,r[3])
        costs.append(r[3])
    assert min(costs)==F(19053,31928)>F(57,100)
    for k in (F(1),F(1,2)):
        D = design(g,k)
        n = max(a for _,a,_ in D)
        print("kappa",k,"rounds",*[a for _,a,_ in D],"sufficient slots",9*n)
        assert 9*n<10**9
        # Exact artificial histograms at planning frequencies, rounded up to full blocks.
        m = 12000*((n+11999)//12000)
        data = [{a:{cell:int(p*c*m) for cell,p in tab.items()}
                 for tab,c,a in zip(h,v.RATIO,v.ARMS,strict=True)} for h in transmit(g,k)]
        received = read_counts(data)
        assert sum(sum(row[0].values()) for row in received)==m
        assert all(v.check_histograms(histograms(received,k),D))
        for block in data:
            block["P"] = {"?":sum(block["P"].values())}
        assert not all(v.check_histograms(histograms(read_counts(data),k),D))


if __name__=="__main__":
    if not __debug__:
        raise SystemExit("Assertions required")
    main()
