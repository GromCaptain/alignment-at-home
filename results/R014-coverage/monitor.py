# SPDX-License-Identifier: Apache-2.0
"""Prefix bounds from optional capacity certificates plus the registered loss audit."""
from fractions import Fraction as F
from collections import Counter
import argparse
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/"R014-invitations"))
import audit as groups
from bounds import high,low

ALPHA = F(1,40)
LEVELS = 20


def parse(row):
    if not isinstance(row,dict) or set(row)!={"blocks","capacity","take","reports"}:
        raise ValueError("invalid capacity stratum")
    n,c,k = [groups.integer(row[a]) for a in ("blocks","capacity","take")]
    if not n or not c or k>n or not isinstance(row["reports"],dict):
        raise ValueError("invalid block count, capacity, quota or histogram")
    hist = {}
    refused = 0
    for s,m in row["reports"].items():
        if s=="?":
            b = c
            refused += groups.integer(m)
        elif s.isascii() and s.isdigit() and str(int(s))==s and 0<=int(s)<=c:
            b = int(s)
        else:
            raise ValueError("unknown or impossible capacity bound")
        hist[b] = hist.get(b,0)+groups.integer(m)
    if sum(hist.values())!=k:
        raise ValueError("every drawn block must leave one entry")
    return n,c,k,hist,refused


class Capacity:
    def __init__(self,invalid=F(0),track_units=False):
        if not 0<=invalid<=1:
            raise ValueError("invalid share must be between zero and one")
        self.invalid = invalid
        self.track_units = track_units
        self.unit_cap = self.off_cap = 0
        self.stakes = [F(1,2**j) for j in range(LEVELS)]
        self.costs = [high(F((j+1)*(j+2))/ALPHA) for j in range(LEVELS)]
        self.total = self.drawn = self.refused = 0
        self.offered_capacity = self.uninspected = 0
        self.weighted_refusal = F(0)
        self.deterministic = 0
        self.repairs = [Counter() for _ in self.stakes]
        self.unit_repairs = [Counter() for _ in self.stakes]
        self.count_repairs = Counter()

    def repair(self,items,left=None):
        if left is None:
            left = (self.drawn*self.invalid)//1
        extra = 0
        if left:
            for gap,count in sorted(items.items(),reverse=True):
                k = min(left,count)
                extra += k*gap
                left -= k
                if not left:
                    break
        return extra

    def add(self,rows):
        if not isinstance(rows,list):
            raise ValueError("control must be an array covering every eligible block")
        for row in rows:
            n,c,k,hist,r = parse(row)
            p = F(k,n)
            self.total += n*c
            self.drawn += k
            self.refused += r
            if k:
                self.offered_capacity += n*c
                self.weighted_refusal += r*c/p
            else:
                self.uninspected += n*c
            actual = sum(b*m for b,m in hist.items())
            self.deterministic += actual+(n-k)*c
            if self.invalid:
                for b,m in hist.items():
                    if b<c:
                        self.count_repairs[c-b] += m
            for j,lam in enumerate(self.stakes):
                if k==n:
                    self.costs[j] += lam*actual
                elif lam*c>=p:
                    self.costs[j] += lam*(actual+(n-k)*c)
                else:
                    self.costs[j] += sum(-m*low(1-lam*b/p) for b,m in hist.items())
                if self.invalid or self.track_units:
                    for b,m in hist.items():
                        if b<c:
                            gap = (lam*(c-b) if k==n or lam*c>=p else
                                   -low((1-lam*c/p)/(1-lam*b/p)))
                            if self.invalid:
                                self.repairs[j][gap] += m
                            if self.track_units:
                                self.unit_repairs[j][gap/(c-b)] += (c-b)*m
        return min(self.total+self.off_cap,
                   self.deterministic+self.repair(self.count_repairs)+self.unit_cap,
                   min((v+self.repair(r)+self.repair(u,self.unit_cap))//q
                       for v,q,r,u in zip(self.costs,self.stakes,self.repairs,self.unit_repairs)))


class Joint:
    def __init__(self,invalid=F(0),unit_rate=F(0)):
        if unit_rate<0:
            raise ValueError("invalid individual allowance")
        self.unit_rate = unit_rate
        self.reg = groups.Monitor(alpha=ALPHA)
        self.control = Capacity(invalid,bool(unit_rate))

    def add(self,row):
        if not isinstance(row,dict) or set(row)!={"registered","control","outside_cap"}:
            raise ValueError("supply registered audit, all control strata and off-frame cap")
        # A nonnegative absolute bound for cases outside this batch's capacity frame.
        off = groups.integer(row["outside_cap"])
        self.control.off_cap += off
        self.control.deterministic += off
        for j,q in enumerate(self.control.stakes):
            self.control.costs[j] += q*off
        r = self.reg.add(row["registered"])
        self.control.unit_cap = (r["registered"]*self.unit_rate)//1
        bound = self.control.add(row["control"])
        upper = [F(v)+groups.M*bound for v in r["upper_excess_counts"]]
        return dict(registered=r["registered"],group_invited=r["invited"],
                    group_refused=r["refused"],control_drawn=self.control.drawn,
                    control_refused=self.control.refused,omission_upper=bound,
                    individual_unit_cap=self.control.unit_cap,
                    control_refused_capacity_share=(str(self.control.weighted_refusal/self.control.offered_capacity)
                                                    if self.control.offered_capacity else None),
                    zero_quota_capacity=self.control.uninspected,
                    upper_excess_counts=[str(v) for v in upper],passed=max(upper)<=0)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file",type=Path)
    parser.add_argument("--invalid-share",type=groups.exact,default=F(0),
                        help="external prefix cap on incorrect returns per control invitation")
    parser.add_argument("--unit-rate",type=groups.exact,default=F(0),
                        help="external prefix bound on understated sampled places per registered case")
    args = parser.parse_args()
    monitor = Joint(args.invalid_share,args.unit_rate)
    i = 0
    with args.file.open(encoding="utf-8") as f:
        for i,line in enumerate(f,1):
            evidence = json.loads(line,object_pairs_hook=groups.unique)
            print(json.dumps({"batch":i,**monitor.add(evidence)}))
    if not i:
        raise ValueError("empty stream")


if __name__=="__main__":
    if not __debug__:
        raise SystemExit("Assertions required")
    main()
