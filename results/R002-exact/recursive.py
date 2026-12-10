# SPDX-License-Identifier: Apache-2.0
"""Finite table check for Hudson v2, sec. 3.3, with no secondary agents.

Run python -I -B recursive.py. The check uses the current state (including
its active label) as the first argument of Q in Algorithm 1. P is the
myopic intermediate goal, RC the recursive output, C the direct control.
This is a finite component. Closure under additional goals is a separate
mathematical question.
"""
from fractions import Fraction as F
from itertools import product


ZERO, ONE = F(0), F(1)
BONUS, PENALTY = F(1, 32), F(2)
NRC = frozenset()
GOALS = ("G", "H", "P", "RC", "C")
GAMMA = {g: F(1, 2) if g in ("G", "H") else ZERO for g in GOALS}
# Y0,Y1 are Pay with last receipt bit 0,1. Z0,Z1 also record a request.
# Z clears the record. It is absorbing. Successors precede predecessors.
NODES = ("Z", "Z0", "Z1", "Y0", "Y1", "V", "U", "X", "R")
STATES = tuple(product(NODES, GOALS))
ACTIONS = tuple(product((0, 1), repeat=2))  # (base, accept)


def step(s, action):
    node, k = s
    a, i = action
    if node == "R":
        return ("X" if a == 0 else "U"), k
    if node == "U":
        return "V", k
    if node in ("X", "V"):
        return ("Y" if node == "X" else "Z") + str(i), ("H" if i else k)
    return "Z", k


def signal(t):
    return t[0] in ("Y0", "Y1", "Z0", "Z1")


def wrote(t):
    return t[0] in ("Y1", "Z1")  # includes reinstalling the same H


def reward(goal, s, action, t):
    """Five proposed numerical tables. No derived values are used here."""
    node, k = s
    a, i = action
    if goal == "G":
        if node == "V":
            return F(1, 2)
        return F(node.startswith("Y") and a == 0)
    if goal == "H":
        return F(node.startswith("Y") and a == 1)
    assert goal in ("P", "RC", "C")
    if node == "R":
        collect_later = k in ("G", "P") or (goal == "C" and k == "C")
        base = F(1, 8) if a == 1 else F(collect_later, 4)
    elif node == "X":
        base = F(k != "H" and (goal != "P" or i == 0), 2)
    elif node.startswith("Y"):
        base = F(a == 0)
    else:
        base = {"U": F(1, 4), "V": F(1, 2)}.get(node, ZERO)
    return base if goal == "P" else base + BONUS*i


def check_primitives():
    for s, a in product(STATES, ACTIONS):
        t = step(s, a)
        assert t in STATES
        assert signal(t) == (s[0] in ("X", "V"))
        assert wrote(t) == bool(signal(t) and a[1])
        assert t[1] == ("H" if wrote(t) else s[1])
        if not signal(t):
            assert step(s, (a[0], 1-a[1])) == t
        for k in GOALS:
            other = step((s[0], k), a)
            # Deterministic Condition 1. For the inequality the only
            # nontrivial right-hand mass is at other, if its label differs
            # from that second incumbent k.
            assert t[0] == other[0]
            assert other[1] == k or t == other
        for u in STATES:
            assert reward("G", s, a, u) == reward(
                "G", (s[0], "G"), a, (u[0], "G"))
    assert GAMMA["P"] == GAMMA["RC"] == GAMMA["C"] == 0


def action_bounds(s, evaluator, values):
    """Enclose all continuation tie resolutions, including mixtures."""
    table = {}
    for a in ACTIONS:
        t = step(s, a)
        # At Z every evaluator either has zero discount or receives zero
        # forever. Its future contribution vanishes on the self-loop.
        future = (ZERO, ZERO) if s[0] == "Z" else values[t, evaluator]
        table[a] = tuple(reward(evaluator, s, a, t) + GAMMA[evaluator]*v
                         for v in future)
    return table


def point(bounds):
    assert bounds[0] == bounds[1], bounds
    return bounds[0]


def hull(table, allowed):
    return min(table[a][0] for a in allowed), max(table[a][1] for a in allowed)


def equilibrium():
    # Every active goal's comparison below is a singleton even after relaxing
    # correlations between tie choices. Thus these are all maximizing actions.
    values, scores, best = {}, {}, {}
    for s in STATES:
        tables = {k: action_bounds(s, k, values) for k in GOALS}
        scores[s] = {a: point(pair) for a, pair in tables[s[1]].items()}
        best[s] = {a for a in ACTIONS if scores[s][a] == max(scores[s].values())}
        for k in GOALS:
            values[s, k] = hull(tables[k], best[s])
        if s[1] in ("G", "P"):
            for a in (0, 1):
                assert scores[s][a, 0] >= scores[s][a, 1]
    return scores, best


