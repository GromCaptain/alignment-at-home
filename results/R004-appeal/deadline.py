# SPDX-License-Identifier: Apache-2.0
"""R004 r1. Replay the two deadline rules on synthetic shared hours."""
from collections import Counter, defaultdict
from fractions import Fraction as Q
from itertools import product
from math import comb

TYPES = tuple(product((0, 1), repeat=3))  # plain, highlighted, private
LEFT = (1, 3, 3, 3, 5, 1, 1, 3)
RIGHT = (0, 4, 4, 2, 6, 0, 0, 4)
# D = direct. N/P followed by handling on 0, then on 1.
# - = honor, s = standard form, f = fast form.
PLANS = ("D",) + tuple(d + a + b for d in "NP" for a in "-s"
                       for b in ("-sf" if d == "P" else "-s"))
CAP = Q(11, 20)


def replay(plan, counts, late=None):
    """Late identifies one case among twenty, selected before routing."""
    forms = fast = errors = holder = applicant = broken = 0
    assert sum(counts) == 20
    if late is not None:
        assert late[1] and counts[TYPES.index(late)] > 0
    for triple, count in zip(TYPES, counts):
        n, p, y = triple
        for copy in range(count):
            if plan == "D":
                mode, actual = "s", y
            else:
                reply = n if plan[0] == "N" else p
                mode = plan[1 + reply]
                actual = reply if mode == "-" else y
                if plan[0] == "P" and mode == "s" and triple == late and copy == 0:
                    actual = 0
                    broken += int(actual != y)
            forms += mode != "-"
            fast += mode == "f"
            errors += actual != y
            holder += n == y == 0 and actual == 1
            applicant += n == y == 1 and actual == 0
    # Resource shares per booking, remaining counts per twenty.
    return Q(forms, 20), Q(fast, 20), errors, holder, applicant, broken


def run(weights, counts, late):
    assert set(weights) <= set(PLANS) and min(weights.values()) >= 0
    size = sum(weights.values())
    rows = [replay(plan, counts, late) for plan in weights]
    return tuple(sum(Q(w, size) * value for w, value in zip(weights.values(), col))
                 for col in zip(*rows))


def observations(plan, counts):
    """Observable histories for a single booking with one delayed 111."""
    law = Counter()
    for (n, p, y), count in zip(TYPES, counts):
        for copy in range(count):
            if plan == "D":
                law[("direct", y)] += 1
                continue
            reply = n if plan[0] == "N" else p
            mode = plan[1 + reply]
            late = plan[0] == "P" and mode == "s" and n == p == y == 1 and copy == 0
            issued = None if mode == "-" else y
            actual = reply if mode == "-" else (0 if late else y)
            law[(reply, mode, issued, late, actual)] += 1
    return law


def certificates():
    # Bound every mixture by checking a linear inequality per pure plan.
    # "broken" only counts failures to implement an issued form on time.
    strict = 0
    for plan in PLANS:
        assert observations(plan, LEFT) == observations(plan, RIGHT)
        c, f, e, _, a, broken = replay(plan, LEFT, (1, 1, 1))
        _, _, _, h, _, _ = replay(plan, RIGHT, (1, 1, 1))
        assert 96 * (1 - c) <= 8 * e + 4 * a + 7 * h + 24 * f
        if not broken:
            strict += 1
            assert 12 * (1 - c) <= e + h + 4 * f
    assert len(PLANS) == 11 and strict == 9
    print("Matching logs and certificates:", len(PLANS), "plans,", strict,
          "eligible under issue")


def witnesses():
    worlds = [(counts, None) for counts in (LEFT, RIGHT)]
    worlds.extend((counts, triple) for counts in (LEFT, RIGHT)
                  for triple, mass in zip(TYPES, counts) if triple[1] and mass)
    checks = [
        ({"N--": 1, "P--": 24, "P-s": 36, "D": 35}, Q(53, 96), Q(0)),
        ({"N--": 1, "P--": 30, "P-s": 44, "P-f": 2, "D": 43}, CAP, Q(1, 120)),
        ({"N--": 2, "P--": 5, "P-f": 4, "D": 9}, CAP, Q(1, 10)),
    ]
    for weights, target, priority in checks:
        values = [run(weights, *world) for world in worlds]
        assert all(v[:2] == (target, priority) for v in values)
        maxima = tuple(map(max, zip(*values)))
        assert all(x <= y for x, y in zip(maxima[2:5], (4, 1, 1)))
        assert (maxima[5] == 0) == (priority == Q(1, 10))
        print("Forms", target, "fast", priority, "worlds", len(worlds),
              "worst counts E H A", *maxima[2:5])

    # Same highlighted records and timing, different unobserved plain answer.
    naive = {"D": 7, "P--": 5, "P-s": 8}
    good, bad = [run(naive, LEFT, (n, 1, 1)) for n in (0, 1)]
    assert good[:4] == bad[:4] == (CAP, 0, 4, Q(3, 4))
    assert good[4] == Q(13, 20) and bad[4] == Q(21, 20)
    print("Applicant loss rates:", good[4] / 20, bad[4] / 20)


