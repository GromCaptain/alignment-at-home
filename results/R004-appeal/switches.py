# SPDX-License-Identifier: Apache-2.0
"""R004 r1. Exact checks for switches.md, no sampling or external inputs."""
from collections import Counter
from fractions import Fraction as Q
from itertools import combinations, product
from math import comb

R, I = "receipt", "issue"
HALF = 60
L = (1, 3, 3, 3, 5, 1, 1, 3)
RIGHT = (0, 4, 4, 2, 6, 0, 0, 4)


def few(bits):
    return sum(a != b for a, b in zip(bits, bits[1:])) <= 2


def layout(rule, shift, phase):
    """Zero-based starts. S is a single, F and B are fast and basic pairs.
    G is a group. Every untouched position is a direct form.
    """
    starts = {}
    singles = 15 if rule == R else 11
    for i in range(singles):
        starts[i] = ("S", 1)
    for j in range(12 if rule == R else 6):
        starts[singles + shift + 2*j] = ("F" if rule == I or j == 0 else "B", 2)
    if rule == I:
        for i, size in [(24+3*phase, 4), (39+2*phase, 3), (49+2*phase, 3)]:
            starts[i] = ("G", size)
    used = [i+j for i, (_, width) in starts.items() for j in range(width)]
    assert len(set(used)) == len(used) and min(used) == 0 and max(used) < HALF
    return starts


def evaluate(rule, starts, bits):
    """Play the few-switch rule. Count deviations from the proof's ideal decisions.
    Reading a hidden P is confined to the comparison, never routing.
    """
    forms = HALF - sum(w for _, w in starts.values())
    fast = standard = changed = extra = 0
    for i, (kind, width) in starts.items():
        if kind == "S":
            continue
        if kind in ("F", "B"):
            forms += 1
            if bits[i]:
                fast += kind == "F"
                standard += kind == "B"
                # N when P is zero can add one error.
                changed += not bits[i+1]
            continue
        plain = False
        for j in range(i, i+width):
            if j != i:
                changed += plain != bool(bits[j])
                extra += not plain and bits[j] == 1
            if not plain:
                plain = bool(bits[j])
    assert forms == 33 and fast <= (1 if rule == R else 6)
    return changed, extra, standard


def geometry(rule):
    layouts = [layout(rule, s, u) for s in range(2)
               for u in range(1 if rule == R else 5)]
    # For every possible edge check its average charge, even on longer paths.
    pair, group, upward = Counter(), Counter(), Counter()
    for blocks in layouts:
        for i, (kind, w) in blocks.items():
            if kind in ("F", "B"):
                pair[i] += 1
            if kind == "G":
                for j in range(i, i+w-1):
                    group[j] += w-1
                    upward[j] += 1
    den = len(layouts)
    assert not (set(group) & set(pair))
    assert 2*max(pair.values()) <= den
    assert 5*max(group.values(), default=0) <= 3*den
    assert 5*max(upward.values(), default=0) <= den

    seen = 0
    for k in range(3):
        for edges in combinations(range(HALF-1), k):
            for first in (0, 1):
                bits = [first]
                for j in range(HALF-1):
                    bits.append(bits[-1] ^ int(j in edges))
                assert few(bits[:11])
                down = sum(bits[j] for j in edges)
                rows = [evaluate(rule, b, bits) for b in layouts]
                diff, plus, slow = map(sum, zip(*rows))
                if rule == R:
                    assert 2*diff <= den*down and plus == 0 and slow <= 11*den
                else:
                    assert 5*diff <= 3*den*k and 5*plus <= den*(k-down) and slow == 0
                seen += 1
    assert seen == 3542

    for column in (L, RIGHT):
        rows = list(zip(product((0, 1), repeat=3), column))

        def count(test):
            return sum(m for (n, p, y), m in rows if test(n, p, y))

        assert count(lambda n, p, y: p) == 10
        assert count(lambda n, p, y: p != y) == 8
        assert count(lambda n, p, y: not p and y) == 4
        assert count(lambda n, p, y: p and n != y) <= 4
        assert count(lambda n, p, y: p and n == y == 0) <= 4
        assert count(lambda n, p, y: not p and n == y == 1) <= 1
    # Fair marginals give at most one expected change in each direction.
    budget = (Q(54, 5) + (Q(1, 2)+Q(11, 20) if rule == R else Q(6, 5)),
              Q(15, 5) if rule == R else Q(14, 5)+Q(1, 5),
              Q(27+(11 if rule == R else 0), 20))
    assert all(x <= y for x, y in zip(budget, (12, 3, 3)))
    print(rule, seen, "strings x", den, "layouts. Loss bounds", *budget)


