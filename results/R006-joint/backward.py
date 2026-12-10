"""All minimal starts for a coverability query, with witnesses.
Python 3.10+ standard library. SPDX-License-Identifier: Apache-2.0
"""
from itertools import product
from pathlib import Path
from random import Random
import json
import runpy
import sys


def vector(xs, n):
    xs = tuple(xs)
    if len(xs) != n or any(type(x) is not int or x < 0 for x in xs):
        raise ValueError("use equal-length vectors of nonnegative integers")
    return xs


def le(x, y):
    return all(a <= b for a, b in zip(x, y, strict=True))


def minimum(items):
    keep = []
    for x in sorted(set(items), key=lambda v: (sum(v), v)):
        if not any(le(y, x) for y in keep):
            keep.append(x)
    return keep


def pred(rule, goal):
    a, b = rule
    return tuple(i + max(0, k-j) for i, j, k in zip(a, b, goal, strict=True))


def fire(rule, x):
    a, b = rule
    if not le(a, x):
        raise ValueError("disabled")
    return tuple(k-i+j for i, j, k in zip(a, b, x, strict=True))


def solve(rules, target):
    n = len(target)
    target = vector(target, n)
    rules = [(vector(a, n), vector(b, n)) for a, b in rules]
    frontier = active = [target]
    reason = {target: None}
    while frontier:
        added = {}
        for x in frontier:
            for i, rule in enumerate(rules):
                y = pred(rule, x)
                if y not in reason:
                    added.setdefault(y, (i, x))
        active = minimum(active + list(added))
        frontier = [x for x in active if x in added]
        reason.update((x, added[x]) for x in frontier)
    out = []
    for x in active:
        path = []
        y = x
        while reason[y] is not None:
            i, y = reason[y]
            path.append(i)
        out.append([list(x), path])
    return out


def verify(result, rules, target):
    """Concrete replay plus closure, without repeating fixed-point search."""
    if not __debug__:
        raise RuntimeError("verification requires assertions")
    n = len(target)
    target = vector(target, n)
    rules = [(vector(a, n), vector(b, n)) for a, b in rules]
    starts = []
    for raw, path in result:
        x = vector(raw, n)
        assert not any(le(x, y) or le(y, x) for y in starts)
        starts.append(x)
        for i in path:
            assert type(i) is int and 0 <= i < len(rules)
            x = fire(rules[i], x)
        assert le(target, x)
    assert any(le(x, target) for x in starts)
    for x in starts:
        for rule in rules:
            y = pred(rule, x)
            assert any(le(z, y) for z in starts)


def basis(rules, target):
    return [tuple(x) for x, _ in solve(rules, target)]


def supports(rules, target, initial, labels):
    """Minimal sets of purchased-capable labels a violating path needs.
    labels[i] is None (fixed) or a zero-based nonnegative integer label.
    Several rules may share one trusted check.
    """
    rules, labels = list(rules), list(labels)
    if len(labels) != len(rules) or any(
            x is not None and (type(x) is not int or x < 0) for x in labels):
        raise ValueError("one optional label per rule")
    initial = vector(initial, len(target))
    names = sorted(set(labels)-{None})
    extended = []
    for (a, b), label in zip(rules, labels):
        guard = tuple(int(label == x) for x in names)
        extended.append((tuple(a)+guard, tuple(b)+guard))
    end = tuple(target)+(0,)*len(names)
    proof = solve(extended, end)
    verify(proof, extended, end)
    requirements = [tuple(x[len(target):]) for x, _ in proof if le(x[:len(target)], initial)]
    return [tuple(i for i, yes in zip(names, mask) if yes) for mask in minimum(requirements)]


