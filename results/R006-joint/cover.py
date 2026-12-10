"""Ordinary multiset rules with a monotone score coordinate. Python 3.10+.
None denotes omega in a box and an unbounded optimum in the result.
SPDX-License-Identifier: Apache-2.0
"""
from collections import deque
from copy import deepcopy
from itertools import combinations_with_replacement, product
import json
import sys


def natural(x):
    return type(x) is int and x >= 0


def validate(initial, rules, score):
    if not isinstance(rules, (list, tuple)):
        raise ValueError("use a reusable list or tuple of rules")
    if not natural(score) or score >= len(initial) or not all(map(natural, initial)):
        raise ValueError("use nonnegative counts and a valid zero-based score index")
    for pair in rules:
        if len(pair) != 2 or any(len(row) != len(initial) or not all(map(natural, row))
                                for row in pair):
            raise ValueError("expected two vectors of nonnegative integer counts per rule")
        if pair[1][score] < pair[0][score]:
            raise ValueError("score must be nondecreasing")


def below(a, b):
    return all(y is None or (x is not None and x <= y) for x, y in zip(a, b))


def fire(mark, take, give):
    if not below(take, mark):
        return None
    return tuple(None if x is None else x-c+p for x, c, p in zip(mark, take, give))


def accelerate(raw, parent, nodes):
    """Only accelerate against ancestors with *the same* unbounded coordinates."""
    i = parent
    while i is not None:
        old, previous, _, _ = nodes[i]
        if any((x is None) != (y is None) for x, y in zip(old, raw)):
            break
        if old != raw and below(old, raw):
            return tuple(y if x == y else None for x, y in zip(old, raw)), i
        i = previous
    return raw, None


def family(index, nodes, rules):
    """Compile a path into [word, a, b] blocks repeated a*n+b times, n>=1.

    Walk backward needing parameter A*n+B at the current node. On an ordinary
    step request extra reserves for consumption. For a pump jump to its base,
    requesting enough reserves there to support all repetitions.
    """
    a, b = 1, 0
    blocks = []
    while nodes[index][1] is not None:
        _, parent, rule, base = nodes[index]
        if base is None:
            blocks.append([[rule], 0, 1])
            b += max(rules[rule][0])
            index = parent
        else:
            word = []
            while index != base:
                _, index, rule, _ = nodes[index]
                word.append(rule)
            word.reverse()
            blocks.append([word, a, b])
            factor = 1 + sum(max(rules[j][0]) for j in word)
            a, b = factor*a, factor*b
    return blocks[::-1]


def solve(initial, rules, score):
    validate(initial, rules, score)
    # Node = box, parent index, incoming rule index, pump ancestor or None.
    nodes = [(tuple(initial), None, None, None)]
    maximal = {0}
    pending = deque([0])
    while pending:
        i = pending.popleft()
        if i not in maximal:
            continue
        for rule, (take, give) in enumerate(rules):
            raw = fire(nodes[i][0], take, give)
            if raw is None:
                continue
            new, base = accelerate(raw, i, nodes)
            if any(below(new, nodes[j][0]) for j in maximal):
                continue
            maximal = {j for j in maximal if not below(nodes[j][0], new)}
            maximal.add(len(nodes))
            pending.append(len(nodes))
            nodes.append((new, i, rule, base))
    boxes = [list(nodes[i][0]) for i in sorted(maximal)]
    levels = [box[score] for box in boxes]
    return dict(value=None if None in levels else max(levels), boxes=boxes,
                families=[family(i, nodes, rules) for i in sorted(maximal)])


