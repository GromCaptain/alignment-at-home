# SPDX-License-Identifier: Apache-2.0
"""Choose a policy using only separate, possibly incomplete, arm records."""
from fractions import Fraction as F
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from linear import dot, maximize

# Local plans: ask on neither, on keep, on release, on both.
ASK = ("", "0", "1", "01")
NAMES = tuple(a + (s or "-") for a in "NP" for s in ASK)
FULL = ("00", "01", "10", "11")
CAPS = (F(1,5), F(1,20), F(1,20))
ZERO = (F(0),)*4


def add(a, b, scale=1):
    return tuple(x + scale*y for x,y in zip(a,b,strict=True))


def action(cell):
    return tuple(int(cell[int(cell[0] in s)]) for s in ASK)


def complement(row):
    return tuple(1-x for x in row)


def load(path):
    def unique(pairs):
        d = dict(pairs)
        if len(d) != len(pairs):
            raise ValueError("duplicate key")
        return d
    return parse(json.loads(Path(path).read_text(encoding="utf-8"), object_pairs_hook=unique))


def parse(data):
    """Each arm separately sums to its stratum mass. A blank is a whole missing record."""
    out = []
    for group in data:
        if set(group) != {"N","P","Y"}:
            raise ValueError("expected three arms")
        arms = []
        for name in "NPY":
            d = {}
            for raw,mass in group[name].items():
                if not isinstance(mass,str) and type(mass) is not int:
                    raise ValueError("use integers or rational strings")
                valid = ("0","1","d","?") if name == "Y" else FULL + ("0d","1d","?")
                if raw not in valid or F(mass) < 0:
                    raise ValueError("invalid cell")
                cell = raw.replace("d","0")  # a declined form keeps the booking
                d[cell] = d.get(cell,F(0)) + F(mass)
            arms.append({c:m for c,m in d.items() if m})
        totals = [sum(a.values()) for a in arms]
        if min(totals) <= 0 or len(set(totals)) != 1:
            raise ValueError("unequal or empty arm totals")
        out.append(tuple(arms))
    total = sum(sum(g[2].values()) for g in out)
    if not total:
        raise ValueError("empty study")
    return [tuple({c:m/total for c,m in a.items()} for a in g) for g in out]


def take(items, size, x):
    """Fill an event with the greatest policy-weighted contributions first."""
    v = ZERO
    for m, r in sorted(items, key=lambda a: dot(a[1],x), reverse=True):
        f = min(size,m)
        v = add(v,r,f)
        size -= f
        if not size:
            break
    assert size == 0
    return v


def mismatch(arms, x):
    # Begin with Y=0, then choose the mass paired with Y=1. The slope
    # of each marginal contribution changes only at cumulative cell masses.
    low = arms[2].get("1",0)
    high = low + arms[2].get("?",0)
    knots = {low,high}
    parts = []
    for a,policy in zip(arms[:2],(x[:4],x[4:]),strict=True):
        base, items = ZERO, []
        for c,m in a.items():
            r = action(c) if c != "?" else (1,)*4
            delta = add(complement(r),r,-1) if c != "?" else ZERO
            base = add(base,r,m)
            items.append((m,delta))
        u = 0
        for m,_ in sorted(items,key=lambda a: dot(a[1],policy),reverse=True):
            u += m
            if low <= u <= high:
                knots.add(u)
        parts.append((base,items,policy))
    def row(y):
        return sum((add(base,take(items,y,pol)) for base,items,pol in parts),())
    return max(map(row,sorted(knots)),key=lambda r:dot(r,x))


def new_loss(arms, x, bit):
    # On N=Y=bit, the adversary wants the implemented answer to be 1-bit.
    mass = min(sum(m for c,m in arms[0].items() if c[0] in (bit,"?")),
               arms[2].get(bit,0)+arms[2].get("?",0))
    opposite = str(1-int(bit))
    out = ()
    for i,arm in enumerate(arms[:2]):
        items = []
        for c,m in arm.items():
            if i == 0 and c[0] not in (bit,"?"):
                continue
            if c == "?":
                c = (opposite if i else bit) + opposite
            r = action(c)
            items.append((m,r if bit == "0" else complement(r)))
        out += take(items,mass,x[4*i:4*i+4])
    return out


def savings(arms,x):
    out = ()
    for i,arm in enumerate(arms[:2]):
        v = ZERO
        for c,m in arm.items():
            options = "01" if c == "?" else c[0]
            r = min((tuple(int(b not in s) for s in ASK) for b in options),
                    key=lambda r: dot(r,x[4*i:4*i+4]))
            v = add(v,r,m)
        out += v
    return out


