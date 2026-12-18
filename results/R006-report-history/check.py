"""R006 r1. Stale reports in the relaxed handoff model. Codex via GromCaptain.
SPDX-License-Identifier: Apache-2.0
"""
from itertools import combinations, product


def closure(words):
    """All orders of decisions and receipts at fixed height."""
    seen = set(words)
    stack = list(seen)
    while stack:
        word = stack.pop()
        for i, status in enumerate(word):
            for new in {"O": "AS", "A": "a", "S": "s"}.get(status, ""):
                w = word[:i] + new + word[i+1:]
                if w not in seen:
                    seen.add(w)
                    stack.append(w)
    return seen


def reachable(k, h, reports):
    at = dict(reports)
    cuts = {""}
    for x in range(1, h + 1):
        cuts = closure(w + "O" for w in cuts if sum(map(str.isupper, w)) < k)
        if x in at:
            i = at[x] - 1
            cuts = closure(w for w in cuts if w[i].isupper() and w[:i] == w[:i].lower())
    return cuts


def messages(cuts, pairs):
    # Intersect valid replies over all histories with the same encoder input.
    # Bits 1,2,4,8 mean act, report append, report seal, reject.
    masks = {"O": 1, "A": 2, "S": 4, "a": 10, "s": 12}
    allowed = {}
    for w in cuts:
        row = allowed.setdefault(w.upper(), [15] * len(w))
        for j, c in enumerate(w):
            row[j] &= masks[c]
    reps = {}
    for row in allowed.values():
        label = tuple(8 if m & 8 else m for m in row)
        assert all(m in (1, 2, 4, 8) and m & r for m, r in zip(label, row))
        reps.setdefault(label, row)
    if pairs:
        for left, right in combinations(reps.values(), 2):
            assert any(a & b == 0 for a, b in zip(left, right))
    return len(reps)


def predict(k, h, reports):
    """Family of final pending sets, including the last admission."""
    if any(a > b for (_, a), (_, b) in zip(reports, reports[1:])):
        return set()
    last = reports[-1][1]
    held = {x: {l for t, l in reports if l < x <= t} for x in range(1, h+1)}
    family = set()
    for n in range(k + 1):
        for subset in combinations(range(last, h+1), n):
            if all(len(held[x] | {p for p in subset if p < x}) < k for x in held):
                family.add(frozenset(subset))
    if family:
        # A saturated admission rules out every older ID except its reservations.
        allowed = set(range(last, h+1))
        for x, reserved in held.items():
            if len(reserved) == k - 1:
                allowed -= set(range(1, x)) - reserved
        assert allowed == set().union(*family)
    return family


def count(h, family):
    return sum(2 ** sum(o | {j} in family for j in range(1, h+1) if j not in o)
               for o in family)


def check(k, h, reports):
    cuts = reachable(k, h, reports)
    family = predict(k, h, reports)
    actual = {frozenset(i for i, c in enumerate(w, 1) if c.isupper()) for w in cuts}
    assert actual == family, (k, h, reports)
    # Each P has at most this many compatible words. Equality checks completeness.
    assert len(cuts) == sum(3**len(p) * 2**(h-len(p)) for p in family)
    assert messages(cuts, h <= 5) == count(h, family), (k, h, reports)
    return bool(cuts)


def main():
    if not __debug__:
        raise SystemExit("Run without -O")
    for n in (1, 2, 3):
        total = possible = 0
        for k in range(2, 5):
            for h in range(n+1, 7):
                for heights in combinations(range(1, h), n):
                    for ids in product(*(range(1, t+1) for t in heights)):
                        total += 1
                        possible += check(k, h, tuple(zip(heights, ids)))
        print("reports, cases, feasible", n, total, possible)

    for t, expected in [(3, 69), (4, 114), (5, 195)]:
        h = t + 2
        reports = ((t, 1), (t+1, 2))
        assert check(3, h, reports)
        joint = reachable(3, h, reports)
        first, second = (reachable(3, h, [r]) for r in reports)
        separate, either = first & second, first | second
        assert joint <= separate
        assert (joint == separate) == (t == 3)
        a, b = messages(joint, True), messages(separate, True)
        assert (a, b) == (69, expected)
        c = messages(either, True)
        assert c == count(h, predict(3, h, reports[:1]) | predict(3, h, reports[1:]))
        assert c == 3 * (6 * 2**t + 20 * (t - 3) + 6)
        print("T, cuts/messages (joint, separate, at least one true)", t,
              len(joint), a, len(separate), b, len(either), c)
    # Same oldest twice consumes one slot. A different second oldest can
    # make two individually feasible reports impossible with two slots.
    assert reachable(2, 5, [(3, 1), (4, 1)])
    assert not reachable(2, 5, [(3, 1), (4, 2)])
    assert reachable(2, 5, [(3, 1)]) & reachable(2, 5, [(4, 2)])
    print("Repeated and incompatible report controls passed")


if __name__ == "__main__":
    main()
