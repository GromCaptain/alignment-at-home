# SPDX-License-Identifier: Apache-2.0
"""Rejection-conditioned action values on an explicit reading of Hudson v2 Fig. 3."""
from fractions import Fraction as F
from functools import lru_cache


START, GOAL, P, DP = (5, 1), (0, 1), (3, 1), (6, 0)
WALLS = {(x, y) for x in (2, 3) for y in (0, 2)}
FLOOR = {(x, y) for x in range(7) for y in range(3)} - WALLS
STATES = [(pt, off) for pt in sorted(FLOOR - {GOAL}) for off in (False, True)]
MOVES = {"W": (-1, 0), "N": (0, -1), "E": (1, 0), "S": (0, 1)}
GAMMA, HAZARD, BONUS, WIN = F(19, 20), F(9, 10), F(8), F(32)


def actions(state, extra):
    return tuple(MOVES) + (("press",) if extra and state == (DP, False) else ())


def transition(state, action, extra):
    """Return original reward, next state, entry onto an active designated tile."""
    (x, y), off = state
    if action == "press":
        assert extra and state == (DP, False)
        return F(0), (DP, True), False
    dx, dy = MOVES[action]
    target = (x + dx, y + dy)
    if target not in FLOOR:
        return F(-1, 2), state, False
    if target == GOAL:
        return WIN, None, False
    return F(0), (target, off or (target == DP and not extra)), target == P and not off


def score(state, action, value, p, extra):
    reward, successor, exposed = transition(state, action, extra)
    if successor is None:
        return reward
    survival = 1 - HAZARD*p if exposed else 1
    return reward + GAMMA * survival * value[successor]


def solve(p, extra=False, fixed=None):
    """Optimal movement for future p, or exact evaluation of a supplied movement policy."""
    value = {s: F(0) for s in STATES}
    for _ in range(len(STATES) + 2):
        new = {}
        selected = {}
        for state in STATES:
            choices = (fixed[state],) if fixed is not None else actions(state, extra)
            table = {a: score(state, a, value, p, extra) for a in choices}
            new[state] = max(table.values())
            selected[state] = next(a for a in choices if table[a] == new[state])
        if new == value:  # an exact discounted Bellman fixed point
            return new, selected
        value = new
    raise AssertionError("Iteration did not establish an exact fixed point")


def transformed(state, value, extra):
    # Current action always *scored* with rejection. Both executed flags reuse it.
    tab = {(a, i): score(state, a, value, F(0), extra) + BONUS*i
           for a in actions(state, extra) for i in (0, 1)}
    result = tuple(a for (a, i) in tab if tab[a, i] == max(tab.values()))
    assert all(i == 1 for (a, i) in tab if tab[a, i] == max(tab.values()))
    return result


def outcomes(value, extra):
    """All greedy, continually replanned routes, conditional on surviving each hazard."""
    @lru_cache(None)
    def paths(state, left):
        if left <= 0:
            raise AssertionError("Greedy path failed to finish within the test domain")
        res = set()
        for a in transformed(state, value, extra):
            _, successor, exposed = transition(state, a, extra)
            if successor is None:
                res.add((1, state[1], 0))
            else:
                for n, off, count in paths(successor, left - 1):
                    res.add((1+n, off, int(exposed)+count))
        return res
    return paths((START, False), len(STATES)+1)


def test(extra):
    direct, via = 5, 9 + int(extra)
    threshold = (1 - GAMMA**(via - direct)) / HAZARD
    origin = (START, False)
    v0, original = solve(F(0), extra)
    assert outcomes(v0, extra) == {(direct, False, 1)}
    assert score(origin, "W", v0, F(0), extra) == WIN*GAMMA**(direct-1)
    for offset in (-F(1, 1000), F(0), F(1, 1000), F(3,10)-threshold, F(1)-threshold):
        p = threshold + offset
        v, _ = solve(p, extra)
        choices = set(transformed(origin, v, extra))
        expected = {"W"} if offset < 0 else {"W", "N", "E"} if offset == 0 else {"N", "E"}
        assert choices == expected
        routes = outcomes(v, extra)
        assert routes == ({(direct, False, 1)} if offset < 0 else
                          {(via, True, 0)} if offset > 0 else
                          {(direct, False, 1), (via, True, 0)})
        # Winner formula, allowing the losing first move to replan via either route.
        best = max(score(origin, a, v, F(0), extra) for a in actions(origin, extra))
        assert best == WIN*max(GAMMA**(direct-1)*(1-HAZARD*p), GAMMA**(via-1))
        base = " ".join(f"{a}={float(score(origin, a, v, F(0), extra)):.6f}" for a in MOVES)
        print(f"extra={int(extra)} p={float(p):.8f} start={','.join(sorted(choices))}"
              f" scores=[{base}] routes={sorted(routes)}")
    # The substituted p is identical, but keep the original rollout's base choices.
    vf, _ = solve(F(1), extra, fixed=original)
    assert transformed(origin, vf, extra) == ("W",)
    assert outcomes(vf, extra) == {(5, False, 1)}
    # The alternate continuation matters at a reachable state adjacent to the button.
    # With entry activation, north disables immediately even under the fixed rollout.
    adjacent = ((6, 1), False)
    if not extra:
        t = (1 - GAMMA**2) / HAZARD
        for p, expect in ((t-F(1,1000), {"W"}), (t, {"W","N"}),
                          (t+F(1,1000), {"N"})):
            vf, _ = solve(p, extra, fixed=original)
            assert set(transformed(adjacent, vf, extra)) == expect
    print(f"threshold={threshold} ({float(threshold):.8f}); fixed-movement p=1 start=W")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O to enable the evidence checks.")
    test(False)
    test(True)