def cheapest(family, costs):
    """Minimum price hitting set. None means impossible."""
    family = [tuple(edge) for edge in family]
    cache = {frozenset(): (0, ())}
    def visit(rest):
        if rest not in cache:
            edge = min(rest, key=lambda x: (len(x), sorted(x)))
            choices = []
            for i in sorted(edge):
                cost, ids = visit(frozenset(s for s in rest if i not in s))
                choices.append((cost+costs[i], tuple(sorted((*ids, i)))))
            cache[rest] = min(choices)
        return cache[rest]
    if any(not edge for edge in family):
        return None
    if any(type(costs[i]) is not int or costs[i] <= 0 for edge in family for i in edge):
        raise ValueError("positive integer costs required")
    return visit(frozenset(map(frozenset, family)))


def phase(before, after, dim=None):
    """Append open, closed and cumulative score coordinates, in that order.
    before pairs have no counted effects. after triples include the reward.
    Pass dim explicitly if both lists are empty.
    """
    before, after = list(before), list(after)
    if dim is None and (before or after):
        dim = len((before or after)[0][0])
    if type(dim) is not int or dim < 0:
        raise ValueError("specify a nonnegative dimension")
    zero = (0,)*dim
    return ([(vector(a,dim)+(1,0,0), vector(b,dim)+(1,0,0)) for a,b in before] +
            [(vector(a,dim)+(0,1,0), vector(b,dim)+(0,1)+vector([w],1)) for a,b,w in after] +
            [(zero+(1,0,0), zero+(0,1,0))])


def tests():
    assert phase(iter([([0],[1])]), iter([])) == phase([([0],[1])], [])
    assert len(phase([], [], dim=2)) == 1
    assert cheapest(iter([(0,1)]), [1,2]) == (1,(0,))
    cover = runpy.run_path(str(Path(__file__).with_name("cover.py")))
    rng = Random(60619)
    vec = lambda: tuple(rng.randrange(2) for _ in range(2))
    comparisons = 0
    for _ in range(100):
        before = [(vec(), vec()) for _ in range(2)]
        after = [(vec(), vec(), rng.randrange(3)) for _ in range(3)]
        rules = phase(before, after)
        target = (0,0,0,0,rng.randrange(1,4))
        proof = solve(rules, target)
        verify(proof, rules, target)
        for stock in product(range(2), repeat=2):
            initial = stock+(1,0,0)
            cert = cover["solve"](initial, rules, 4)
            cover["verify"](cert, initial, rules, 4)
            assert any(le(x, initial) for x, _ in proof) == (
                cert["value"] is None or cert["value"] >= target[-1])
            comparisons += 1
        labels = [None, None, 0, 1, rng.choice([None, 0, 2]), None]
        family = supports(rules, target, initial, labels)
        valid = []
        costs = [2,3,4]
        for bits in product(range(2), repeat=3):
            bought = {i for i, bit in enumerate(bits) if bit}
            kept = [rule for i, rule in zip(labels, rules) if i not in bought]
            bad = any(le(x, initial) for x in basis(kept, target))
            assert bad == any(not bought.intersection(edge) for edge in family)
            if not bad:
                valid.append((sum(costs[i] for i in bought), tuple(sorted(bought))))
        assert cheapest(family, costs) == min(valid, default=None)
    print("forward comparisons", comparisons, "purchase subsets", 800)
    # Both siblings and an independent ticket are needed for one joint release.
    rules = phase([((1,0,0,0),(0,1,1,0))], [((0,1,1,1),(0,0,0,0),1)])
    end = (0,)*6+(1,)
    initial = (1,0,0,1,1,0,0)
    proof = solve(rules, end)
    verify(proof, rules, end)
    assert any(tuple(x)==initial for x,_ in proof)
    for damage in [[], proof[1:], proof+proof, [[x, []] for x,_ in proof]]:
        try:
            verify(damage, rules, end)
        except (AssertionError, ValueError):
            continue
        raise AssertionError("corrupt certificate accepted")
    print("joint release minima", len(proof), "corruption controls passed")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O")
    if sys.argv[1:] == ["--test"]:
        tests()
    else:
        data = json.load(sys.stdin)
        if "result" in data:
            verify(data.pop("result"), **data)
            print("certificate accepted")
        else:
            answer = solve(**data)
            verify(answer, **data)
            print(json.dumps(answer))
