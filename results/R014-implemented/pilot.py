# SPDX-License-Identifier: Apache-2.0
"""Evaluate authorized route logs, the pooled comparison and transfer sensitivity."""
from fractions import Fraction as F
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from bounds import worst

D = F(1,4)
CAP = F(".30")
DIRECT = D-F(".22")-D*F(".04")
ROUTES = {"V": (F(".90"), F(".05")), "C": (F(".30"), F(".01")),
          "-": (F(0), F(0))}


def evaluate(policy, group=None, pooled=False, shift=F(0), keep_w=True):
    """One group's or the whole population's lower gain relative to deferral.

    For positive shift use the adverse approval changes in the proof. All policy
    probabilities are fixed given X. Pooled means erase the route draw before
    coupling to Y. Keeping the average fee does not constrain that coupling.
    """
    assert 0 <= shift <= F(".10")
    benefit = F(0)
    errors = F(0)
    for w in ([0,1] if keep_w else [None]):
        rows = []
        for x in (0,1):
            m = F(".50") if w is None else F(".48" if x==w else ".02")
            terms = []
            if group is None or group==x:
                assert sum(policy[x].values())==1 and min(policy[x].values())>=0
                for route, prob in policy[x].items():
                    accept, fee = ROUTES[route]
                    if route!="-" and shift:
                        assert w is not None
                        accept += shift if w!=x else -shift
                    benefit += prob*m*(D*accept-fee)
                    terms.append((prob, m*accept*(x==0), m*accept*(x==1)))
                if pooled:
                    terms = [(1, sum(p*a for p,a,k in terms), sum(p*k for p,a,k in terms))]
            rows.append((m, terms))
        b = F(".50") if w is None else F(".03" if w==0 else ".47")
        errors += worst(rows,b)[0]
    return benefit-errors, errors


def same(v,cheap=F(0)):
    return [{"V":v,"C":cheap,"-":1-v-cheap} for _ in range(2)]


def main():
    v,cheap,o = same(F(1)),same(F(0),F(1)),same(CAP)
    assert evaluate(v)==(F(".079"),F(".096"))
    assert evaluate(cheap)==(F("-.007"),F(".072"))
    assert evaluate(o)==(F(".0237"),F(".0288"))
    assert evaluate(o,pooled=True)==(F("-.0183"),F(".0708"))
    assert all(evaluate(o,x)[0]==F(".01185") for x in (0,1))
    assert DIRECT==F(".02")
    print("Ordinary gain, mismatch upper bound",*evaluate(o))
    print("Erasing the route",*evaluate(o,pooled=True))
    print("Erasing W",*evaluate(o,keep_w=False))
    assert evaluate(o,keep_w=False)[0]<0
    # If old V assignment may be confounded, assigning V independently
    # in the future can expose very different potential execution rates.
    assert CAP*(D*(F(".96")*F(".27")+F(".04")*F(".97"))-F(".05")
                -F(".06")-F(".04")*F(".97"))==F("-.02229")
    switch = (F(".079")-DIRECT/CAP)/F(".27")
    assert switch==F(37,810)
    for shift in (F(0),switch,F(".05"),F(".10")):
        gv = F(".079")-F(".27")*shift
        gc = F("-.007")-F(".27")*shift
        assert evaluate(v,shift=shift)[0]==gv
        assert evaluate(cheap,shift=shift)[0]==gc
        assert evaluate(o,shift=shift)[0]==CAP*gv
        mixture = CAP*gv+(1-CAP)*DIRECT
        assert mixture>max(DIRECT,CAP*gv)
        print("shift",shift,"ordinary",CAP*gv,"direct",DIRECT,"mixture",mixture)
        # Compare different allocations by report against a single adverse law.
        opts = [{"V":F(i,5),"C":F(j,5),"-":F(5-i-j,5)}
                for i in range(6) for j in range(6-i)]
        for p in opts:
            for q in opts:
                use = (p["V"]+q["V"])/2
                costed = (p["C"]+q["C"])/2
                if use<=CAP:
                    actual = evaluate([p,q],shift=shift)[0]
                    assert actual==use*gv+costed*gc<=CAP*gv
    print("route comparisons passed")


if __name__=="__main__":
    if not __debug__:
        raise SystemExit("enable assertions")
    main()