def check_family(initial, rules, box, blocks):
    """Check all n>=1 simultaneously by first value and slope, per coordinate."""
    start = list(initial)  # value at n=1
    slope = [0]*len(initial)
    for word, a, b in blocks:
        assert word and natural(a) and natural(b) and a+b >= 1
        delta = [0]*len(initial)
        need = [0]*len(initial)
        for i in word:
            assert natural(i) and i < len(rules)
            take, give = rules[i]
            for j in range(len(initial)):
                need[j] = max(need[j], take[j]-delta[j])
                delta[j] += give[j]-take[j]
        for j, change in enumerate(delta):
            loss = max(0, -change)
            assert start[j] >= need[j] + (a+b-1)*loss and slope[j] >= a*loss
            start[j] += (a+b)*change
            slope[j] += a*change
    for i, x in enumerate(box):
        assert start[i] >= (1 if x is None else x)
        assert slope[i] >= (1 if x is None else 0)


def verify(result, initial, rules, score):
    """Check upper closure and matching lower families without constructing a tree.

    Raise on invalid input or proof. Use ordinary Python, without -O.
    """
    if not __debug__:
        raise RuntimeError("verification requires assertions")
    validate(initial, rules, score)
    boxes, traces = result["boxes"], result["families"]
    assert len(boxes) == len(traces)
    for box in boxes:
        assert len(box) == len(initial) and all(x is None or natural(x) for x in box)

    def covered(mark):
        return any(all(y is None or (x is not None and x <= y) for x, y in zip(mark, box))
                   for box in boxes)

    assert covered(initial)
    for box, trace in zip(boxes, traces):
        for take, give in rules:
            if all(x is None or x >= c for x, c in zip(box, take)):
                successor = [None if x is None else x+g-c for x, c, g in zip(box, take, give)]
                assert covered(successor)
        check_family(initial, rules, box, trace)
    value = result["value"]
    assert value is None or natural(value)
    if any(box[score] is None for box in boxes):
        assert value is None
    else:
        assert value == max(box[score] for box in boxes)


def checked(initial, rules, score):
    result = solve(initial, rules, score)
    verify(result, initial, rules, score)
    return result


def bounded_tests():
    # Independent state search. Total count cannot increase in this class.
    # Include score guards, empty inputs, self-loops and competing rules.
    marks = [x for x in product(range(3), repeat=3) if sum(x) <= 2]
    choices = [(x, y) for x in marks for y in marks if sum(y) <= sum(x) and y[2] >= x[2]]
    cases = 0
    for rules in combinations_with_replacement(choices, 2):
        for root in marks:
            reached, todo = {root}, [root]
            while todo:
                x = todo.pop()
                for take, give in rules:
                    rem = [x[i]-take[i] for i in range(3)]
                    if min(rem) >= 0:
                        y = tuple(rem[i]+give[i] for i in range(3))
                        if y not in reached:
                            reached.add(y)
                            todo.append(y)
            maximal = {x for x in reached if not any(
                x != y and min(y[i]-x[i] for i in range(3)) >= 0 for y in reached)}
            result = checked(root, rules, 2)
            assert set(map(tuple, result["boxes"])) == maximal
            assert result["value"] == max(x[2] for x in reached)
            cases += 1
    print("bounded direct comparisons", cases)


def stages(d):
    """d irreversible phases. First mint stock, then convert it, finally score."""
    assert d >= 2

    def row(*places):
        return tuple(places.count(i) for i in range(2*d))

    rules = [(row(i), row(i+1)) for i in range(d-1)]
    rules.append((row(0), row(0, d)))
    for i in range(1, d):
        rules.append((row(i, d+i-1), row(i, d+i)))
    return row(0), rules, 2*d-1


def expand(initial, rules, trace, n):
    """Literal replay for selected small parameters only."""
    mark = list(initial)
    for word, a, b in trace:
        for _ in range(a*n+b):
            for i in word:
                take, give = rules[i]
                for j, c in enumerate(take):
                    mark[j] -= c
                    assert mark[j] >= 0
                    mark[j] += give[j]
    return mark


def reject(obj, args):
    try:
        verify(obj, *args)
    except (AssertionError, KeyError, TypeError, IndexError, ValueError):
        return
    raise AssertionError("incorrect certificate accepted")


