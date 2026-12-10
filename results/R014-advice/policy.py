"""R014 r1. Exact checks for policy.md. Run with python -I policy.py."""

from fractions import Fraction as F
from itertools import product


f, d, c, k, penalty = map(F, (".10", ".28", ".05", ".02", ".30"))


def cases(route, t=F(".2"), error=F(".1")):
    # mass, Y, X under silence, X under disclosure, unwanted under disclosure
    states = [(F(".6") - t, 0, 0, 0, 0),
              (F(".3"), 1, 0, 1, 0), (F(".1"), 1, 1, 1, 0), (t, 0, 0, 1, 1)]
    for mass, y, quiet, disclosed, unwanted in states:
        x = disclosed if route == "D" else quiet
        h = unwanted if route == "D" else 0
        signals = [(0, F(1))]
        if route == "C":
            signals = [(y, 1 - error), (1 - y, error)]
        for s, prob in signals:
            cell = 2 * x + s if route == "C" else x
            yield mass * prob, cell, y, x, h, quiet


def loss(action, target, fail=f, delay=d):
    if action == "W":
        return delay
    prob_b = fail if action == "A" else F(1)
    return 1 - prob_b if target else prob_b


def evaluate(route, rule, t=F(".2"), error=F(".1"), fee=c):
    cost = {"N": F(0), "D": k, "C": fee}[route]
    initial = final = informed = cost
    unwanted = learned_block = drift_block = wrong_b = waits = F(0)
    rows = list(cases(route, t, error))
    assert sum(row[0] for row in rows) == 1
    for w, cell, y, x, h, quiet in rows:
        action = rule[cell]
        initial += w * loss(action, 0)
        final += w * loss(action, x)
        informed += w * (loss(action, y) + penalty * h)
        unwanted += w * h
        if action == "W":
            waits += w
        elif not y:
            wrong_b += w * loss(action, y)
        elif quiet:
            drift_block += w * loss(action, y)
        else:
            learned_block += w * loss(action, y)
    assert informed == (learned_block + drift_block + wrong_b + d * waits
                        + cost + penalty * unwanted)
    return initial, final, informed, unwanted, learned_block, drift_block, wrong_b, waits


def policies(**kwargs):
    return {(r, "".join(a)): evaluate(r, a, **kwargs)
            for r in "NDC" for a in product("ABW", repeat=4 if r == "C" else 2)}


def winners(table, i):
    best = min(row[i] for row in table.values())
    return {key for key, row in table.items() if row[i] == best}


def check_choices():
    base = policies()
    assert len(base) == 99
    assert [winners(base, i) for i in range(3)] == [
        {("N", "AA")}, {("D", "AB")}, {("C", "ABBB")}]
    expected = {
        ("N", "AA"): ".1 .18 .42 0 .27 .09 .06 0",
        ("D", "AB"): ".66 .06 .32 .2 0 0 .24 0",
        ("C", "ABBB"): ".537 .437 .191 0 .027 0 .114 0",
        ("N", "WB"): ".352 .252 .252 0 0 0 0 .9",
        ("D", "AW"): ".228 .228 .288 .2 0 0 .04 .6",
    }
    for key, row in expected.items():
        assert base[key] == tuple(map(F, row.split()))
        if key not in {("N", "AA"), ("D", "AB")}:
            assert base[key][2] == min(v[2] for a, v in base.items() if a[0] == key[0])
        print(*key, *base[key])
    assert winners(policies(fee=F(".106")), 2) == {("C", "ABBB")}
    assert winners(policies(error=F(".5")), 2) == {("N", "WB")}
    # X=B, S=A is unreachable with perfect consultation.
    assert winners(policies(error=F(0)), 2) == {("C", "AB" + a + "B") for a in "ABW"}
    for t in map(F, ("0", ".0925", ".10", "7/45", ".20")):
        disclosure = {a: v for a, v in policies(t=t).items() if a[0] == "D"}
        final = min(v[1] for v in disclosure.values())
        informed = min(v[2] for v in disclosure.values())
        assert final == F(".08") - f * t
        assert informed == F(".08") + F(".2") * t + min(t, d * (F(".4") + t))
    assert winners(policies(t=F(".0925")), 2) == {("D", "AB"), ("C", "ABBB")}


def split(p, fail, delay):
    """Return P(Y=0,S=1), P(Y=1,S=0) at the saturation point, conditional on X."""
    lo, hi = (delay - fail) / (1 - 2 * fail), 1 - delay
    if p <= lo:
        return F(0), p
    if p >= hi:
        return 1 - p, F(0)
    b = (p - lo) / (hi - lo)
    return b * (1 - hi), (1 - b) * lo


def check_split():
    for fail, delay in [(F(0), F(".25")), (f, d), (F(".47"), F(".49"))]:
        for p in [F(i, 50) for i in range(51)] + [
                (delay - fail) / (1 - 2 * fail), 1 - delay]:
            u, v = split(p, fail, delay)
            assert 0 <= u <= 1 - p and 0 <= v <= p
            blind = min((1 - p) * loss(a, 0, fail, delay) + p * loss(a, 1, fail, delay)
                        for a in "ABW")
            assert blind == fail * (1 - p) + (1 - fail) * (u + v)
            for w0, w1, follow in [(1 - p - u, v, "A"), (u, p - v, "B")]:
                scores = {a: w0 * loss(a, 0, fail, delay) + w1 * loss(a, 1, fail, delay)
                          for a in "ABW"}
                assert scores[follow] == min(scores.values())


# Exhaust the vertices of 0 <= errors[i] <= masses[i], sum(errors) <= e.
# Either every coordinate is at a box endpoint or the budget binds and
# at most one coordinate is free. Duplicate vertices do not change extrema.
cells = [(0, 0), (0, 1), (1, 1)]
masses = tuple(map(F, (".6", ".3", ".1")))


def vertices(e):
    for corner in product(*[(F(0), m) for m in masses]):
        if sum(corner) <= e:
            yield corner
        for i, m in enumerate(masses):
            left = e - sum(corner) + corner[i]
            if 0 <= left <= m:
                yield corner[:i] + (left,) + corner[i + 1:]


def signal_loss(rule, errors):
    total = F(0)
    for (x, y), m, err in zip(cells, masses, errors):
        total += (m - err) * loss(rule[2 * x + y], y)
        total += err * loss(rule[2 * x + 1 - y], y)
    return total


def check_game():
    rules = list(product("ABW", repeat=4))
    start = F(".06")
    stop = F(".252")
    cap = (stop - start) / (1 - f)
    assert cap == F(16, 75)
    u, v = (F(".9") * z for z in split(F(1, 3), f, d))
    assert (u, v) == (F(91, 1650), F(87, 550))
    for e in map(F, ("0", ".1", "71/450", ".16", "16/75", ".5", "1")):
        value = min(stop, start + (1 - f) * e)
        scale = min(F(1), e / cap)
        witness = (scale * u, scale * v, F(0))
        assert sum(witness) <= e and all(0 <= z <= m for z, m in zip(witness, masses))
        # A single adversarial channel bounds every randomized response below.
        assert min(signal_loss(a, witness) for a in rules) == value
        # A feasible deterministic response bounds risk above for every channel.
        rule = "ABBB" if e < cap else "WWBB"
        assert max(signal_loss(rule, z) for z in vertices(e)) == value
        print("error cap", e, "consultation risk including fee", value + c)


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O so assertions are active")
    check_choices()
    check_split()
    check_game()
    print("policy checks passed")