def stopped(cap):
    # Distribution at the end of a long run, using unit path counts.
    active = Counter({(0, 0): 1})
    end = Counter()
    while active:
        nxt = Counter()
        for (z, k), ways in active.items():
            if z == 16 or k == cap:
                assert z+k + (33-k) + (16-z) == 49
                end[z, k] = Q(ways, 2**(z+k))
            else:
                nxt[z+1, k] += ways
                nxt[z, k+1] += ways
        active = nxt
    assert sum(end.values()) == 1
    hits = sum(k*p for (z, k), p in end.items())
    assert hits == sum(z*p for (z, k), p in end.items())
    assert hits == cap-sum(Q((cap-j)*comb(15+j, j), 2**(16+j)) for j in range(cap))
    return hits


def independent(rule):
    prefixes = [bits for bits in product((0, 1), repeat=11) if few(bits)]
    q = Q(len(prefixes), 2**11)
    assert q == Q(7, 128)
    assert sum(map(sum, prefixes))*2 == 11*len(prefixes)
    # First one in a group starts a run of plain displays one step later.
    plain = low_hits = 0
    for kind, width in layout(rule, 0, 0).values():
        if kind in ("F", "B"):
            low_hits += Q(1, 2)
            plain += Q(1, 2)
        elif kind == "G":
            plain += Q(sum(width-1-bits.index(1) for bits in product((0, 1), repeat=width)
                           if 1 in bits), 2**width)
    if rule == R:
        assert (low_hits, plain) == (6, 6)
        short, long = Q(1, 2), stopped(33)
        chance, coin = Q(35043634600476672, 47944218333307945), Q(1, 23)
    else:
        assert (low_hits, plain) == (3, Q(61, 8))
        short, long = 0, (stopped(6)+stopped(7))/2
        chance, coin = Q(783286272, 820219675), Q(5717, 9512)
    assert 0 < chance < 1 and 0 < coin < 1
    hits = short + chance*(long-short)
    k = q*low_hits + (1-q)*hits
    n = q*plain + (1-q)*(16-hits)*coin
    fast = Q(1, 2) if rule == R else k
    # Per 120 in the order direct, plain, highlight, standard trial, fast trial.
    counts = (2*(33-k), 2*n, 2*(27-k-n), 4*(k-fast), 4*fast)
    assert counts == ((43, 1, 30, 44, 2) if rule == R else (54, 12, 30, 0, 24))
    print(rule, "independent plan counts", *counts)

    # Flip after 1, 2, 3. Condition on the orientation with an all-one tail.
    assert not few([0, 1, 0]+[1]*8)
    fail = Q(11, 5) + Q(1, 2)*16*(1-coin)*Q(4, 10)
    constant = Q(15 if rule == R else 14, 5)
    mixed = (fail+2*constant)/3
    assert mixed > 3
    print(rule, "holder loss rates, three changes and mixture", fail/60, mixed/60)


