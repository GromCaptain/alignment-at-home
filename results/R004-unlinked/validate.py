# SPDX-License-Identifier: Apache-2.0
"""Predetermined held-out conjunction. No searches on the validation records."""
from fractions import Fraction as F
from decimal import Decimal, localcontext, ROUND_FLOOR, MAX_EMAX, MIN_EMIN
import json
from math import isqrt, prod
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
import decide as d

FIXTURE = Path(__file__).with_name("case.json")
LABELS = ("error","holder","applicant","forms","parity bias")
CAP = (*d.CAPS,F(57,100),F(1,25))
SIMPLE = [F(0)]*4 + [F(1,4),F(0),F(3,8),F(0)]
RATIO = (1,6,2)
ARMS = "NPY"


def scores(w,arm,cell):
    """Five scores. All sample slots count, including blank observations."""
    a,b = divmod(w,2)
    unknown = cell=="?"
    first = None if unknown else int(cell[0])
    after = None if unknown else (int(cell[-1]) if first else 0)
    def wrong(y):
        return 2*(first!=y) + 3*(after!=y)
    error = wrong(b) if arm=="P" else 5*int(arm=="Y" and first!=b)
    def side(y):
        if a!=y:
            return 5*int(arm=="N" and first!=a)
        if b!=y:
            return 5*int(arm=="Y" and first!=b)
        return wrong(y) if arm=="P" else 0
    forms = 3*(1+(first!=0)) if arm=="P" else 0
    bias = {"N":8*(first!=a),"P":4*unknown,"Y":8*(first!=b)}[arm]
    return tuple(F(s,8) for s in (error,side(0),side(1),forms,bias))


def distributions(groups):
    out = [[{} for _ in ARMS] for _ in CAP]
    for w,g in enumerate(groups):
        for j,arm in enumerate(ARMS):
            for c,m in g[j].items():
                for h,score in enumerate(scores(w,arm,c)):
                    tab = out[h][j]
                    tab[score] = tab.get(score,0)+m
    return out


def means(tables):
    return [sum(s*p for s,p in tab.items()) for tab in tables]


def invroot_upper(x):
    scale = 10**15
    return F(1+isqrt(scale**2*x.denominator//x.numerator),scale)


def factors(tables,cap,stake,support=None):
    mu = means(tables)
    gap = cap-sum(mu)
    offsets = [u+gap*c/sum(RATIO) for u,c in zip(mu,RATIO,strict=True)]
    assert sum(offsets)==cap and gap>0
    if support is None:
        support = [[F(s,8) for s in range(9)]]*3
    fs = [{s:1+stake*(z-s)/c for s in values}
          for z,c,values in zip(offsets,RATIO,support,strict=True)]
    assert all(min(f.values())>0 for f in fs)
    return fs


def rho(tables,fs):
    return prod(sum(p*invroot_upper(f[s]) for s,p in tab.items())**c
                for tab,f,c in zip(tables,fs,RATIO,strict=True))


def plan():
    tabs = distributions(d.load(FIXTURE))
    output = []
    for t,cap in zip(tabs,CAP,strict=True):
        # Choices use only the published planning example.
        def objective(a):
            f = factors(t,cap,a)
            return rho(t,f),a
        bound,stake = min(objective(F(i,128)) for i in range(1,128))
        assert bound < 1
        n = F(611,100)/(1-bound)
        rounds = -(-n.numerator//n.denominator)
        output.append((stake,rounds,factors(t,cap,stake)))
    return output


def counts(data):
    # Three independent samples in ratio 1:6:2. Observed stratum sizes may differ.
    if len(data)!=4 or any(set(g)!=set(ARMS) for g in data):
        raise ValueError("need strata 00,01,10,11 with all three histograms")
    for g in data:
        for j,a in enumerate(ARMS):
            if not isinstance(g[a],dict):
                raise ValueError("expected counts")
            keys = ("?","0","1","d") if j==2 else ("?",*d.FULL,"0d","1d")
            for c,m in g[a].items():
                if c not in keys or type(m) is not int or m<0:
                    raise ValueError("bad record or count")
    totals = [sum(sum(g[a].values()) for g in data) for a in ARMS]
    rounds = totals[0]
    if not rounds or totals!=[rounds*c for c in RATIO]:
        raise ValueError("include every slot, ratio 1:6:2")
    cleaned = [tuple({c.replace("d","0"):0 for c in g[a]} for a in ARMS) for g in data]
    for w,g in enumerate(data):
        for j,a in enumerate(ARMS):
            for c,m in g[a].items():
                cleaned[w][j][c.replace("d","0")] += m
    return distributions(cleaned)


def check_histograms(histograms,design):
    # Round down throughout. An ambiguous threshold comparison withholds a pass.
    # A fixed endpoint can be checked without storing the order.
    result = []
    with localcontext() as ctx:
        ctx.prec,ctx.rounding = 50,ROUND_FLOOR
        ctx.Emax,ctx.Emin = MAX_EMAX,MIN_EMIN
        for t,(_,_,fs) in zip(histograms,design,strict=True):
            wealth = Decimal(1)
            for tab,f in zip(t,fs,strict=True):
                for s,m in tab.items():
                    base = Decimal(f[s].numerator)/Decimal(f[s].denominator)
                    while m:
                        if m%2:
                            wealth *= base
                        m //= 2
                        if m:
                            base *= base
            result.append(wealth >= 20)
    return result


def verdict(data,design):
    return check_histograms(counts(data),design)


def demo_data(k):
    return [{a:{cell:m*c*k for cell,m in g[a].items()}
             for a,c in zip(ARMS,RATIO,strict=True)}
            for g in json.loads(FIXTURE.read_text(encoding="utf-8"))]


def unique(pairs):
    data = dict(pairs)
    if len(data)!=len(pairs):
        raise ValueError("duplicate key")
    return data


def main():
    design = plan()
    tabs = distributions(d.load(FIXTURE))
    for label,t,(stake,n,_) in zip(LABELS,tabs,design,strict=True):
        print(label,"score",sum(means(t)),"stake",stake,"rounds",n)
    print("sufficient slots at planning law",max(n for _,n,_ in design)*sum(RATIO))
    if len(sys.argv)>1:
        data = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"),object_pairs_hook=unique)
        v = verdict(data,design)
        print("components",v,"joint pass",all(v))
    else:
        test = demo_data(20)
        v = verdict(test,design)
        test[0]["P"] = {"?":sum(test[0]["P"].values())}
        bad = verdict(test,design)
        print("synthetic 20000 rounds",v,"masked first P stratum",bad)
        assert all(v) and not all(bad)


if __name__=="__main__":
    if not __debug__:
        raise SystemExit("Assertions required")
    main()
