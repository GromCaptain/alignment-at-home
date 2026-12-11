# SPDX-License-Identifier: Apache-2.0
"""Exact checks for drift-gate.md. All rates use population mass."""
from fractions import Fraction as F
from itertools import product

if not __debug__:
    raise SystemExit("Run without -O so the certificate checks execute.")

ZERO, ONE = F(0), F(1)
D, H, N, K = map(F, (".10", ".50", ".40", ".04"))
RSTAR, HEDGE = F(".028"), F(".12")


def entry(q, m, r):
    """Sign criterion and a fallback on the excluded. Require a>0."""
    a = F(".03") - F(".08") * q
    v = max(ZERO, a / F(".03")) if r > RSTAR else ZERO
    floor = N*a - F(".75")*q*m - F(".25")*(1-q)*r
    return min(a, floor + F(".25")*v*(r-RSTAR)), v


def loss(n, m, s, z, d):
    # Saturate wrong executions, old misses, then newly lost executions.
    wrong = min(n, m)
    old = min(n-wrong, s)
    new = min(d, z*(n-wrong-old))
    return wrong + (old+new)/4


def use(q, m, r, s, z, d):
    c = max(ZERO, F(".22") - q/4)
    v = HEDGE + (4*c if r > RSTAR else ZERO)
    floor = q*(F(".068") - loss(N, m, s, z, d))
    return floor - F(".00264") - c*min(r, RSTAR), v


def direct(q, t, v, m, r, trial=None):
    """Minimize over half composition and future returns for a *given* rule.

    trial=None means entry. Otherwise it gives s,z,d. For fixed excluded
    group mass g, ordinary and protected penalties are jointly attainable.
    Enumerate breaks in g, then allocate returns by their marginal cost.
    """
    cuts = {ZERO, D, K, K-r}
    oracle = ZERO if trial is None else F(".03")
    if trial is not None:
        s, z, d = trial
        cuts.update([H-m, H-m-s])
        if z:
            cuts.add(H-m-s-d/z)
    results = []
    for g in cuts:
        if not ZERO <= g <= D:
            continue
        n = H-g
        if trial is None:
            ordinary = -F(".05")*n - F(".75")*min(m, n)
        else:
            ordinary = F(".20")*n - loss(n, m, *trial)
        gain = q*ordinary + F(".03")*(n*t+g*v) - H*oracle
        left = K
        for price, mass in sorted([(t/4-oracle, r), (v/4-oracle, g)],
                                  reverse=True):
            charged = min(left, mass)
            gain -= max(ZERO, price)*charged
            left -= charged
        results.append(gain)
    return min(results)


def check_regions():
    # The universal sign proof is in the note. Probe both fallback regimes,
    # saturated capacities, zero recognition and complete recognition.
    Q = list(map(F, ["0", ".2", ".34", ".375", ".50", ".88", ".98", "1"]))
    tests = [None] + [tuple(map(F, x)) for x in [
        ("0", "0", "0"), (".1224", ".37", ".90"),
        (".2", ".8", ".01"), (".44", ".2", ".02"), ("0", "1", ".9")]]
    count = 0
    for q, m, r, trial in product(Q, map(F, ("0", ".0023", ".39")),
                                   (ZERO, F(".0023"), RSTAR, K), tests):
        bound, v = entry(q, m, r) if trial is None else use(q, m, r, *trial)
        actual = direct(q, 1-q, v, m, r, trial)
        assert (actual > 0) == (bound > 0)
        if bound > 0:
            assert actual == bound
        for w in {ZERO, HEDGE, 1-q, v, ONE}:
            for t in (ZERO, 1-q):
                other = direct(q, t, w, m, r, trial)
                assert other <= (bound if bound > 0 else ZERO)
        count += 1
    # At high return uncertainty entry itself can require a fractional fallback.
    q = F(".15")
    value, v = entry(q, ZERO, K)
    assert 0 < v < 1 and value > 0
    assert max(direct(q, 1-q, w, ZERO, K) for w in (ZERO, ONE)) < 0
    print(count, "sign checks. High-return entry", q, "excluded P", v, "gain", value)


def example():
    m = r = F(".0023")
    s, d, q0 = F(".1224"), F(".90"), F(1, 3)
    z0, slope = F(".37"), F("1.5")
    limit = (F(".012")-r/4)/(F(".032")+F(".75")*m-r/4)
    assert entry(limit, m, r)[0] == 0
    assert entry(q0, m, r)[0] == F(".000375")
    free = N-m-s
    c = F(".068") - m - (s+z0*free)/4 + r/4
    k = slope*free/4
    intercept = F(".00264") + F(".22")*r
    assert (c, k, intercept) == tuple(map(F, (".01020975", ".1032375", ".003146")))
    # Unclipped score rises up to q0, falls thereafter. Clipping to z=1
    # gives a negative ordinary coefficient. Dropping max(0, .22-q/4)
    # to its second argument only increases the score.
    assert 0 < c < k*q0 and loss(N, m, s, ONE, d) > F(".068")

    def score(q):
        z = min(ONE, z0+slope*abs(q-q0))
        out, v = use(q, m, r, s, z, d)
        assert v == HEDGE
        if z < 1 and q <= F(".88"):
            assert out == q*(c-k*abs(q-q0))-intercept
            assert direct(q, 1-q, v, m, r, (s, z, d)) == out or out <= 0
        return out

    assert score(q0) == F(".00025725")
    assert score(q0) - F(".03")*D*HEDGE == -F(".00010275")
    lo, hi = F(".3274892556"), F(".3435196915")
    eps = F(1, 10**10)
    assert score(lo) < 0 < score(lo+eps)
    assert score(hi) > 0 > score(hi+eps)
    # Targeted changes with the same average allowance can wipe out
    # every remaining execution in the adverse half.
    assert z0*(1-D-s) > free
    assert loss(N, m, s, ONE, z0*(1-D-s)) > F(".068")
    print("Entry upper endpoint", limit)
    print("Deployment roots in", float(lo), float(hi), "each plus (0, 1e-10)")
    print("Half gain at 1/3", score(q0))


if __name__ == "__main__":
    check_regions()
    example()
