# SPDX-License-Identifier: Apache-2.0
"""R014 r1. Check preservation of jointly usable menus. No user data."""

from itertools import product


def ranks(n, before, after):
    """Rank(U): most people assignable before with all new options inside U."""
    out = []
    for u in range(1 << n):
        used = {0}
        for old, new in zip(before, after):
            # One request per person, so union their qualifying old edges.
            edges = 0
            for b, c in zip(old, new):
                if not c & ~u:
                    edges |= b
            used = used | {s | (1 << j) for s in used for j in range(n)
                           if edges & ~s & (1 << j)}
        out.append(max(s.bit_count() for s in used))
    return out


def needed(n, demand, initial):
    """None means no move budget suffices."""
    if demand[-1] > n - initial.bit_count():
        return None
    if any(x > u.bit_count() for u, x in enumerate(demand)):
        return None
    return max(x - (u & ~initial).bit_count() for u, x in enumerate(demand))


def feasible(n, menus):
    """Literal sets of slots used to realize each named selection."""
    answer = {}
    choices = [range(-1, len(row)) for row in menus]  # -1 is no request
    for requests in product(*choices):
        options = [[j for j in range(n) if row[r] >> j & 1]
                   for r, row in zip(requests, menus) if r != -1]
        answer[requests] = {frozenset(p) for p in product(*options)
                            if len(set(p)) == len(p)}
    return answer


def replay(n, old, new, initial):
    """Try all final ordinary layouts on each previously feasible selection."""
    slots = set(range(n))
    occupied = {j for j in slots if initial >> j & 1}
    costs = [(len(occupied - final), final) for mask in range(1 << n)
             if mask.bit_count() == len(occupied)
             for final in [{j for j in slots if mask >> j & 1}]]
    required = 0
    for requests, witnesses in old.items():
        if not witnesses:
            continue
        moves = [price for price, final in costs
                 if any(not (final & seats) for seats in new[requests])]
        if not moves:
            return None
        required = max(required, min(moves))
    return required


def grid(n):
    # Two people, two named options each. Every old option has an edge.
    menus = [(v[:2], v[2:]) for v in product(range(1 << n), repeat=4)]
    literal = {m: feasible(n, m) for m in menus}
    cases = impossible = positive = 0
    for old in menus:
        if not all(old[0] + old[1]):
            continue
        for new in (menus if n == 2 else [old]):
            d = ranks(n, old, new)
            for o in range(1 << n):
                cases += 1
                observed = replay(n, literal[old], literal[new], o)
                assert observed == needed(n, d, o), (n, old, new, o)
                impossible += observed is None
                positive += bool(observed)
    print("slots, cases, impossible, need moves", n, cases, impossible, positive)
    return cases, impossible, positive


def controls():
    # A and B can serve red, only C can serve blue. Initially B is occupied.
    menu = ((3, 4),) * 2
    assert all(needed(3, ranks(3, (row,), (row,)), 2) == 0 for row in menu)
    assert needed(3, ranks(3, menu, menu), 2) == 1
    assert needed(3, ranks(3, menu, ((1, 4),)*2), 2) is None
    # With different starting rights, two reds were never feasible together.
    # Counting every syntactically valid request would be too strong.
    limited = ((1, 4),) * 2
    assert needed(3, ranks(3, limited, limited), 2) == 0
    # An immediate response to A exposes the relocated job to the next request.
    exact = ((1, 2, 4),) * 2
    assert needed(3, ranks(3, exact, exact), 1) == 1
    for second_layout in (2, 4):
        requests = 1 | second_layout
        assert all(final != second_layout for final in (1, 2, 4)
                   if not requests & final)
        assert any(not requests & final for final in (1, 2, 4))
    print("individual, joint, restricted, timing controls passed")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    controls()
    print("totals", *(sum(x) for x in zip(grid(2), grid(3))))