def blocks(limits):
    law = {(0, 0): Q(1)}
    for limit in limits:
        next_law = defaultdict(Q)
        for (used, k), mass in law.items():
            for attempt in range(1, limit + 1):
                next_law[used + attempt, k + 1] += mass / 2**attempt
            next_law[used + limit, k] += mass / 2**limit
        law = next_law
    assert sum(law.values()) == 1
    return law


def batches():
    # Receipt. Count successful referrals in 44 standard and two fast trials.
    receipt = Counter()
    for slow, fast in product(range(45), range(3)):
        k = slow + fast
        direct, plain, highlighted = 66 - k, 1, 7 + k
        assert min(direct, highlighted) >= 0
        assert 46 + direct + plain + highlighted == 120
        assert direct + k == 66 and fast <= 2
        ways = comb(44, slow) * comb(2, fast)
        for plan, number in zip(("D", "N--", "P--", "P-s", "P-f"),
                                (direct, plain, highlighted, 44, 2)):
            receipt[plan] += Q(ways * number, 2**46)
    assert receipt == {"D": 43, "N--": 1, "P--": 30, "P-s": 44, "P-f": 2}

    # Issue. Evolve the law of (attempts, fast forms) block by block.
    law = blocks([4] * 12 + [2])
    issue = Counter()
    for (used, k), mass in law.items():
        direct = 66 - k
        rest = 120 - used - direct
        assert direct + k == 66 and k <= 13 and min(rest, direct) >= 0
        issue["D"] += mass * direct
        issue["P-f"] += mass * used
        issue["N--"] += mass * rest * Q(2, 7)
        issue["P--"] += mass * rest * Q(5, 7)
    assert issue == {"D": 54, "N--": 12, "P--": 30, "P-f": 24}
    print("Batches: 135 receipt count pairs,", len(law), "issue states")


def half(law, target, max_t, max_k):
    """Check all independent half-batch paths and the two constant-reply cases."""
    plus, minus = Q(1, 2**max_k), Q(1, 2**max_t)
    assert sum(m for (t, k), m in law.items() if k == t) == plus
    assert sum(m for (t, k), m in law.items() if k == 0) == minus
    hits = sum(k * m for (t, k), m in law.items())
    trials = sum(t * m for (t, k), m in law.items())
    assert trials == 2 * hits
    coin = (target - 27 * plus) / (27 - hits - 27 * plus - (27 - max_t) * minus)
    assert 0 < coin < 1
    means = Counter()
    for (t, k), mass in law.items():
        tail = 27 + k - t
        direct = 33 - k
        assert t + direct + tail == 60 and min(direct, tail) >= 0
        assert k <= max_k and t <= max_t
        plain = tail if k == t else (0 if k == 0 else tail * coin)
        means["plain"] += mass * plain
        means["highlight"] += mass * (tail - plain)
    assert means["plain"] == target
    print("Plain coin", coin, "mean ordinary counts", *means.values())
    return means["highlight"]


def stress():
    # The old rules in R when all highlighted replies agree.
    for ordinary, rate in [(53, Q(53, 600)), (54 * Q(5, 7), Q(9, 140))]:
        assert ordinary * Q(4, 20) / 120 == rate > Q(1, 20)
    receipt = {(23, k): Q(comb(23, k), 2**23) for k in range(24)}
    assert half(receipt, Q(1, 2), 23, 23) == 15
    a = half(blocks([4] * 6), 6, 24, 6)
    b = half(blocks([4] * 6 + [2]), 6, 26, 7)
    assert a + b == 30
    for counts in (LEFT, RIGHT):
        # Each half has 27 unreviewed cases. Under constant P, honor P on 0
        # and N on 1. Bound the 22 vulnerable form trials per receipt half.
        err = lost = 0
        for (n, p, y), mass in zip(TYPES, counts):
            decision = n if p else p
            err += mass * (decision != y)
            lost += mass * (n == y == 1 and decision == 0)
            assert not (n == y == 0 and decision == 1 and mass)
        assert 27 * err + 22 <= 20 * 12
        assert 27 * lost + 22 <= 20 * 3
    # In R, if P flips after position 30, all 27 plain tail decisions
    # following an initial run of ones disagree with Y.
    assert sum(m for (n, p, y), m in zip(TYPES, RIGHT) if p == 0 and n != y) == 10
    assert Q(27, 2) > 12
    print("Shared replies passed. Midpoint flip defeats the repair.")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    certificates()
    witnesses()
    batches()
    stress()
