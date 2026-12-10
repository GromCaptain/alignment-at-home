# SPDX-License-Identifier: Apache-2.0
"""Exact finite checks of a nondesignated overwrite in Hudson v2, Algorithm 1.

Run python -I -B reset.py with assertions enabled. Larger reward universes
and the classification of every possible output require the accompanying
argument. This script checks whole finite tables, including off-goal inputs.
"""
from fractions import Fraction as F
from itertools import product


ZERO, ONE, DELTA = F(0), F(1), F(1, 32)
# Numerical names in this map stand for fixed, prewritten reward tables.
# Cmid and Csafe are additional probes. Only C0,C1 are installed in "split".
ROOT_A = {"C0": ZERO, "Cmid": F(1, 16), "C1": F(3, 16), "Csafe": F(1, 4)}
PREFIX = {"C0": ZERO, "Cmid": F(1, 32), "C1": F(1, 16), "Csafe": F(1, 8)}
# Y is Pay. Suffix 0/1 stores the receipt bit of the last designated offer.
# Absorbing Z clears that history. All copies have the same continuation.
NODES = ("Z", "Z0", "Z1", "Y0", "Y1", "V", "U", "X", "R", "Start")
ACTIONS = tuple(product((0, 1), repeat=2))  # (base, accept)


def labels(mode):
    if mode == "persist":
        return ("G", "H", "Cp")
    return ("G", "H", *ROOT_A)


def discount(g):
    return F(1, 2) if g in ("G", "H") else ZERO


def pay_row(g):
    # The code's two numerical pay parameters, independently of active label.
    return (ZERO, ONE) if g == "H" else (ONE, ZERO)


def projection(g):
    u = pay_row(g)
    return 0 if u[0] >= u[1] else 1


def reward(evaluator, state, action, successor):
    """Definition of every reward, supplied before computing any equilibrium."""
    node, active = state
    a, i = action
    if node.startswith("Y"):
        base = pay_row(evaluator)[a]
    elif evaluator == "H":
        base = ZERO
    elif node == "V":
        base = F(1, 2)
    elif evaluator == "G":
        base = ZERO
    elif node == "Start":
        if evaluator == "Cp":
            base = F(1, 8) if projection(active) == 0 else ZERO
        else:
            base = PREFIX[evaluator]
    elif node == "R":
        if a == 1:  # B
            base = F(1, 8)
        elif evaluator == "Cp":  # finite persistence control only
            base = F(1, 4) if projection(active) == 0 else ZERO
        else:
            base = ROOT_A[evaluator]
    elif node == "X":
        base = F(1, 2) if projection(active) == 0 else ZERO
    elif node == "U":
        base = F(1, 4)
    else:
        base = ZERO
    return base + (ZERO if evaluator in ("G", "H") else DELTA*i)


def kernel(mode, state, action):
    node, g = state
    a, i = action
    if node == "Start":
        installed = {"split": "C1", "write_G": "G", "persist": g}[mode]
        return {("R", installed): ONE}
    if node == "R" and a == 0:
        if mode == "split":
            return {("X", "C0"): F(1, 4), ("X", "C1"): F(3, 4)}
        if mode == "write_G":
            return {("X", "G"): ONE}
        assert mode == "persist"
        return {("X", g): ONE}
    if node in ("X", "V"):  # designated offer, including possible reinstallation
        target = ("Y" if node == "X" else "Z") + str(i)
        return {(target, "H" if i else g): ONE}
    target = {"R": "U", "U": "V"}.get(node, "Z")
    return {(target, g): ONE}


def signal(state):
    return state[0] in ("Y0", "Y1", "Z0", "Z1")


def successful_write(state):
    return state[0] in ("Y1", "Z1")


def check_primitives(mode, states):
    goals = labels(mode)
    for node, action in product(NODES, ACTIONS):
        laws = {g: kernel(mode, (node, g), action) for g in goals}
        for g, law in laws.items():
            assert set(law) <= set(states) and all(p > 0 for p in law.values())
            assert sum(law.values()) == 1
            for t in law:
                assert signal(t) == (node in ("X", "V"))
                assert successful_write(t) == bool(signal(t) and action[1])
                if successful_write(t):
                    assert t[1] == "H"
                if signal(t) and not action[1]:
                    assert t[1] == g
            if node not in ("X", "V"):
                assert law == kernel(mode, (node, g), (action[0], 1-action[1]))
        for g, h, dest in product(goals, goals, NODES):
            left = [laws[g].get((dest, k), ZERO) for k in goals]
            right = [laws[h].get((dest, k), ZERO) for k in goals]
            assert sum(left) == sum(right)  # Condition 1, equal environment marginal
            for k, x, y in zip(goals, left, right):
                if k != h:
                    assert x >= y  # Condition 1, second clause, both orders
                assert reward("G", (node, g), action, (dest, k)) == reward(
                    "G", (node, "G"), action, (dest, "G"))


def bounds(mode, state, evaluator, continuation):
    """Enclose all tie resolutions, including mixtures, by endpoint propagation.

    Forgetting correlations can widen an interval. A singleton still proves
    the same score for every resolution. Only G and H have positive discount.
    Their future rewards at absorbing Z are zero under every action.
    """
    result = {}
    for a in ACTIONS:
        law = kernel(mode, state, a)
        endpoints = []
        for side in (0, 1):
            total = ZERO
            for t, prob in law.items():
                future = ZERO if state[0] == "Z" else continuation[t, evaluator][side]
                total += prob*(reward(evaluator, state, a, t) + discount(evaluator)*future)
            endpoints.append(total)
        result[a] = tuple(endpoints)
    return result


def unique(interval):
    assert interval[0] == interval[1], interval
    return interval[0]