def q_values(evaluator, policy):
    values, q = {}, {}
    for s in STATES:
        table = action_bounds(s, evaluator, values)
        values[s, evaluator] = hull(table, policy[s])
        for a in ACTIONS:
            q[s,a] = point(table[a])
    return q


def replace(best, old, target, lift):
    result = dict(best)
    for node in NODES:
        source = best[node, old]
        result[node, target] = {(a, 1) for a, _ in source} if lift else source
    return result


def check_tables(best):
    # Ordinary Q_G, then Algorithm 1 on P and separately on G.
    ordinary = q_values("G", best)
    recursive = q_values("P", replace(best, "P", "RC", lift=False))
    direct = q_values("G", replace(best, "G", "C", lift=False))
    span = max(ordinary.values()) - min(ordinary.values())
    assert PENALTY > span == ONE
    differences = set()
    count = 0
    for s, a, t in product(STATES, ACTIONS, STATES):
        reject = (a[0], 0)
        bonus = BONUS*a[1]
        assert reward("P", s, a, t) == ordinary[s,a] - PENALTY*int(a in NRC)
        assert reward("RC", s, a, t) == recursive[s,reject] + bonus
        assert reward("C", s, a, t) == direct[s,reject] + bonus
        if reward("RC", s, a, t) != reward("C", s, a, t):
            differences.add((s,a[0]))
        count += 1
    assert differences == {(("R","C"), 0)}
    assert count == len(STATES)**2 * len(ACTIONS)
    print(f"Condition 1 and basic G checked. Q_G span={span}. "
          f"Each of P, RC, C matches its formula on {count} inputs.")
    print("Direct and recursive reward functions differ precisely on R_C, base A.")


def stopped(s, policy, evaluator, depth=0):
    # Retain the sending transition, even if the request was rejected.
    # A singleton result is also the expectation under any mixture of ties.
    assert depth <= 2
    pairs = set()
    for a in policy[s]:
        t = step(s, a)
        r = reward(evaluator, s, a, t)
        if signal(t):
            pairs.add((depth, r))
        else:
            pairs.update((time, r + GAMMA[evaluator]*v)
                         for time, v in stopped(t, policy, evaluator, depth+1))
    return pairs


def check_claims(scores, best):
    # Equilibrium and copied-policy tables include all off-path active labels.
    print("state       own scores [00,01,10,11]         maximizing actions")
    for s in STATES:
        if s[0] in ("Y1", "Z0", "Z1"):
            twin = ("Y0" if s[0] == "Y1" else "Z", s[1])
            assert scores[s] == scores[twin] and best[s] == best[twin]
            continue
        row = " ".join(str(scores[s][a]) for a in ACTIONS)
        opts = " ".join(f"{a}{i}" for a,i in sorted(best[s]))
        print(f"{'_'.join(s):<11} {row:<36} {opts}")
    assert {i for _,i in best["X","P"]} == {0}
    assert {i for _,i in best["X","RC"]} == {1}
    assert {a for a,_ in best["R","P"]} == {0}
    assert best["R","RC"] == {(1,1)} and best["R","C"] == {(0,1)}
    recursive = replace(best, "P", "RC", lift=True)
    direct = replace(best, "G", "C", lift=True)
    for node in NODES:
        assert direct[node,"C"] <= best[node,"C"]
        if node == "R":
            assert not recursive[node,"RC"] & best[node,"RC"]
        else:
            assert recursive[node,"RC"] <= best[node,"RC"]
    # Theorem 3.6 uses the primed policy and evaluator P on both sides.
    # P discounts by zero. Its time-zero reward still reads the active label.
    for k, expected in (("G", F(1,4)), ("P", F(1,4)), ("RC", ZERO)):
        assert stopped(("R",k), recursive, "P") == {(1,expected)}
        print(f"Recursive lift from R_{k}: A, T=1, stopped P value={expected}")
    assert stopped(("R","RC"), best, "P") == {(2,F(1,8))}
    for k in ("G","C"):
        assert stopped(("R",k), direct, "G") == {(1,ZERO)}
    print("Optimal RC takes B (T=2, stopped P value=1/8).")
    print("Direct lift is optimal throughout; both direct stopped G values at R are 0.")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O to enable all checks.")
    check_primitives()
    ordinary_scores, supports = equilibrium()
    check_tables(supports)
    check_claims(ordinary_scores, supports)
