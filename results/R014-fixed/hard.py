# SPDX-License-Identifier: Apache-2.0
"""Exact counterexamples for the two-warning cumulative game in hard.md."""
from fractions import Fraction as Q

if not __debug__:
    raise SystemExit("Run without -O to enable the certificate checks.")

alpha, B, F = Q(".05"), Q(".0408"), Q(".0013")*2/3
s, r, a = Q(".03"), Q(".04"), Q(26,300)
loss, extra = -Q(74,300), Q(1,6)


def half(atoms, total):
    """Twice the joint score of the worst half, allowing a latent tie label."""
    assert sum(mass for _,mass in atoms)==total
    left, value = Q(total,2), 0
    for score,mass in sorted(atoms):
        assert mass>=0
        take = min(mass,left)
        value += 2*score*take
        left -= take
    assert left==0
    return value


def service(b,q,oracle):
    """T score and mass. Faults execute wrongly. Misses are actual declines."""
    f = 3*q/2
    t = min(r,f)
    assert 0<=t<=f and b>=0 and f+3*b<=Q(".9")
    h = s if oracle else 0
    return [(-h,Q(".1")), (loss-extra,t), (loss-h,f-t),
            (Q(1,300)-h,3*b), (a-h,Q(".9")-f-3*b)]


def p_only(oracle):
    return [(s-Q(".25"),r),(0 if oracle else s,1-r)]


def score(mode,parts):
    total = sum(n for n,_ in parts)
    if mode=="stable":
        return sum(n*half(atoms,1) for n,atoms in parts)
    assert mode=="pooled"
    return half([(v,n*w) for n,atoms in parts for v,w in atoms],total)


def force(mode,k,c,m):
    # First k T give an exact mixture with c times the planning signal law.
    assert 0<c<1
    early = service(c*B,1-c*(1-F),False)
    last = service(Q(0),Q(".6"),False)
    # Endpoint checks suffice by convexity, but enumerate here as well.
    for j in range(m):
        assert score(mode,[(j,p_only(False)),(k,early),(1,last)])<=0
    return alpha/c**k


def exclude(mode,k,c,m,H,q,ceiling):
    low = force(mode,k,c,m)
    n = H-m
    assert n>=k and F<q<1
    ratio = (1-q)/(1-F)
    trial = service(B*ratio,q,True)
    # This adverse comparison fails at H whenever P was used at least m times.
    for j in range(m,H+1):
        assert score(mode,[(j,p_only(True)),(H-j,trial)])<=0
    high = alpha/ratio**n
    assert low+high<ceiling<1-alpha
    print(mode,"at",H,"report probability below",float(ceiling),
          "from",float(low),float(high))


if __name__=="__main__":
    service(B,F,False)  # feasible planning world
    assert force("stable",13,Q(".797324"),239)<1-alpha
    assert force("pooled",31,Q(".909390"),270)<1-alpha
    print("Necessary total P allowances in the planning class 239 and 270")
    exclude("stable",11,Q(".7990174"),205,563,Q(".00635978"),Q(".94986"))
    exclude("pooled",31,Q(".9149656"),256,1422,Q(".00187833"),Q(".94892"))
