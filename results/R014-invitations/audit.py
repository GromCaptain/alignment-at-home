# SPDX-License-Identifier: Apache-2.0
"""Anytime bounds for realized group loss. Input is a stream of sealed batches."""
from fractions import Fraction as F
from functools import lru_cache
import argparse
import json
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
from bounds import high,low

Q = ("0011","0101","0110")
H = F(3,20)
M = 1-H
ALPHA = F(1,20)
DIGITS = 10**16


def exact(x):
    if type(x) not in (int,str):
        raise ValueError("use integers or rational strings")
    return F(x)


def integer(x):
    if type(x) is not int or x<0:
        raise ValueError("nonnegative integer required")
    return x


def unique(pairs):
    out = dict(pairs)
    if len(out)!=len(pairs):
        raise ValueError("duplicate key")
    return out


def parse(row):
    # All rows within a submitted batch must be fixed before its audit draws.
    mode = row["mode"]
    extra = {"direct":set(),"coin":{"rate","nominated"},"quota":{"take","nominated"}}
    if mode not in extra or set(row)!={"mode","loss","n","reports"}|extra[mode]:
        raise ValueError("unknown mode or fields")
    n,b = integer(row["n"]),integer(row["loss"])
    if n==0 or b>1:
        raise ValueError("nonempty stratum with binary loss required")
    nominated = row.get("nominated",True)
    if type(nominated) is not bool:
        raise ValueError("nominated must be a boolean")
    p = F(1)
    if mode=="coin":
        p = exact(row["rate"])
    if mode=="quota":
        p = F(integer(row["take"]),n)
    if not 0<=p<=1:
        raise ValueError("invalid inclusion probability")
    count = hidden = 0
    adverse = [0]*4
    for key,m in row["reports"].items():
        j,r = key.split("/")
        if j not in Q or r not in ("0","1","?"):
            raise ValueError("invalid report")
        count += integer(m)
        if r=="?":
            hidden += m
        for y in range(4):
            if r=="?" or (r==j[y])==bool(b):
                adverse[y] += m
    if count>n or ((mode!="coin" or p in (0,1)) and count!=p*n):
        raise ValueError("report count inconsistent with draw")
    return b,nominated,n,p,count,hidden,adverse


def separation(flip):
    if flip not in (0,F(1,4)):
        raise ValueError("choose a clear bit or an independent quarter flip")
    return (1-2*flip)*F(2,3)


def stake(j,flip):
    return separation(flip)/(M*2**j)


def down(x):
    return (x*DIGITS)//1


@lru_cache(maxsize=8192)
def coefficients(b,direct,p,j,short,flip):
    lam = stake(j,flip)
    if (short and not direct) or p==0 or p<lam*M/separation(flip):
        # Ignore the stratum's reports. Charge the worst possible true excess.
        return down(-lam*max(b-H,0)),0,0
    z = lam*abs(b-H)/(2*separation(flip)*p)
    assert 0<z<=F(1,2)
    return down(-lam*(b-H)/4),down(low(1-z)),down(low(1+z))


class Monitor:
    def __init__(self,flip=F(0),levels=16,alpha=ALPHA,missing=F(0)):
        if not (0<alpha<1 and type(levels) is int and 1<=levels<=64):
            raise ValueError("invalid level or error allocation")
        separation(flip)
        if not 0<=missing<1:
            raise ValueError("invalid unregistered fraction bound")
        self.missing = missing
        self.flip = flip
        self.n = self.invited = self.refused = 0
        self.scores = {}
        for j in range(levels):
            cost = high(F(8*(j+1)*(j+2))/alpha)
            for short in (False,True):
                self.scores[j,short] = [down(-cost)]*4

    def add(self,batch):
        if not isinstance(batch,list) or not batch:
            raise ValueError("supply a nonempty array of strata")
        parsed = [parse(row) for row in batch]
        for b,direct,n,p,m,z,bad in parsed:
            self.n += n
            self.invited += m
            self.refused += z
            for (j,short),totals in self.scores.items():
                base,minus,plus = coefficients(b,direct,p,j,short,self.flip)
                for y,a in enumerate(bad):
                    totals[y] += n*base+a*minus+(m-a)*plus
        # The best bound can come from different components for different groups.
        extra = (self.n*self.missing)//(1-self.missing)
        upper = [M*extra+min(-F(t[y],DIGITS)/stake(j,self.flip)
                     for (j,_),t in self.scores.items()) for y in range(4)]
        return {"registered":self.n,"unregistered_cap":extra,
                "invited":self.invited,"refused":self.refused,
                "pass":max(upper)<=0,
                "upper_excess_counts":[str(v) for v in upper]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file",type=Path)
    parser.add_argument("--flip",choices=("0","1/4"),default="0")
    parser.add_argument("--levels",type=int,default=16)
    parser.add_argument("--missing",type=exact,default=F(0),help="external bound per tested interval")
    parser.add_argument("--windows",action="store_true",help="also test every batch interval, quadratic time")
    args = parser.parse_args()
    monitors = []
    with args.file.open(encoding="utf-8") as f:
        for i,line in enumerate(f,1):
            batch = json.loads(line,object_pairs_hook=unique)
            if args.windows or i==1:
                error = ALPHA/(i*(i+1)) if args.windows else ALPHA
                monitors.append(Monitor(F(args.flip),args.levels,error,args.missing))
            for start,monitor in enumerate(monitors,1):
                print(json.dumps({"start":start,"end":i,**monitor.add(batch)}))
    if not monitors:
        raise ValueError("no batches")


if __name__=="__main__":
    if not __debug__:
        raise SystemExit("Assertions required")
    main()