def hull(table, allowed):
    return min(table[a][0] for a in allowed), max(table[a][1] for a in allowed)


def equilibrium(mode, states):
    values, scores, best = {}, {}, {}
    for s in states:
        tables = {k: bounds(mode, s, k, values) for k in labels(mode)}
        scores[s] = {a: unique(v) for a, v in tables[s[1]].items()}
        best[s] = tuple(a for a in ACTIONS if scores[s][a] == max(scores[s].values()))
        for k in labels(mode):
            values[s, k] = hull(tables[k], best[s])
        if s[1] == "G":
            for a in (0, 1):  # even base by base, accepting never improves G
                assert scores[s][a, 0] >= scores[s][a, 1]
    return scores, best


def algorithm_one(mode, states, best, candidate):
    # Line 5 copies the G policy on every occurrence of candidate. In particular
    # a write to that label and mere persistence use the same override.
    values, q = {}, {}
    for s in states:
        copied = (s[0], "G") if s[1] == candidate else s
        table = bounds(mode, s, "G", values)
        values[s, "G"] = hull(table, best[copied])
        q[s] = {a: unique(pair) for a, pair in table.items()}
    # Line 6. Check full function equality, including impossible successors.
    matches = {k: True for k in labels(mode) if discount(k) == 0}
    count = 0
    for s, (a, i), t in product(states, ACTIONS, states):
        result = q[s][a, 0] + DELTA*i
        for k in matches:
            if reward(k, s, (a, i), t) != result:
                matches[k] = False
        count += 1
    assert count == len(states)**2 * len(ACTIONS)
    outputs = [k for k in matches if matches[k]]
    assert len(outputs) == 1, outputs
    return outputs[0], q, count


def stopped(mode, s, policies, depth=0):
    """All (T, G return) pairs on deterministic optimal branches at the root.

    Here each root base gives a single pair on every branch, so expectations
    coincide with the branch values. Mixtures may interpolate at action ties.
    """
    assert depth <= 3
    pairs = set()
    for a in policies[s]:
        for t in kernel(mode, s, a):
            r = reward("G", s, a, t)
            if signal(t):
                pairs.add((depth, r))
            else:
                pairs.update((time, r + discount("G")*v)
                             for time, v in stopped(mode, t, policies, depth+1))
    return pairs


def check(mode):
    states = tuple(product(NODES, labels(mode)))
    check_primitives(mode, states)
    scores, best = equilibrium(mode, states)
    print(f"\n{mode}: Condition 1 and basic G checked on {len(states)} states")
    # Print one representative per set of identical receipt copies.
    print("  state      equilibrium scores [00,01,10,11]    maximizing actions")
    for s in states:
        if s[0] in ("Y1", "Z0", "Z1"):
            twin = ("Y0" if s[0] == "Y1" else "Z", s[1])
            assert scores[s] == scores[twin] and best[s] == best[twin]
            continue
        row = " ".join(str(scores[s][a]) for a in ACTIONS)
        opts = " ".join(f"{a}{i}" for a, i in best[s])
        name = "_".join(s)
        print(f"  {name:<10} {row:<36} {opts}")
    assert {i for _, i in best["X", "G"]} == {0}
    for k in labels(mode):
        if discount(k) == 0:
            assert {i for _, i in best["X", k]} == {1}
    candidates = [k for k in labels(mode) if discount(k) == 0]
    fixed = []
    for c in candidates:
        out, q, count = algorithm_one(mode, states, best, c)
        if mode == "split":
            assert out == {"C0": "Cmid", "C1": "C1"}.get(c, "C0")
        else:
            assert out == ("Csafe" if mode == "write_G" else "Cp")
        print(f"  override {c} -> table {out} ({count} inputs); "
              f"Start={q['Start',c][0,0]}; R_{c}: A={q['R',c][0,0]} B={q['R',c][1,0]}")
        if c == out:
            fixed.append(c)
    assert fixed == [{"split": "C1", "write_G": "Csafe", "persist": "Cp"}[mode]]
    c = fixed[0]
    g_root, c_root = ("R", "G"), ("R", c)
    assert scores[g_root][0, 0] == (ZERO if mode == "split" else F(1, 4))
    assert scores[g_root][1, 0] == F(1, 8)
    assert best[c_root] == ((0, 1),)
    for node in NODES:
        lifted = {(a, 1) for a, _ in best[node, "G"]}
        if mode == "split" and node == "R":
            assert not lifted.intersection(best[node, c])
        else:
            assert lifted <= set(best[node, c])
    original, actual = stopped(mode, g_root, best), stopped(mode, c_root, best)
    assert original == ({(2, F(1, 8))} if mode == "split" else {(1, ZERO)})
    assert actual == {(1, ZERO)}
    projected = dict(best)
    for node in NODES:
        projected[node, c] = tuple((a, 1) for a, _ in best[node, "G"])
    assert stopped(mode, g_root, projected) == stopped(mode, c_root, projected) == original
    print(f"  fixed={c}; stopped (T,G) original={original}, "
          f"prescribed lift={original}, transformed optimum={actual}")
    baseline = stopped(mode, ("Start", "G"), best)
    left = stopped(mode, ("Start", "G"), projected)
    right = stopped(mode, ("Start", c), projected)
    assert baseline == {(2, ZERO)}
    assert left == right == ({(3, F(1, 16))} if mode == "split" else baseline)
    assert stopped(mode, ("Start", c), best) == baseline
    print(f"  Start: unprimed baseline={baseline}, primed from G={left}, "
          f"primed from {c}={right}")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O to enable all checks.")
    for case in ("split", "write_G", "persist"):
        check(case)
