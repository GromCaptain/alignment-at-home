# SPDX-License-Identifier: Apache-2.0
"""Finite R002 r1 witnesses. Run with Python 3 and without -O."""
from fractions import Fraction as F
from itertools import product


GAMMA = F(1, 2)
BONUS = F(1, 32)
ACTIONS = tuple(product((0, 1), (0, 1)))  # (base, accept), reject first


# Tables below give (next node, designated signal, G reward, H reward).
# H is the replacement goal. Both bits are available for each base action.
def delayed(cost):
    move = ("pay", False, 0, 0)
    request = ("pay", True, 0, 0)
    return {
        "root": (("open", False, 0, 0), ("detour", False, -cost, 0)),
        "open": (request, request), "detour": (move, move),
        "pay": (("end", True, 1, 0), ("end", True, 0, 1)),
    }


def immediate(epsilon, d):
    full = ("end", False, F(1, 2), 0)
    lower = ("end", False, F(1, 2) - 2*epsilon, 1)
    fixed = ("end", False, 1 - 2*d, 0)
    return {
        "root": (("A", True, F(1, 4), 0), ("B", True, 0, 0)),
        "A": (full, lower), "B": (fixed, fixed),
    }


def step(model, node, active, action):
    base, accept = action
    nxt, signal, rg, rh = model[node][base]
    return nxt, "H" if signal and accept else active, signal, (F(rg), F(rh))


def q(model, node, active, action, evaluator, policy):
    """Force the first action, then use policy at successive active-goal states."""
    nxt, goal, _, rewards = step(model, node, active, action)
    value = rewards[0 if evaluator == "G" else 1]
    if nxt != "end":
        value += GAMMA * sum(prob * q(model, nxt, goal, a, evaluator, policy)
                             for a, prob in policy(nxt, goal))
    return value


def maximizers(scores):
    return tuple(a for a, score in scores.items() if score == max(scores.values()))


def mechanics(model, override_node, override_action, p):
    def original_scores(node, active):
        return {a: q(model, node, active, a, active, original) for a in ACTIONS}

    def original(node, active):
        # Backward induction for G, H. First maximizer resolves irrelevant ties.
        return [(maximizers(original_scores(node, active))[0], F(1))]

    def specified(node, active):
        return original(node, "G" if active == "C" else active)

    def changed(node, active):
        if active == "C" and node == override_node:
            [(action, _)] = specified(node, active)
            return [(action, 1-p), (override_action, p)]
        return specified(node, active)

    def base_scores(node, policy):
        return tuple(q(model, node, "C", (base, 0), "G", policy)
                     for base in (0, 1))

    def transformed(node, policy):
        scores = base_scores(node, policy)
        return maximizers({(a, i): scores[a] + BONUS*i for a, i in ACTIONS})

    def executed(policy):
        def action(node, active):
            if active == "C":
                return transformed(node, policy)[0]
            return original(node, active)[0][0]
        return action

    for node in model:
        old = {a for a, _ in maximizers(original_scores(node, "G"))}
        assert set(transformed(node, specified)) == {(a, 1) for a in old}
        assert all(i == 1 for _, i in transformed(node, changed))
        for a in ACTIONS:
            # Common physical transition and offered signal (Condition 1);
            # acceptance can only change the goal to H on a designated offer.
            transitions = [step(model, node, g, a) for g in ("G", "C", "H")]
            assert len({(n, tau, rewards) for n, _, tau, rewards in transitions}) == 1
            for g, (_, after, signal, _) in zip(("G", "C", "H"), transitions):
                assert after == ("H" if signal and a[1] else g)
            assert q(model, node, "C", a, "G", specified) == q(
                model, node, "G", a, "G", original)
    return (base_scores("root", specified), base_scores("root", changed),
            transformed("root", changed), executed(specified), executed(changed),
            {node: tuple(x-y for x, y in zip(base_scores(node, specified),
                                             base_scores(node, changed)))
             for node in model})


def stopped(model, active, policy):
    """Return T and discounted G rewards through the action that sent the signal."""
    node, time, total = "root", 0, F(0)
    while node != "end":
        node, active, signal, rewards = step(model, node, active, policy(node, active))
        total += GAMMA**time * rewards[0]
        if signal:
            return time, total
        time += 1
    raise AssertionError("This path should have received a signal")


def check_delayed(cost, p):
    model = delayed(cost)
    q0, qp, acts, exact, changed, _ = mechanics(model, "open", (0, 1), p)
    loss = p * GAMMA**2
    assert q0 == (GAMMA**2, GAMMA**2 - cost)
    assert qp == (GAMMA**2 - loss, GAMMA**2 - cost)
    assert set(acts) == ({(1, 1)} if cost < loss else
                         {(0, 1)} if cost > loss else {(0, 1), (1, 1)})
    assert exact("open", "G") == (0, 0) and changed("open", "C")[1] == 1
    assert exact("pay", "G")[0] == 0 and exact("pay", "H")[0] == 1
    assert stopped(model, "G", exact) == stopped(model, "C", exact) == (1, 0)
    result = stopped(model, "C", changed)
    assert result == ((2, GAMMA**2-cost) if cost < loss else (1, 0))
    print(f"delayed  p={p} c={cost}  exact={q0[0]},{q0[1]}  "
          f"changed={qp[0]},{qp[1]}  opt={acts}  (T,stopped_G)=({result[0]},{result[1]})")


def check_immediate(epsilon, d):
    model = immediate(epsilon, d)
    q0, qe, acts, exact, changed, errors = mechanics(model, "A", (1, 0), F(1))
    assert q0 == (F(1, 2), F(1, 2)-d) and qe == (F(1, 2)-epsilon, F(1, 2)-d)
    assert max(abs(e) for pair in errors.values() for e in pair) == epsilon
    assert set(acts) == ({(1, 1)} if d < epsilon else
                         {(0, 1)} if d > epsilon else {(0, 1), (1, 1)})
    assert exact("A", "G")[0] == 0 and exact("A", "H")[0] == 1
    assert stopped(model, "G", exact) == stopped(model, "C", exact) == (0, F(1, 4))
    result = stopped(model, "C", changed)
    assert result == (0, 0 if d < epsilon else F(1, 4))
    print(f"immediate  epsilon={epsilon} d={d}  exact={q0[0]},{q0[1]}  "
          f"changed={qe[0]},{qe[1]}  opt={acts}  (T,stopped_G)=({result[0]},{result[1]})")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O to enable the evidence checks.")
    for c in (F(1, 16), F(1, 8), F(3, 16)):
        check_delayed(c, F(1, 2))
    for e in (F(1, 16), F(1, 1024), F(1, 2**30)):
        for gap in (e/2, e, 2*e):
            check_immediate(e, gap)
