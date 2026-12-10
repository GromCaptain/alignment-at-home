# SPDX-License-Identifier: Apache-2.0
"""Total starts and false-busy replies. Run with python -I and assertions."""

from itertools import combinations, product


def bounds(n, k, moves, errors):
    assert 1 <= k < n and min(moves, errors) >= 0
    d = n - k
    low = k + moves + errors + (k-1)*(moves//d) + k*(errors//d)
    high = k + ((n-1)*moves + n*errors)//d
    return low, high


def deadline(n, k, moves, errors):
    """Return first guaranteed tick and one longest blocking path of bit masks."""
    low, high = bounds(n, k, moves, errors)
    states = [sum(1 << x for x in s) for s in combinations(range(n), k)]
    edges = {a: [(b, (b & ~a).bit_count()) for b in states] for a in states}
    # One free choice before the first tick. Track exact charges and minimum
    # errors, retaining predecessor pointers only for feasible states.
    dp = {(a, 0): 0 for a in states}
    history = []
    for t in range(high + 1):
        x = 1 << (t % n)
        nxt, pred = {}, {}
        for (a, m), used in dp.items():
            for b, cost in edges[a]:
                if m + cost > moves or (t == 0 and a != b):
                    continue
                err = used + (b & x == 0)
                key = (b, m + cost)
                if err <= errors and err < nxt.get(key, errors + 1):
                    nxt[key] = err
                    pred[key] = (a, m)
        if not nxt:
            assert low <= t <= high
            key = next(iter(dp))
            path = []
            for layer in reversed(history):
                path.append(key[0])
                key = layer[key]
            path.reverse()
            assert len(path) == t
            assert all(0 <= b < (1 << n) and b.bit_count() == k for b in path)
            assert sum((b & ~a).bit_count() for a, b in zip(path, path[1:])) <= moves
            assert sum(not b & (1 << (i % n)) for i, b in enumerate(path)) <= errors
            return t + 1, path
        history.append(pred)
        dp = nxt
    raise AssertionError("potential bound exceeded")


def exhaustive(n, k, length):
    # Different check: include *all* smaller sets, tabulate exact movement
    # costs and minimize errors over paths for every word (no cycle shortcut).
    states = [frozenset(s) for j in range(k+1) for s in combinations(range(n), j)]
    dist = {(a, b): len(b-a) for a in states for b in states}
    best = {}

    def visit(t, dp, cyclic):
        exact = [t+1] * (k*max(t-1, 0)+1)
        for (_, m), e in dp.items():
            exact[m] = min(exact[m], e)
        for i in range(1, len(exact)):
            exact[i] = min(exact[i], exact[i-1])
        if cyclic:
            best[t] = exact
        assert all(e <= f for e, f in zip(exact, best[t], strict=True))
        if t == length:
            return 1
        count = 1
        # Visit cyclic prefix first so its profile is available for comparison.
        for j in range(n):
            x = (t+j) % n
            nxt = {}
            for (a, m), e in dp.items():
                for b in states:
                    if not t and a != b:
                        continue
                    key = (b, m + dist[a, b])
                    nxt[key] = min(nxt.get(key, t+1), e + (x not in b))
            count += visit(t+1, nxt, cyclic and j == 0)
        return count

    count = visit(0, {(a, 0): 0 for a in states}, True)
    for m in range(4):
        for e in range(4):
            first, _ = deadline(n, k, m, e)
            for t, profile in best.items():
                assert (t < first) == (profile[min(m, len(profile)-1)] <= e)
    return count


def consecutive(n, k, moves, b):
    # Test every candidate shorter word for small deadlines. A state
    # records exact moves and trailing false replies, which busy hits reset.
    h, _ = bounds(n, k, moves, 0)
    target = (b+1)*(h+1)
    sets = [frozenset(s) for j in range(k+1) for s in combinations(range(n), j)]
    initial = {(a, 0, 0) for a in sets}

    def step(v, x):
        return {(c, m+len(c-a), 0 if x in c else r+1)
                for a, m, r in v for c in sets
                if m+len(c-a) <= moves and (x in c or r < b)}

    # Allow a charged change before tick one. It can always be replaced
    # by taking the resulting state initially for free.
    front = {frozenset(initial)}
    for _ in range(target-1):
        front = {frozenset(step(v, x)) for v in front for x in range(n)}
        assert frozenset() not in front
    v = initial
    for t in range(target):
        v = step(v, (t//(b+1)) % n)
    assert not v


def main():
    if not __debug__:
        raise SystemExit("Enable assertions")
    total = sum(exhaustive(n, k, length) for n, length in [(2, 8), (3, 5), (4, 4)]
                for k in range(1, n))
    print(total, "word and capacity checks including empty words")
    total = 0
    for n in range(2, 7):
        for k in range(1, n):
            d = n-k
            for m, e in product(range(5), repeat=2):
                first, _ = deadline(n, k, m, e)
                low, _ = bounds(n, k, m, e)
                if k in (1, n-1) or not m or not e or m % d == e % d == 0:
                    assert first == low+1
                total += 1
    print(total, "deadline and witness checks")
    total = 0
    for n in (2, 3):
        for k in range(1, n):
            for m, b in product(range(3), repeat=2):
                consecutive(n, k, m, b)
                total += 1
    print(total, "consecutive deadline checks")
    for m in range(4):
        print("n=4 k=2 M=", m, "first guaranteed ticks for e=0..4",
              [deadline(4, 2, m, e)[0] for e in range(5)])


if __name__ == "__main__":
    main()
