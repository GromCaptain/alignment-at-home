"""Three binary votes with known pairwise error tables. See votes.md."""
from fractions import Fraction as F
from itertools import combinations, permutations, product
import json
from pathlib import Path

SOURCE = Path(__file__).resolve().parents[1]/"R007-audit/archive/counts.json"
TARGET = F(4, 5)
ZERO = (F(0),)*8


def counts(rows, order, fill=None):
    out = [0]*8
    for row in rows:
        votes = row[1+3*order:4+3*order]
        if 0 in votes and fill is None:
            continue
        i = sum(bit*((vote or fill) != row[0]) for bit, vote in zip((4, 2, 1), votes))
        out[i] += row[-1]
    return tuple(out)


def margins(n):
    return tuple(tuple(sum(n[i] for i in range(8) if i & mask == j)
                       for j in range(8) if j & mask == j) for mask in (3, 5, 6))


def endpoints(n):
    """Parameter increases odd cells. Endpoints depend only on pair margins."""
    d = [1 if i.bit_count()%2 else -1 for i in range(8)]
    def move(t):
        return tuple(v+t*s for v, s in zip(n, d))
    lo = move(-min(n[i] for i in range(8) if d[i] == 1))
    hi = move(min(n[i] for i in range(8) if d[i] == -1))
    assert min(lo) == min(hi) == 0 and margins(lo) == margins(n) == margins(hi)
    return lo, hi


def combine(a, b, t):
    return tuple(x+t*(y-x) for x, y in zip(a, b, strict=True))


def stats(n, rule):
    # rule[i] is probability of taking the action WRONG in error state i.
    # In complementary state 7-i it is correct.
    accepted = sum(v*(rule[i]+rule[7-i]) for i, v in enumerate(n))
    wrong = sum(v*r for v, r in zip(n, rule))
    return F(accepted, sum(n)), F(wrong, accepted) if accepted else None


def actions(n, replace):
    for i in range(4):
        mass = n[i]+n[7-i]
        if mass:
            # GPT-4 is bit 2. Choose its vote unless replacement allowed.
            yield (i if i & 2 else 7-i), mass
            if replace:
                yield (7-i if i & 2 else i), mass


def greedy(a, b, t, replace, side, coverage):
    n = combine(a, b, t)
    def cost(item):
        i, m = item
        return F(n[i], m), side*F(b[i]-a[i], m), i
    left = coverage*sum(n)
    rule = list(ZERO)
    for i, m in sorted(actions(n, replace), key=cost):
        if rule[7-i]:
            continue
        take = min(left, m)
        rule[i] = F(take, m)
        left -= take
    assert left == 0
    return tuple(rule)


def solve(a, b, replace, coverage=TARGET):
    """Return exact minimax rule, risk and least favorable interpolation."""
    assert 0 < coverage <= 1 and margins(a) == margins(b)
    cuts = {F(0), F(1)}
    for (i, m), (j, n) in combinations(actions(a, replace), 2):
        intercept = n*a[i]-m*a[j]
        slope = n*b[i]-m*b[j]-intercept
        if slope and 0 <= (t := F(-intercept, slope)) <= 1:
            cuts.add(t)
    def value(t):
        return stats(combine(a, b, t), greedy(a, b, t, replace, 1, coverage))[1]
    v, t = max((value(t), t) for t in cuts)
    r, s = [greedy(a, b, t, replace, side, coverage) for side in (-1, 1)]
    def slope(rule):
        return stats(b, rule)[1]-stats(a, rule)[1]
    if t == 0:
        rule = s
    elif t == 1:
        rule = r
    else:
        u, w = slope(r), slope(s)
        assert u >= 0 >= w
        rule = r if u == w else combine(r, s, u/(u-w))
    assert all(0 <= rule[i] <= 1-rule[7-i] for i in range(8))
    assert all(stats(n, rule)[0] == coverage for n in (a, b))
    assert max(stats(n, rule)[1] for n in (a, b)) == v
    return rule, v, t


def brute(n, replace, coverage):
    """Enumerate extreme release rules at a fixed law independently."""
    groups = [i for i in range(4) if n[i]+n[7-i]]
    best = F(2)
    for order in permutations(groups):
        left = coverage*sum(n)
        wrong = F(0)
        for i in order:
            mass = n[i]+n[7-i]
            take = min(left, mass)
            errors = min(n[i], n[7-i]) if replace else n[i if i & 2 else 7-i]
            wrong += F(take*errors, mass)
            left -= take
        best = min(best, F(wrong, coverage*sum(n)))
    return best


def checks():
    # Exhaust binary supports, including collapsed intervals and empty patterns.
    for n in list(product(range(2), repeat=8))[1:]:
        a, b = endpoints(n)
        for replace in (False, True):
            for coverage in (TARGET, F(1)):
                rule, value, t = solve(a, b, replace, coverage)
                assert brute(combine(a, b, t), replace, coverage) == value
                if not replace:
                    assert all(not x or i & 2 for i, x in enumerate(rule))
    print("1020 saddle checks passed")


def replay():
    data = json.loads(SOURCE.read_text(encoding="utf-8"))["counts"]
    print("split order fill N dropped authority robust observed oracle GPT4 majority "
          "other_order_coverage other_order_risk t rule[000..111]")
    for name, rows in data.items():
        total = sum(row[-1] for row in rows)
        for order in (0, 1):
            for fill in (None, 1, 2):
                n = counts(rows, order, fill)
                if fill and n == counts(rows, order):
                    continue
                other = counts(rows, 1-order, fill)
                for replace in (False, True):
                    a, b = endpoints(n)
                    rule, v, t = solve(a, b, replace)
                    oracle = solve(n, n, replace)[1]
                    actual = stats(n, rule)[1]
                    assert oracle <= actual <= v
                    assert solve(*endpoints(b), replace)[0] == rule
                    assert brute(combine(a, b, t), replace, TARGET) == v
                    single = F(sum(n[i] for i in range(8) if i & 2), sum(n))
                    majority = F(sum(n[i] for i in range(8) if i.bit_count() >= 2), sum(n))
                    print(name, order, fill or "-", sum(n), total-sum(n),
                          "choose" if replace else "veto", v, actual, oracle, single, majority,
                          *stats(other, rule), t, ",".join(map(str, rule)))


if __name__ == "__main__":
    checks()
    replay()
