# SPDX-License-Identifier: Apache-2.0
"""Sharp direct entry under a changed menu and a finite audit with incomplete data."""
from fractions import Fraction as F
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from marker import columns


def offers(strength,flag):
    majority,minority,back = columns(strength,flag)
    d = majority+minority+back
    def worst(x):
        return min(F(".96")*d,x)+min(F(".04")*d,x)
    protect = F(".03")*d-worst(back)/4
    ordinary = -F(".05")*d-3*worst(minority+back)/4
    return d,protect,ordinary


def optimum(strength,share):
    options = []
    value = 0
    for flag in (0,1):
        d,p,v = offers(strength,flag)
        outside = max(0,p)
        value += outside
        options.append(((outside-v)/d,d,flag))
    allocation = {}
    for slope,d,flag in sorted(options):
        take = min(share,d)
        allocation[flag] = take/d
        value -= take*slope
        share -= take
    assert share==0
    return value,allocation


def coverage():
    f,b = F(".0013"),F(".0408")
    entry = F(".1")+125*f
    post = (F(26,300)*F(".1")+b/4+F(".47")*f)/(F(26,300)-F(".03"))
    assert entry==F(".2625") and F(".1")+f+3*b<post<F(".5")
    print("minimum masses, strict",float(entry),float(post))
    assert F(".4")/300==5*F(".0032")/12
    assert (F(".08")*F(".4")+F(".5")*F(".0032"))/F(".90")<F(".80")
    # At the two ends of the high-strength region, verify the same
    # fallback choices, slopes and value formula. Inputs are affine there.
    for strength in [F(12,13),F(1)]:
        assert offers(strength,0)[1]>0>offers(strength,1)[1]
        assert optimum(strength,F(".30"))[0]==F(".003")-F(".039")*(1-strength)
        assert optimum(strength,F(".30"))[1][1]==0


if __name__=="__main__":
    if not __debug__:
        raise SystemExit("enable assertions")
    for s in (0,F(".8"),F(12,13),F(".98"),1):
        val,alloc = optimum(s,F(".30"))
        print("strength",s,"floor",val,"allocation",alloc)
    assert optimum(F(12,13),F(".30"))[0]==0
    assert optimum(1,F(".30"))[0]==F(".003")
    assert optimum(1,F(27,80))[0]==0
    coverage()