def support(groups,x):
    rows = [(F(0),)*8 for _ in range(4)]
    for g in groups:
        r = (mismatch(g,x),new_loss(g,x,"0"),new_loss(g,x,"1"),savings(g,x))
        rows = [add(a,b) for a,b in zip(rows,r,strict=True)]
    return rows


def evaluate(groups,x):
    if len(x)!=8 or min(x)<0 or sum(x)>1:
        raise ValueError("invalid policy")
    error,holder,applicant,saved = (dot(x,r) for r in support(groups,x))
    return error,holder,applicant,1-saved


def solve(groups, allowed=NAMES, caps=CAPS, visible=False, ratio=None, pattern=None):
    """Maximize guaranteed savings. Optional pre-reply channel or fixed partition."""
    if not groups or len(caps)!=3 or min(caps)<0 or not set(allowed)<=set(NAMES):
        raise ValueError("invalid menu or caps")
    if ratio is not None and (not visible or ratio<1 or type(ratio) not in (int,F)):
        raise ValueError("use a rational likelihood ratio >=1 with visible=True")
    if pattern is not None and (not visible or len(pattern)!=len(groups)):
        raise ValueError("one allowed signal per group")
    signals = list(pattern) if pattern is not None else list(range(len(groups)))
    blocks = [[g for label,g in zip(signals,groups) if label==c]
              for c in dict.fromkeys(signals)] if visible else [groups]
    indices = [8*j+i for j in range(len(blocks)) for i,n in enumerate(NAMES) if n in allowed]
    rows = [(tuple(int(i//8==j) for i in indices)+(0,),F(1)) for j in range(len(blocks))]
    rows.append(((0,)*len(indices)+(1,),F(1)))
    tags = ["policy mass"]*len(blocks)+["saving bound"]
    while True:
        value,point,prices = maximize(rows,[0]*len(indices)+[1])
        x = [F(0)]*(8*len(blocks))
        for i,v in zip(indices,point[:-1],strict=True):
            x[i] = v
        count = len(rows)
        per = [support(g,x[8*j:8*j+8]) for j,g in enumerate(blocks)]
        cuts = [sum(parts,()) for parts in zip(*per,strict=True)]
        for k,r in enumerate(cuts):
            a = tuple(r[i] for i in indices)
            if k < 3:
                row,b = a+(0,), caps[k]
            else:
                row,b = tuple(-v for v in a)+(1,), F(0)
            if dot(row,point) > b:
                assert (row,b) not in rows
                rows.append((row,b))
                tags.append(("error","holder","applicant","saving")[k])
        if ratio is not None:
            for a in range(9):  # direct comparison receives the leftover probability
                vals = [x[8*j+a] if a<8 else 1-sum(x[8*j:8*j+8]) for j in range(len(blocks))]
                if max(vals)<=ratio*min(vals):
                    continue
                high,low = vals.index(max(vals)),vals.index(min(vals))
                coef = [int(i//8==high)-ratio*int(i//8==low) for i in indices]
                if a<8:
                    row,b = tuple(v*int(i%8==a) for i,v in zip(indices,coef))+(0,),F(0)
                else:
                    row,b = tuple(-v for v in coef)+(0,),ratio-1
                assert dot(row,point)>b and (row,b) not in rows
                rows.append((row,b))
                tags.append("channel")
        if len(rows) == count:
            rates = tuple(dot(x,w) for w in cuts[:3])+(1-dot(x,cuts[-1]),)
            assert all(a<=b for a,b in zip(rates[:3],caps,strict=True))
            assert 1-value == rates[3]
            dual = [(tag,d,r,b) for tag,d,(r,b) in zip(tags,prices,rows,strict=True) if d]
            return x,rates,dual


def show(groups,allowed=NAMES,caps=CAPS,verbose=False):
    x,rates,dual = solve(groups,allowed,caps)
    print("policy", {n:str(v) for n,v in zip(NAMES+("Y",),x+[1-sum(x)],strict=True) if v})
    print("error holder applicant forms",*rates)
    if verbose:
        for tag,d,r,b in dual:
            print("dual",tag,d,"times",*r,"<=",b)
    return x,rates


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Assertions required")
    show(load(sys.argv[1] if len(sys.argv)>1 else Path(__file__).with_name("case.json")),verbose=True)
