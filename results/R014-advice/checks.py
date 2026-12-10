# SPDX-License-Identifier: Apache-2.0
"""Cross-check contract formulas, coupling reduction and audit score frontiers."""
from fractions import Fraction as F
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
from matching import ROUTES, PLANS, loss, solve, lines, endpoints
from robust import M, D, C, SEED, vertices, evidence, game, normalized
from score import design, gains, P, Q, MIX, project, CELLS
from decide import decide, unique
import json


def example():
    data = json.loads(Path(__file__).with_name("case.json").read_text(encoding="utf-8"),
                      object_pairs_hook=unique)
    assert decide(data)["guaranteed_gain"]=="1/250"
    assert decide(dict(data,allowance=None))["guaranteed_gain"]=="3/200"
    assert decide(dict(data,allowance=0))["guaranteed_gain"]=="0"
    assert decide(dict(data,allow_override=False))["guaranteed_gain"]=="0"


def contracts():
    count = 0
    for delta in map(F,("0",".01",".014",".04")):
        ws = vertices(M,evidence(delta))
        for c in map(F,("0",".01",".03",".05",".07")):
            g = F(".05")-F(".7")*c-delta
            u = F(1,12)+c+5*delta/3
            v = (F(".025")+F(".4")*c+delta)/F(".4")
            w = F(1,4)+c+F("2.5")*delta
            # Compute actual conditional excess of every local route.
            need = {(x,r):max(loss((r,r),z[4*x:4*x+4],D,c)-D for z in ws)
                    for x in range(2) for r in ROUTES}
            gain = {p:D-max(loss(p,z,D,c) for z in ws) for p in PLANS}
            for h in (0,u,v,w,max(u,v)/2,(w+max(u,v))/2):
                allowed = lambda x,r: need[x,r]<=h
                pure = max(gain[p] for p in PLANS if all(
                    allowed(x,r) for x,r in enumerate(p)))
                candidates = [0]
                if g>0 and h>=max(u,v):
                    candidates.append(F(".025")-c-delta)
                if g>0 and h>=w:
                    candidates.append(F(".05")-c-delta)
                assert pure==max(candidates),(c,delta,h,pure,candidates)
                checked = game(ws,c,allow=allowed)[0]
                assert checked==(max(g,0) if h>=max(u,v) else 0)
                count += 1
    print(count,"contract comparisons passed")


def pairs():
    ws = list(map(normalized,endpoints(SEED)))
    assert game(ws,allow=lambda x,r:"BA"[x] not in r)[0]==0
    assert all(game(vertices(M,[row]))[0]==0 for row in evidence())
    assert game(ws,h=0)[0]==0
    t = F(".45")
    linked = tuple(a+t*(b-a) for a,b in zip(*ws))
    assert game([linked],h=0)[0]>0
    # Compare independently generated vertices with the parity construction.
    for seed in [SEED,(0,1,0,2,0,0,0,0),(1,)*8,(1,4,2,7,3,4,5,9)]:
        z = normalized(seed)
        m = tuple(a+b for a,b in zip(z[::2],z[1::2]))
        bounds = []
        for mask in [(1,1,0,0),(0,0,1,1),(1,0,1,0),(0,1,0,1)]:
            v = sum(a*b for a,b in zip(mask,z[1::2]))
            bounds.extend([(mask,v),(tuple(-a for a in mask),-v)])
        vv = vertices(m,bounds)
        ends = endpoints(z)
        assert set(vv)==set(ends)
        assert game(vv)[0]==D-solve(lines(ends,D,C))[0]
    try:
        vertices(M,[((1,1,1,1),-1)])
    except ValueError as exc:
        assert "inconsistent" in str(exc)
    else:
        raise AssertionError("accepted impossible evidence")
    print("pair, authority, linked and infeasibility controls passed")


def scores():
    # A signed contrast annihilates intercepts. For each mode the maximum
    # contrast of a [0,1] score is the positive mass after projection.
    parity = (1,-1,-1,1,-1,1,1,-1)
    def contrast(g,mu,rho):
        assert sum(mu)==0
        def pos(mode):
            m = {}
            for k,v in zip(CELLS,mu):
                z = project(mode,k)
                m[z] = m.get(z,0)+v
            return sum(max(0,v) for v in m.values())
        a = max(map(pos,("XS","XY","SY")))
        return F(a+(pos("XSY")-a)*rho,sum(i*j for i,j in zip(g,mu)))
    for plans,mu,knots in [
        (P,(0,-1,-1,1,0,0,1,0),(F(2,13),F(4,17),F(3,4))),
        (Q,(0,1,0,0,1,-3,0,1),(F(5,23),F(11,20))),
        (MIX,(1,0,-1,0,1,-2,1,0),(F(1,4),))]:
        g = gains(plans)
        for rho in (F(0),*knots,F(1),F(1,100),F(1,2)):
            upper = min(F(1),contrast(g,mu,rho))
            if plans==P:
                upper = min(upper,contrast(g,(2,-2,-3,2,-1,0,3,-1),rho))
            if plans!=MIX:
                sign = 1 if plans==P else -1
                upper = min(upper,contrast(g,[sign*v for v in parity],rho))
            assert design(g,rho)[0]==upper
    assert all(design(gains(MIX,x),F(0))[0]==0 for x in (0,1))
    print("bounded score witnesses and contrast bounds passed")


if __name__=="__main__":
    if not __debug__:
        raise SystemExit("enable assertions")
    example()
    pairs()
    scores()
    contracts()
