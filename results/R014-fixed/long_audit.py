# SPDX-License-Identifier: Apache-2.0
"""Exact label costs for long-audit.md. Standard library only."""

from fractions import Fraction as F
from math import comb


if not __debug__:
    raise SystemExit("Run without -O so the certificate checks execute.")


def log_bounds(x):
    """Enclose natural log by the odd-power series with geometric tail."""
    assert x > 0
    r = (x-1)/(x+1)
    partial = 2*sum(r**j/j for j in range(1, 36, 2))
    tail = 2*abs(r)**37/(37*(1-r*r))
    return partial-tail, partial+tail


def divergence_upper(p, q):
    return p*log_bounds(p/q)[1] + (1-p)*log_bounds((1-p)/(1-q))[1]


def atoms(t):
    """Full potential tuple = public branch, first loss, basic loss, extra loss."""
    masses = {}
    for z, clean in (("L", t), ("R", F(".5")-t)):
        masses[z, 0, 1, 1] = F(".05")
        masses[z, 0, 0, 1] = clean-F(".05")
        masses[z, 1, 0, 1] = F(".30")-clean
        masses[z, 1, 0, 0] = F(".20")
    assert min(masses.values()) >= 0 and sum(masses.values()) == 1
    return masses


def information():
    p = F(1, 5)
    t = F(49, 180)
    alt = atoms(F(".28"))
    small = atoms(t)
    large = atoms((F(".28")-p*t)/(1-p))
    cells = []
    for key, mass in alt.items():
        assert p*small[key] + (1-p)*large[key] == mass
        q = p*small[key]/mass
        if q != p:
            cells.append((divergence_upper(p, q), mass, q))
    cells.sort(reverse=True)
    need = F(".9")*(4*log_bounds(F(2))[0] + log_bounds(F(19, 16))[0])
    best, mass, q = cells[0]
    assert mass == F(".02") and q == F(5, 18)
    labels = need/best
    cases = need/sum(d*m for d, m, _ in cells)
    assert labels > F("164.3686") and cases > F("5311.64")
    # If even free cases are limited in expectation, exhaust the most
    # informative cells first in a relaxation of the learner's problem.
    remaining = need
    constrained = 0
    for d, m, _ in cells:
        used = min(6000*m, remaining/d)
        remaining -= used*d
        constrained += used
    assert remaining == 0 and constrained > 1062
    print("Information lower bounds on expected labels, cases, labels at 6000 cases")
    print(*(round(float(v), 6) for v in (labels, cases, constrained)))
    return labels


def sequential():
    """Track paired integer masses at the planning law and null boundary.

    The label is 1 for the smaller group. Denominators after n labels are
    5**n and 18**n. Among active strings with equal count the likelihood
    ratio is common, so aggregation preserves each stopping decision.
    """
    active = {0: (1, 1)}
    plan_den = null_den = 1
    pass_plan = pass_null = expected = 0
    for _ in range(1080):
        expected = 5*(expected + sum(a for a, _ in active.values()))
        pass_plan *= 5
        pass_null *= 18
        plan_den *= 5
        null_den *= 18
        children = {}
        for k, (a, b) in active.items():
            for j, u, v in [(k, 4*a, 13*b), (k+1, a, 5*b)]:
                old, other = children.get(j, (0, 0))
                children[j] = old+u, other+v
        active = {}
        for k, (a, b) in children.items():
            x, y = a*null_den, b*plan_den
            if 5*x >= 91*y:
                pass_plan += a
                pass_null += b
            elif 1000*x > 59*y:
                active[k] = a, b
    power = F(pass_plan, plan_den)
    size = F(pass_null, null_den)
    cost = F(expected, plan_den)
    assert size < F(".05") and power > F(".9504") and cost < F("164.895")
    # Enrollment mean 1250 at the cap of 125,000 histories. Chernoff
    # gives exp(-11.56) < .0001 even using e > 2.7 and exponent 10.
    assert F((1250-1080)**2, 2*1250) > 10 and F("2.7")**10 > 10000
    assert power - F(".0001") > F(".95")
    print("Sequential size, power, expected labels before the enrollment cap")
    print(*(round(float(v), 9) for v in (size, power, cost)))
    return cost


def fixed(n):
    """Most powerful randomized rule on exactly n eligible labels."""
    null = plan = 0
    for k in range(n+1):
        a = comb(n, k)*5**k*13**(n-k)
        b = comb(n, k)*4**(n-k)
        if 20*(null+a) > 18**n:
            coin = F(18**n-20*null, 20*a)
            assert 0 <= coin < 1 and 20*(null+coin*a) == 18**n
            return k, coin, (plan+coin*b)/5**n
        null += a
        plan += b
    raise AssertionError("exhausted label strings")


def fixed_checks():
    k, coin, power = fixed(388)
    assert fixed(387)[2] < F(".975") <= power and k == 93
    # Exact enrollment tail. Compare by integer products.
    for n in (42694, 42695):
        term = 99**n
        fail = term
        for j in range(1, 388):
            term, rem = divmod(term*(n-j+1), 99*j)
            assert rem == 0
            fail += term
        den = 100**n
        passes = 20*(den-fail)*power.numerator >= 19*den*power.denominator
        assert passes == (n == 42695)
    print("Fixed label cutoff, boundary coin, conditional power")
    print(k, round(float(coin), 9), round(float(power), 9))


def refusal_check():
    v = F(7, 72)
    assert F(".2") + F(".8")*v == F(5, 18)
    # At 10% independent refusal in the planning law, the observed
    # (small, refused, large) masses also fit the unsafe all-small refusals.
    c = F(".10")
    a = F(".2")*(1-c)
    h = a+c
    assert h > F(5, 18) and 1-h == F(".8")*(1-c)
    t = F(".30")-h/10
    assert t < F(49, 180)
    atoms(t)
    atoms((F(".28")-F(".2")*t)/F(".8"))


if __name__ == "__main__":
    lower = information()
    upper = sequential()
    assert upper < F("1.0033")*lower
    fixed_checks()
    refusal_check()