def controls():
    try:
        solve([0], iter([([0], [1])]), 0)
    except ValueError:
        pass
    else:
        raise AssertionError("one-shot rules accepted")
    # Initial choice of two incompatible producers. Each stock is individually
    # unbounded. Only one can be present in a run, so a joint payout is impossible.
    start = (1, 0, 0, 0, 0, 0)  # root, left mode, right mode, x, y, score
    rules = [(start, (0, 1, 0, 0, 0, 0)), (start, (0, 0, 1, 0, 0, 0)),
             ((0, 1, 0, 0, 0, 0), (0, 1, 0, 1, 0, 0)),
             ((0, 0, 1, 0, 0, 0), (0, 0, 1, 0, 1, 0)),
             ((0, 0, 0, 1, 1, 0), (0, 0, 0, 0, 0, 1))]
    result = checked(start, rules, 5)
    assert result["value"] == 0 and len(result["boxes"]) == 3
    assert all(any(box[i] is None for box in result["boxes"]) for i in (3, 4))
    print("exclusive producers", result["boxes"])
    rules[0] = start, (0, 1, 1, 0, 0, 0)  # both modes can now meet
    assert checked(start, rules, 5)["value"] is None

    # Unlimited work, but each payout also consumes a nonrenewable coupon.
    args = ((0, 4, 0), [((0, 0, 0), (1, 0, 0)), ((2, 1, 0), (0, 0, 1))], 2)
    result = checked(*args)
    assert result["value"] == 4
    assert set(map(tuple, result["boxes"])) == {(None, 4-j, j) for j in range(5)}
    print("coupon maximum and boxes", result["value"], len(result["boxes"]))
    bad = deepcopy(result)
    bad["value"] = None
    reject(bad, args)
    bad = deepcopy(result)
    j = bad["boxes"].index([None, 0, 4])
    bad["boxes"].pop(j)
    bad["families"].pop(j)
    bad["value"] = 3
    reject(bad, args)  # all remaining families true but upper closure fails

    for d in (2, 3, 8):
        args = stages(d)
        result = checked(*args)
        assert result["value"] is None
        trace = result["families"][next(i for i, x in enumerate(result["boxes"]) if x[-1] is None)]
        assert sum(a > 0 for _, a, _ in trace) == d
        for n in (1, 2, 5):
            for box, blocks in zip(result["boxes"], result["families"]):
                mark = expand(args[0], args[1], blocks, n)
                assert all(x >= (n if y is None else y) for x, y in zip(mark, box))
        print("phases, boxes, growing blocks", d, len(result["boxes"]), d)

    args = stages(2)
    result = checked(*args)
    j = next(i for i, x in enumerate(result["boxes"]) if x[-1] is None)
    bad = deepcopy(result)
    for block in bad["families"][j]:
        # Freeze the first growth count at its value for n=1. The first
        # instantiation still works, but larger conversions exhaust stock.
        if block[1]:
            block[1], block[2] = 0, block[1]+block[2]
            break
    assert expand(args[0], args[1], bad["families"][j], 1)[-1] >= 1
    reject(bad, args)

    # A net-positive loop needs an initial seed. Net change alone is insufficient.
    args = ((0, 0), [((1, 0), (1, 1))], 1)
    assert checked(*args)["value"] == 0
    reject(dict(value=None, boxes=[[0, None]], families=[[[[0], 1, 0]]]), args)
    assert checked((3,), [], 0)["value"] == 3
    assert checked((0,), [((0,), (2,))], 0)["value"] is None
    print("adversarial controls passed")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O")
    if sys.argv[1:] == ["--test"]:
        bounded_tests()
        controls()
    elif not sys.argv[1:]:
        data = json.load(sys.stdin)
        if "result" in data:
            verify(data.pop("result"), **data)
            print("cover certificate accepted")
        else:
            result = solve(**data)
            verify(result, **data)
            print(json.dumps(result))
    else:
        raise SystemExit("Use --test or pass a JSON object on standard input")