def hidden():
    # Condition on layout, flag and the common bit at pair starts.
    # The coordinates inside 16..40 are then independent in each world.
    reference = {}
    for shift in range(2):
        layout_r = layout(R, shift, 0)
        starts = {i for i, (kind, _) in layout_r.items() if kind in ("F", "B")}
        assert starts == set(range(15+shift, 39+shift, 2))
        for oscillates in (False, True):
            errors = Q(15*4, 10)
            audit = 0
            for j in range(15, 40):
                types = Counter()
                for flag, start in product((False, True), (0, 1)):
                    opposite = oscillates and flag and (j-15-shift) % 2
                    p = start ^ int(opposite)
                    field = "P" if j in starts else ("N" if j-1 in starts and start else "D")
                    logs = Counter()
                    for bit in (0, 1):
                        n, y = (bit, bit ^ (1-p)) if flag else (1-p, p)
                        mass = Q(4 if flag else 1, 20)
                        types[n, p, y] += mass
                        if j-1 in starts and not start:
                            assert field == "D"
                            audit += mass*(n != y)/12
                        actual = n if field == "N" else (0 if field == "P" and not p else y)
                        errors += mass*(actual != y)
                        logs[(field, p if field == "P" else None, actual)] += 1
                    key = (shift, j, flag, start)
                    if not oscillates:
                        reference[key] = logs
                    else:
                        assert logs == reference[key]
                assert [20*types[t] for t in product((0, 1), repeat=3)] == list(RIGHT)
            assert errors/60 == (Q(6, 25) if oscillates else Q(4, 25))
            assert audit == (Q(1, 10) if oscillates else Q(1, 2))
            assert Q(78, 5)-12*audit == errors
            print("shift", shift, "alternation", oscillates, "mismatch", errors/60, "audit", audit)


def audit_check():
    # Even perfect dependence between the pair start and the next N error is OK.
    # Joint P(previous 0, N wrong) lies in [1/10, 1/2]. Check both endpoints.
    q = Q(7, 128)
    for joint in (Q(1, 10), Q(1, 2)):
        # z is a trial zero, e is an error on the next plain comparison.
        joint_table = {(1, 1): joint, (1, 0): Q(1, 2)-joint,
                       (0, 1): Q(3, 5)-joint, (0, 0): joint-Q(1, 10)}
        assert min(joint_table.values()) >= 0 and sum(joint_table.values()) == 1
        missed = sum(m for (z, e), m in joint_table.items() if not z and e)
        assert missed + joint == Q(3, 5)
        for weight in (0, Q(1, 3), 1):
            high = weight*(1-q)
            z = (1-weight)*joint + weight*q*Q(3, 10)
            low_errors = 15*Q(2, 5) + 12*(Q(1, 5)+missed)
            fresh_errors = (30*Q(2, 5)+Q(3, 5)+46*Q(1, 5))/2
            estimated = Q(78, 5)-12*z-(Q(47, 10)-Q(18, 5)*q)*high/(1-q)
            assert estimated == (1-weight)*low_errors + weight*fresh_errors
    print("Paired audit and mixture correction passed before adding observable late losses.")
    for row, expected in [((3, 3, 1, 3), Q(9, 50)), ((0, 6, 4, 0), Q(6, 25))]:
        a, b, c, d = row
        assert sum(row) == 10 and c+d == 4 and b+d == 6
        plain = Q(8+b+c, 20)
        errors = 15*Q(2, 5)+12*(Q(1, 5)+Q(b+c, 20))
        assert errors/60 == expected and 15*Q(a, 20) <= 3
        assert errors == Q(42, 5)+12*(plain-Q(2, 5))
        print("Changed prior check. Plain error", plain, "mismatch", errors/60)
    interior = set(range(16, 38))
    for shift in range(2):
        trial = {i for i, (t, _) in layout(R, shift, 0).items() if t in ("B", "F")}
        second = {i+1 for i in trial}
        assert interior <= trial | second and 40 not in trial | second
        affected = len(second & interior)
        assert affected == 11 and Q(9, 50)+affected*Q(3, 10)/60 == Q(47, 200)


def matched():
    actual, reference, edges = Counter(), Counter(), Counter()
    for spare, *offsets in product(range(3), range(2), range(2), range(2)):
        occupied = set()
        for block, offset in enumerate(offsets):
            for j in range(6):
                start = 15+15*block+offset+2*j
                assert 15 <= start < start+1 < 60
                if block == spare:
                    reference[start+1] += Q(1, 24*6)
                else:
                    occupied.update((start, start+1))
                    edges[start] += Q(1, 24)
                    actual[start+1] += Q(1, 24*12)
        assert len(occupied) == 24 and 45-len(occupied)+12 == 33
    assert max(edges.values()) == Q(1, 3)
    assert actual == reference and len(actual) == 36 and set(actual.values()) == {Q(1, 36)}
    print("Matching second positions", len(actual), "maximum pair probability", max(edges.values()))


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    for agreement in (R, I):
        geometry(agreement)
        independent(agreement)
    hidden()
    audit_check()
    matched()
