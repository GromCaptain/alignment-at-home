# SPDX-License-Identifier: Apache-2.0
"""Exact stopped-return extrema for a small finite shared-critic family.

Scores are affine in one common parameter vector. Time-expanded states are
numbered children first. Outcomes contain probability, original reward and
next state (None ends the sum, including the current reward). See envelope.md.
"""
from fractions import Fraction as F
from itertools import combinations
from math import comb


def exact(x):
    if type(x) not in (int, F):
        raise ValueError("use int or Fraction for exact inputs")
    return F(x)


def check(states, initial, box, gamma):
    d = len(box)
    if not states or len(states) != len(initial) or not 0 <= exact(gamma) < 1:
        raise ValueError("need states, a matching initial law, and 0 <= gamma < 1")
    if any(exact(p) < 0 for p in initial) or sum(initial) != 1:
        raise ValueError("invalid initial distribution")
    if any(exact(lo) > exact(hi) for lo, hi in box):
        raise ValueError("empty box")
    for i, actions in enumerate(states):
        if not actions:
            raise ValueError("state without actions")
        for coeff, outcomes in actions:
            if len(coeff) != d+1:
                raise ValueError("need intercept and one slope per dimension")
            for v in coeff:
                exact(v)
            if not outcomes or sum(p for p, r, j in outcomes) != 1:
                raise ValueError("outcome probabilities must sum to one")
            for p, r, j in outcomes:
                if exact(p) < 0 or (j is not None and (type(j) != int or not 0 <= j < i)):
                    raise ValueError("bad probability or successor index")
                exact(r)


def dot(u, v):
    return sum((a*b for a, b in zip(u, v, strict=True)), F(0))


def intersection(rows):
    """Solve n affine equalities with n unknowns. Skip dependent normals."""
    m = [[F(x) for x in row[1:]] + [-F(row[0])] for row in rows]
    n = len(m)
    for j in range(n):
        pivot = next((i for i in range(j, n) if m[i][j]), None)
        if pivot is None:
            return None
        m[j], m[pivot] = m[pivot], m[j]
        m[j] = [x/m[j][j] for x in m[j]]
        for i in range(n):
            if i != j and m[i][j]:
                m[i] = [a-m[i][j]*b for a, b in zip(m[i], m[j])]
    return tuple(row[-1] for row in m)


def vertices(states, box):
    d = len(box)
    planes = set()

    def add(row):
        scale = next((F(k) for k in row[1:] if k), None)
        if scale:
            planes.add(tuple(k/scale for k in row))

    for j, bounds in enumerate(box):
        for x in bounds:
            add((-x, *(int(k == j) for k in range(d))))
    for actions in states:
        for (u, _), (v, _) in combinations(actions, 2):
            add(tuple(a-b for a, b in zip(u, v, strict=True)))
    if comb(len(planes), d) > 250_000:
        raise ValueError("too many intersections for this small exact checker")
    checked = set()
    for active in combinations(sorted(planes), d):
        z = intersection(active)
        if z is not None and z not in checked and all(lo <= x <= hi for x, (lo, hi) in zip(z, box)):
            checked.add(z)
            yield z


def at(states, initial, z, gamma):
    lo, hi = [], []
    for actions in states:
        scores = [coeff[0] + dot(coeff[1:], z) for coeff, _ in actions]
        best = max(scores)
        allowed = [out for s, (_, out) in zip(scores, actions) if s == best]

        def ev(out, tail):
            return sum(p*(r + (0 if j is None else gamma*tail[j])) for p, r, j in out)

        lo.append(min(ev(out, lo) for out in allowed))
        hi.append(max(ev(out, hi) for out in allowed))
    return dot(initial, lo), dot(initial, hi)


def envelope(states, initial, box, gamma):
    """Return sharp lower and upper extrema, allowing all greedy tie choices."""
    # Validation, vertex search and policy evaluation all reuse the input.
    states = tuple(tuple((tuple(c), tuple(tuple(row) for row in outcomes))
                         for c, outcomes in actions) for actions in states)
    initial = tuple(initial)
    box = tuple(tuple(bounds) for bounds in box)
    check(states, initial, box, gamma)
    values = [at(states, initial, z, gamma) for z in vertices(states, box)]
    return min(l for l, h in values), max(h for l, h in values)


def example(compensate):
    # Each branch sends its first designated signal on the chosen action.
    # After rejection a forced payoff on a bad branch is either 0 or 1/2.
    # A single shared continuation error x applies to one branch of each type.
    states = []
    gamma = F(1, 2)
    for typ in (0, 1):
        actions = []
        for bad in (0, 1):
            now = F(1-bad, 4)
            later = F(bad, 2) if compensate else F(0)
            slope = gamma if bad == typ else F(0)
            actions.append(((now + gamma*later, slope), ((F(1), now, None),)))
        states.append(actions)
    return states, (gamma, gamma), ((-F(3, 4), F(3, 4)),), gamma


if __name__ == "__main__":
    for compensate in (False, True):
        states, init, box, gamma = example(compensate)
        lower, upper = envelope(states, init, box, gamma)
        print("compensated =", compensate)
        for z in sorted(vertices(states, box)):
            print("  x =", str(z[0]), "  stopped extrema =", *(str(k) for k in at(states, init, z, gamma)))
        print("  overall =", str(lower), str(upper))
        assert (lower, upper) == (F(0) if compensate else F(1, 8), F(1, 4))
