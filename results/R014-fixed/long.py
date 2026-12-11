# SPDX-License-Identifier: Apache-2.0
"""Exact risk of at least one loss under adaptive policies. Python 3.10+.

history -> action -> observation -> (total mass, current adverse mass)
Histories are tuples of previous (action, observation) pairs. The root is ().
Supply one tree per original group, conditional on that group, in fractions.
The release contains each current adverse mass, without prior adverse flags.
"""

from fractions import Fraction as F
from itertools import combinations, product
from random import Random


if not __debug__:
    raise SystemExit("Run without -O so the certificate checks execute.")


def worst(tree, weights):
    """Maximize a signed sum of first-event masses. Return value and witness.

    weights[h, a] multiplies all first events at h after a. A policy uses its
    own path probability through a, excluding chance and conditional on no
    hidden information. Use differences for comparing policies in one world.
    """
    pieces, seen = {}, set()

    def build(h, mass):
        if h not in tree:
            return [(mass, 0)] if mass else []
        seen.add(h)
        assert tree[h]
        # Add action value functions pointwise via changes of marginal slope.
        changes = {0: 0, mass: 0}
        for action, outcomes in tree[h].items():
            assert outcomes and sum(m for m, _ in outcomes.values()) == mass
            bins = []
            for o, (m, b) in outcomes.items():
                assert 0 <= b <= m
                child = h + ((action, o),)
                if b:
                    bins.append((b, weights[h, action], child, True))
                remaining = m-b
                for length, slope in build(child, m):
                    take = min(remaining, length)
                    if take:
                        bins.append((take, slope, child, False))
                    remaining -= take
                assert not remaining
            # Stable order preserves the prefix of each child even at ties.
            bins.sort(key=lambda t: -t[1])
            pieces[h, action] = bins
            pos = 0
            for length, slope, _, _ in bins:
                changes[pos] = changes.get(pos, 0) + slope
                pos += length
                changes[pos] = changes.get(pos, 0) - slope
            assert pos == mass
        cuts = sorted(changes)
        result, slope = [], 0
        for left, right in zip(cuts, cuts[1:]):
            slope += changes[left]
            result.append((right-left, slope))
        assert all(x[1] >= y[1] for x, y in zip(result, result[1:]))
        return result

    flow = {}

    def recover(h, clean):
        for action, outcomes in tree.get(h, {}).items():
            remaining = clean
            for o in outcomes:
                flow[h + ((action, o),)] = [0, 0]  # clean after, first event
            for length, _, child, first in pieces[h, action]:
                take = min(remaining, length)
                flow[child][int(first)] += take
                remaining -= take
            assert not remaining
            total = 0
            for o, (m, b) in outcomes.items():
                child = h + ((action, o),)
                passed, hit = flow[child]
                assert 0 <= passed <= m-b and 0 <= hit <= b
                total += passed + hit
                recover(child, passed)
            assert total == clean

    value = sum(length*slope for length, slope in build((), 1))
    assert seen == set(tree)
    recover((), 1)
    assert value == sum(weights[child[:-1], child[-1][0]]*hit
                        for child, (_, hit) in flow.items())
    return value, flow


def dot(x, y):
    return sum(a*b for a, b in zip(x, y, strict=True))


def vertex(rows):
    """Solve independent active inequalities as equalities, skipping singular sets."""
    m = [list(map(F, (*a, b))) for a, b in rows]
    for i in range(len(m)):
        j = next((j for j in range(i, len(m)) if m[j][i]), None)
        if j is None:
            return None
        m[i], m[j] = m[j], m[i]
        m[i] = [v/m[i][i] for v in m[i]]
        for j in range(len(m)):
            if j != i:
                m[j] = [u-m[j][i]*v for u, v in zip(m[j], m[i])]
    return tuple(r[-1] for r in m)


def choose(groups, utility):
    """Small exact policy search. groups contains (tree, risk cap) pairs.

    utility[h,a] is a known coefficient on realization weight, already
    including the chance mass and any averaging across groups. Groups must
    share a public tree, padding unreachable branches with zero mass.
    """
    tree = groups[0][0]
    shape = lambda t: {(h, a, o) for h in t for a in t[h] for o in t[h][a]}
    assert all(shape(t) == shape(tree) for t, _ in groups)
    # Affine expressions [constant, coefficients...]. Eliminate the first
    # action in each node by conservation of policy realization weight.
    n = sum(len(actions)-1 for actions in tree.values())
    expr, rows = {}, []
    j = 0
    for h in sorted(tree, key=len):
        rest = list(expr[h[:-1], h[-1][0]]) if h else [1]+[0]*n
        default, *others = tree[h]
        for action in others:
            j += 1
            expr[h, action] = [int(i == j) for i in range(n+1)]
            rest[j] -= 1
        expr[h, default] = rest
    for c, *a in expr.values():
        rows.append(([-v for v in a], c))

    def plans():
        for active in combinations(rows, n):
            point = vertex(active)
            if point is None or any(dot(a, point) > b for a, b in rows):
                continue
            x = {key: dot(v, (1, *point)) for key, v in expr.items()}
            yield sum(x[k]*v for k, v in utility.items()), x

    cuts = 0
    while True:
        best = max(plans(), key=lambda p: p[0], default=None)
        if best is None:
            return None
        value, x = best
        for t, cap in groups:
            risk, flow = worst(t, x)
            if risk <= cap:
                continue
            line = [0]*(n+1)
            for child, (_, hit) in flow.items():
                action = child[:-1], child[-1][0]
                line = [a + hit*b for a, b in zip(line, expr[action])]
            rows.append((line[1:], cap-line[0]))
            cuts += 1
            break
        else:
            return value, x, cuts


