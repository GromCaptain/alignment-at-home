# SPDX-License-Identifier: Apache-2.0
"""Cross-check studies on common latent populations, without drawing samples."""
from collections import defaultdict
from fractions import Fraction as F
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
import asking
import collect
import fresh
import long
import long_audit
import mistakes


def populations(h):
    t=F(".30")-h/10
    u=(F(".28")-t/5)*F(5,4)
    for small,weight,c in [(1,F(".20"),t),(0,F(".80"),u)]:
        from_rank=long.atom_law(c)
        from_cells={(early,side,b,e):m for (side,early,b,e),m
                    in long_audit.atoms(c).items() if m}
        assert from_rank==from_cells
        for key,m in from_rank.items():
            yield (small,*key),weight*m


def observe(h):
    raw=defaultdict(F)
    private=defaultdict(F)
    contrast=F(0)
    for (small,early,side,basic,extra),mass in populations(h):
        raw[early,side,basic,extra]+=mass
        contrast+=mass*(small-F(".5"))*(early==(side=="L"))
        for e,final in enumerate((basic,extra)):
            j=2*early+1-final
            for z in (0,1):
                private[side,e,j,z]+=mass*collect.rr(small,z)
    return dict(raw),dict(private),contrast


def risks():
    h=F(".20")
    plan,seen,k=observe(h)
    assert k==asking.base
    boundary=F(5,18)
    raw,other,k=observe(boundary)
    assert raw==plan and k==asking.base+asking.g
    for (s,e,j,z),m in seen.items():
        assert m/other[s,e,j,z]==collect.factor(s,e,j)[z]
    # The target passes on plan, ties at the boundary, and fails just above.
    for h,sign in [(F(".20"),-1),(boundary,0),(boundary+F("1e-6"),1)]:
        assert observe(h)[0]==plan
        risk=F(0)
        for (small,early,side,basic,extra),mass in populations(h):
            p=F(".1") if side=="L" else 1
            risk+=5*mass*small*(early or (p*extra+(1-p)*basic))
        assert (risk>F(".8"))-(risk<F(".8"))==sign


def fresh_support():
    # Independently integrate over the ranked responses, both logging arms
    # and both private outputs. Check the compressed planning calculations.
    for g in (0,1):
        for module in (fresh,mistakes):
            hist=defaultdict(F)
            for (small,early,side,basic,extra),mass in populations(F(".20")):
                for e,final in enumerate((basic,extra)):
                    for z in (0,1):
                        val=module.factor(g,side,early,e,final,z)
                        hist[val]+=mass*collect.rr(small!=g,z)/2
            expected=defaultdict(F)
            if module is fresh:
                for p,e in fresh.tab(g).values():
                    expected[e]+=p
            else:
                t,v=mistakes.tune(g)
                for z,p,j in fresh.plan(g):
                    expected[fresh.factors(t,z,v[z])[j]/(1+t*mistakes.C)]+=p
            assert hist==expected and sum(hist.values())==1


if __name__=="__main__":
    if not __debug__:
        raise SystemExit("enable assertions")
    risks()
    fresh_support()
    print("ranked populations, private likelihoods, risk crossing and both planning reductions agree")
