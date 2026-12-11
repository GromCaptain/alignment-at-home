# SPDX-License-Identifier: Apache-2.0
"""Sufficient joint sizes for the empty-reserve plan with selective control refusal."""
from fractions import Fraction as F
import importlib.util
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from design import TYPES,N,M,rates
import monitor as mon
from bounds import high,low,ceiling

# Load the earlier power bound by its exact path to avoid a module-name collision.
spec = importlib.util.spec_from_file_location("registered_power",ROOT.parent/"R014-invitations"/"power.py")
reg = importlib.util.module_from_spec(spec)
spec.loader.exec_module(reg)


def curves(types,p,a,weighted=False,unit_rate=F(0)):
    B = sum(m*q for (m,c),q in zip(types,p))
    for j in range(mon.LEVELS):
        eta = F(1,2**j)
        if any(eta*c>=q and q!=1 for (m,c),q in zip(types,p)):
            continue
        vals = []
        prices = []
        for (m,c),q in zip(types,p):
            unit = c/q if weighted else F(1)
            cost = eta*c if q==1 else -low(1-eta*c/q)
            vals.append((cost/unit,m*q*unit))
            prices.append(cost/c)
        left = (sum(m*c for m,c in types) if weighted else B)*a
        total = F(0)
        for v,m in sorted(vals,reverse=True):
            z = min(m,left)
            total += z*v
            left -= z
        yield j,eta,high(F(40*(j+1)*(j+2))),total/(eta*N)+unit_rate*max(prices)/eta


def sufficient(p,a,delta,off=F(0),weighted=False,unit_rate=F(0)):
    choices = []
    for j,eta,ct,unknown in curves(TYPES,p,a,weighted,unit_rate):
        for k in range(4,16):
            lam = reg.stake(k,F(0))
            registered = reg.margin(k,F(1,10),F(1,10),delta,F(0))/lam
            gain = registered-M*(unknown+off)
            if gain>0:
                # The registered reciprocal power event gets .05, since the
                # all-empty coverage planning bound here is deterministic.
                cost = high(F(320*(k+1)*(k+2)))+high(F(160))+F(1,reg.DIGITS)
                choices.append((ceiling((cost/lam+M*ct/eta)/gain),k,j))
    return min(choices) if choices else None


def main():
    for budget in (1000,4000):
        for p in (rates(TYPES,budget),(F(budget,10000),)*2):
            for a in map(F,("0",".005",".01",".02",".035")):
                print("budget",budget,"contact",p,"control refused",a,
                      "registered size and levels",sufficient(p,a,F(".005")))
            print("budget",budget,"contact",p,"2% weighted",
                  sufficient(p,F(".02"),F(".005"),weighted=True))
    for p in (rates(TYPES,1000),(F(1,10),)*2,(F(1,12),F(1,4))):
        print("individual 44 / 100000, contact",p,
              sufficient(p,F(".004"),F(".005"),unit_rate=F(44,100000)))


if __name__=="__main__":
    if not __debug__:
        raise SystemExit("Assertions required")
    main()