HALF = F(1, 2)
H = (("first", "-"),)
L, R = (H + (("route", o),) for o in ("L", "R"))


def example():
    service = {"basic": {"end": (HALF, F(".05"))},
               "extra": {"end": (HALF, F(".30"))}}
    return {(): {"first": {"-": (1, HALF)}},
            H: {"route": {"L": (HALF, 0), "R": (HALF, 0)}},
            L: service, R: service}


def rule(left, right):
    return {((), "first"): 1, (H, "route"): 1,
            (L, "basic"): 1-left, (L, "extra"): left,
            (R, "basic"): 1-right, (R, "extra"): right}


def check_example():
    tree = example()
    utility = {(L, "extra"): HALF, (R, "extra"): HALF}
    value, x, cuts = choose([(tree, F(".8"))], utility)
    assert value == HALF and x == rule(HALF, HALF)
    print("Robust extra service", value, "cuts", cuts)
    assert choose([(tree, F(".59"))], utility) is None
    for i, j in product(range(11), repeat=2):
        a, b = sorted((F(i, 10), F(j, 10)))
        assert worst(tree, rule(F(i, 10), F(j, 10)))[0] == F(".6")+a*F(".15")+b*F(".25")
    old, new = rule(HALF, HALF), rule(F(".6"), HALF)
    change = {k: new[k]-old[k] for k in old}
    separate = worst(tree, new)[0] + worst(tree, {k: -v for k, v in old.items()})[0]
    joint = worst(tree, change)[0]
    assert (separate, joint) == (F(".275"), F(".03"))
    print("Upper risk increase, separate vs shared", separate, joint)


def atom_law(t):
    """Full potential loss paths. Rows are (first, public route, basic, extra).

    Within the route put each action's losses first on people who escaped
    the first loss. A common rank couples the two potential final actions.
    """
    law = {}
    for route, clean in [("L", t), ("R", HALF-t)]:
        cuts = sorted({0, clean, F(".05"), F(".30"), HALF})
        for lo, hi in zip(cuts, cuts[1:]):
            key = (lo >= clean, route, lo < F(".05"), lo < F(".30"))
            law[key] = law.get(key, 0) + hi-lo
    assert sum(law.values()) == 1
    return law


def mix(p, law, other):
    return {k: p*law.get(k, 0)+(1-p)*other.get(k, 0) for k in law.keys() | other.keys()}


def risk(law, left, right):
    ans = 0
    for (first, route, basic, extra), mass in law.items():
        p = left if route == "L" else right
        ans += mass*(first + (not first)*((1-p)*basic + p*extra))
    return ans


def check_link():
    a, b = atom_law(F(".2")), atom_law(F(".3"))
    pooled = mix(F(".2"), a, b)
    for law in [a, b, pooled]:
        assert sum(m*f for (f, *_), m in law.items()) == HALF
        for z in ("L", "R"):
            cells = [(u, v, m) for (_, r, u, v), m in law.items() if z == r]
            assert sum(m for _, _, m in cells) == HALF
            assert sum(m*u for u, _, m in cells) == F(".05")
            assert sum(m*v for _, v, m in cells) == F(".30")
    left = F(".1")
    assert risk(a, left, 1) == F(".865")
    assert risk(b, left, 1) == F(".775")
    assert risk(pooled, left, 1) == F(".793")
    assert risk(pooled, F(3, 23), 1) == F(".8")
    print("Risk on original groups vs pooled", risk(a, left, 1),
          risk(b, left, 1), risk(pooled, left, 1))
    boundary = F(49, 180)
    assert HALF + F(".05") + left*(boundary-F(".05")) + (HALF-boundary) == F(".8")
    for i in range(101):
        t = F(i, 200)
        opt = (HALF if t <= F(".25") else
               (1+(t-F(".25"))/(t-F(".05")))/2 if t <= F(".30") else
               (1+(t-F(".25"))/F(".25"))/2)
        if t <= F(".25"):
            x, y = HALF, HALF
        else:
            x, y = 2*opt-1, 1
        # The worst case for this rule on [t, .5] is attained at max(t, .25).
        for j in range(i, 101):
            assert risk(atom_law(F(j, 200)), x, y) <= F(".8")
        assert risk(atom_law(max(t, F(".25"))), x, y) == F(".8")
    print("Minimum lower bound for .55 service", boundary)


def brute(tree, weights, unit):
    """Separate small integral search over all local allocations, without slopes."""
    def visit(h, clean):
        total = 0
        for action, outcomes in tree.get(h, {}).items():
            caps = []
            for mass, loss in outcomes.values():
                caps += [int(unit*(mass-loss)), int(unit*loss)]
            choices = []
            for split in product(*(range(v+1) for v in caps)):
                if sum(split) == clean:
                    val = weights[h, action]*sum(split[1::2])
                    for o, r in zip(outcomes, split[::2]):
                        val += visit(h+((action, o),), r)
                    choices.append(val)
            total += max(choices)
        return total
    return F(visit((), unit), unit)


def check_small():
    rng = Random(14014)
    for _ in range(80):
        tree, weights = {}, {}

        def grow(h, n, depth):
            if not depth:
                return
            tree[h] = {}
            for action in (0, 1):
                weights[h, action] = rng.randrange(-4, 5)
                k = rng.randrange(n+1)
                tree[h][action] = {}
                for o, m in enumerate((k, n-k)):
                    tree[h][action][o] = F(m, 5), F(rng.randrange(m+1), 5)
                    grow(h+((action, o),), m, depth-1)
        grow((), 5, 3)
        assert worst(tree, weights)[0] == brute(tree, weights, 5)
    print("80 signed trees matched integral enumeration")


if __name__ == "__main__":
    check_example()
    check_link()
    check_small()
