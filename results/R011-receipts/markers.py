# SPDX-License-Identifier: Apache-2.0
"""Contact plans for R011. Pure finite checks, separate from the SQLite driver."""

from itertools import combinations, permutations, product
from math import comb, factorial


def selective(order, marks, n, k):
    """The last k addresses form H. A message names one member of H."""
    special = tuple(range(n - k, n))
    members = set(order).intersection(special)
    if len(members) == k:
        root = order[-1]
    elif members:
        root = next(r for r in sorted(members) if successor(r, n, k) not in members)
    else:
        root = special[0]
    omitted = 0 if root in marks else successor(root, n, k)
    return root, omitted


def successor(r, n, k):
    return n - k if r == n - 1 else r + 1


def exercise(n, k):
    # Reachable prefixes of successful admissions and arbitrary abandoned marks.
    # A failed or delayed acknowledgment can always be obtained by retrying.
    initial = ((), frozenset())
    todo, seen = [initial], {initial}
    waits = set()
    while todo:
        order, marks = todo.pop()
        root, omitted = selective(order, marks, n, k)
        assert omitted not in order and root != omitted
        if len(order) == k:
            continue
        for r in set(range(n)).difference(order):
            new = order + (r,)
            if set(new) == set(range(n - k, n)) and r not in marks:
                waits.add(new)
                step = order, marks | {r}
            else:
                step = new, marks
            if step not in seen:
                seen.add(step)
                todo.append(step)
    assert len(waits) == factorial(k)
    total = sum(factorial(n) // factorial(n - j) for j in range(k + 1))
    # Every word plus one marked prefix of length k-1 per special order,
    # and one marked alternative per possible outsider after that prefix.
    assert len(seen) == total + factorial(k) * (1 + n - k)
    return len(seen), len(waits)


def four():
    # Compute all possible pairs of three-contact sets on a fixed transcript.
    u = range(4)
    triples = [set(t) for t in combinations(u, 3)]
    orders = list(permutations(u, 2))
    hits = [sum(any(set(w) <= t for t in plans) for w in orders)
            for plans in product(triples, repeat=2)]
    assert sorted(hits) == [6] * 4 + [10] * 12
    print("unchanged readers: maximum", max(hits), "of", len(orders))

    # Order-blind encoder. Give every second candidate the OPTION to flip
    # its reply, independently for each ordering. The others have fixed replies.
    # For each possible adaptive tree, find the pairs coverable in BOTH orders.
    # Relabel every reader's fixed response as zero.
    def arms(r):
        for i in set(u) - {r}:
            for j, k in product(set(u) - {r, i}, repeat=2):
                yield i, j, k

    masks = []
    pairs = list(combinations(u, 2))
    for r in u:
        for left, right in product(arms(r), repeat=2):
            def visits(flipped):
                i, j, k = right if r == flipped else left
                return {r, i, k if i == flipped else j}

            masks.append({p for p in pairs if all(
                set(p) <= visits(None) or set(p) <= visits(last) for last in p)})
    best = max(len(a | b) for a, b in product(masks, repeat=2))
    print("one message per unordered pair:", len(masks), "trees, best", best, "of 6")
    assert len(masks) == 576 and best == 5


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Assertions required")
    four()
    for n in range(3, 9):
        for k in range(2, n):
            states, waits = exercise(n, k)
            print("n k states waiting-orders all-orders",
                  n, k, states, waits, comb(n, k) * factorial(k))
