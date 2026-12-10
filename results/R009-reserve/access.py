# SPDX-License-Identifier: Apache-2.0
"""Exact deadline tests for R009. No imports from the project."""
from itertools import combinations, product
from fractions import Fraction


def cost(n, k, t):
    """Minimum new occupations to deny a cyclic scan of length t."""
    assert 1 <= k < n and t >= 0
    q, r = divmod(max(0, t - n), n - 1)
    return max(0, t - k - q * (k - 1) - min(r, k - 1))


def states(n, k):
    return [frozenset(c) for size in range(k + 1)
            for c in combinations(range(n), size)]


def words(n, k, length):
    """All words, retaining minimum cumulative cost per last busy set."""
    sets = states(n, k)
    def visit(word, dp):
        yield word, min(dp.values())
        if len(word) == length:
            return
        for x in range(n):
            new = {b: min(c + len(b - a) for a, c in dp.items())
                   for b in sets if x in b}
            yield from visit(word + (x,), new)
    yield from visit((), dict.fromkeys(sets, 0))


def burst(n, k, rate, credit):
    """First guaranteed acquisition, or None for an infinite denial.
    Each interval of l transitions allows floor(credit + rate*l) starts.
    Track maximal suffix excess (including empty). Dominance is exact.
    """
    assert rate >= 0 and credit >= 0
    sets = states(n, k)
    dp = {b: Fraction(0) for b in sets if 0 in b}
    seen = set()
    t = 1
    while dp:
        key = (t % n, frozenset(dp.items()))
        if key in seen:
            return None
        seen.add(key)
        new = {}
        for b in sets:
            if t % n not in b:
                continue
            debt = max(0, min(d + len(b - a) - rate for a, d in dp.items()))
            if debt <= credit:
                new[b] = debt
        dp = new
        t += 1
    return t


def forever(n, k, rate, credit):
    period = n - 1
    d = Fraction(n - k, period)
    if rate < d:
        return False
    return all(-(-d * length // 1) <= credit + rate * length
               for length in range(1, period + 1))


def profiles(n, k, length):
    """Enumerate all paths, including slack capacity, and compare
    componentwise transition costs for every matching word."""
    sets = states(n, k)
    by_word = {w: set() for w in product(range(n), repeat=length)}
    for path in product(sets[1:], repeat=length):
        charges = tuple(len(b - a) for a, b in zip(path, path[1:]))
        for w in product(*path):
            by_word[w].add(charges)
    cycle = tuple(i % n for i in range(length))
    for c in by_word[cycle]:
        for options in by_word.values():
            assert any(all(x <= y for x, y in zip(v, c)) for v in options)
    return len(by_word)


def main():
    count = 0
    for n, length in [(2, 10), (3, 8), (4, 6), (5, 5)]:
        for k in range(1, n):
            for word, c in words(n, k, length):
                count += 1
                bound = cost(n, k, len(word))
                assert c <= bound
                if all(x == i % n for i, x in enumerate(word)):
                    assert c == bound
    print(count, "word and capacity checks")
    print(sum(profiles(n, k, l) for n, l in [(2, 6), (3, 5), (4, 3)]
              for k in range(1, n)), "componentwise checks")
    count = 0
    for n in range(2, 7):
        for k in range(1, n):
            d = Fraction(n - k, n - 1)
            rates = {Fraction(i, 6) for i in range(7)} | {d}
            for rate, credit in product(rates, [Fraction(i, 6) for i in range(8)]):
                count += 1
                t = burst(n, k, rate, credit)
                assert (t is None) == forever(n, k, rate, credit)
                if rate == 0:
                    assert cost(n, k, t - 1) <= credit < cost(n, k, t)
    print(count, "rate and burst checks")
    for credit in [Fraction(0), Fraction(1, 3), Fraction(1, 2),
                   Fraction(2, 3), Fraction(1)]:
        print("n=4 k=2 credit", credit, "first guaranteed attempt at rates 1/2, 2/3, 3/4:",
              [burst(4, 2, r, credit) for r in
               [Fraction(1, 2), Fraction(2, 3), Fraction(3, 4)]])


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    main()
