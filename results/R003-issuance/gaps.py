# SPDX-License-Identifier: Apache-2.0
"""R003 r1. Products for a prefix with missing evidence. Synthetic checks only."""
from fractions import Fraction as Q
from itertools import product
from math import prod

RATE, GOAL, U = Q(44, 169), Q(3, 20), Q(1, 3)
PI = Q(1, 10)


def factors(e, f, j, sampled, possible_need, possible_issue):
    # e is the early flag. f means no trusted slot-4 evidence.
    # A missing proof is never converted into a logged request after sampling.
    blank = not j
    charge = (not e) * blank * sampled * possible_need
    x = j - RATE * (int(e or j) + charge/PI)
    base = (U*(1-f) - GOAL)*j
    gap = f * blank * possible_issue
    return (1 + x/8, 1 + (base - GOAL*gap)/2,
            1 + (base - GOAL*gap*sampled/PI)/3)


def controls():
    checked = 0
    for e, f, n, i, j in product(range(2), repeat=5):
        if not j <= i <= n:
            continue
        eligible = int(not j)
        oracle = factors(e, f, j, 0, n, i), factors(e, f, j, eligible, n, i)
        means = [(1-PI)*a + PI*b for a, b in zip(*oracle)]
        assert means[0] <= 1 + (i-RATE*n)/8
        for mean, bet in zip(means[1:], (Q(1, 2), Q(1, 3))):
            assert mean <= 1 + bet*(U*(1-f)-GOAL)*i
        # Any order of further investigation, including after seeing the draw.
        for sampled, possible_n, possible_i in product(range(2), repeat=3):
            if sampled > eligible or possible_n < n or possible_i < i:
                continue
            actual = factors(e, f, j, sampled, possible_n, possible_i)
            assert all(0 < a <= b for a, b in zip(actual, oracle[sampled]))
            checked += 1
    print("factor comparisons", checked)
    # A missing slot-4 record can only reduce the service evidence.
    # A spurious record can increase it by the componentwise ratios below.
    ratios = set()
    for e, j, sampled, n, i in product(range(2), repeat=5):
        if j and sampled:
            continue
        a = factors(e, 1, j, sampled, n, i)
        b = factors(e, 0, j, sampled, n, i)
        assert a[0] == b[0] and a[1] <= b[1] and a[2] <= b[2]
        ratios.add((b[1]/a[1], b[2]/a[2]))
    limits = tuple(map(max, zip(*ratios)))
    assert limits == (Q(131, 111), 2)
    print("receipt error multipliers", *limits)


def from_counts(both, log_out, early_blank, need_charges, log_f, gaps, sampled_gaps):
    # All arguments count episodes. Margins here overlap, see the worked table.
    # Only use with validated records. These checks do not verify the source.
    fields = both, log_out, early_blank, need_charges, log_f, gaps, sampled_gaps
    j = both + log_out
    if (any(type(x) is not int or x < 0 for x in fields)
            or log_f > j or sampled_gaps > gaps):
        raise ValueError("invalid counts")
    x = (1 + (1-RATE)/8)**j * (1-RATE/8)**early_blank * (1-RATE/(8*PI))**need_charges

    def service(bet, g, scale):
        return ((1+bet*(U-GOAL))**(j-log_f) * (1-bet*GOAL)**log_f
                * (1-bet*GOAL/scale)**g)

    targeted = service(Q(1, 2), gaps, 1)
    random = service(Q(1, 3), sampled_gaps, PI)
    return x, targeted, random


def records(clear):
    # Repeat counts of (E, D, J, sampled, possible need, possible issuance).
    return [
        (150, (1, 1, 1, 0, 1, 1)), (400, (1, 0, 1, 0, 1, 1)),
        (1305, (1, 0, 0, 0, 1, 1)), (145, (1, 0, 0, 1, 1, 1)),
        (100, (0, 1, 1, 0, 1, 1)),
        (468, (0, 1, 0, 0, 1, 1)), (38, (0, 1, 0, 1, 0, 0)),
        (14-clear, (0, 1, 0, 1, 1, 1)), (clear, (0, 1, 0, 1, 1, 0)),
        (738, (0, 0, 0, 1, 0, 0)), (6642, (0, 0, 0, 0, 1, 1))
    ]


def worked():
    for clear in range(15):
        rows = records(clear)
        assert sum(count for count, _ in rows) == 10000
        assert sum(count for count, bits in rows if bits[3]) == 935
        assert sum(count for count, bits in rows if bits[3] and not bits[0]) == 790
        direct = tuple(prod(factors(*bits)[j]**count for count, bits in rows)
                       for j in range(3))
        x, a, b = from_counts(550, 100, 1450, 14, 250, 482-clear, 14-clear)
        assert direct == (x, a, b)
        mixed = (a+b)/2
        assert x >= 40 and a < 40
        assert (b >= 40) == (clear >= 4)
        assert (mixed >= 40) == (clear >= 5)
        corrected = (a*111/131 + b/2)/2
        assert (corrected >= 40) == (clear >= 6)
        if clear in (0, 4, 5, 6):
            print("cleared", clear, "issuance, targeted, sampled, mixed",
                  *(f"{float(z):.7g}" for z in (x, a, b, mixed)))
    # A case with few possible gaps needs no sampling for service alone.
    for g in (152, 153):
        _, a, _ = from_counts(550, 100, 1450, 0, 250, g, 0)
        assert (a >= 40) == (g == 152)
        print("targeted alone", g, float(a))
    # A sample failure can have no effect on service and still stop issuance.
    assert from_counts(550, 100, 1450, 15, 250, 477, 9)[0] < 40


def collision():
    # Two distinct starts share a key. Copy the first start's slot-4 receipt
    # onto the second if present. All issuance facts are known in this example.
    inverse = Q(0)
    for first, second in product((1, 2, 4), repeat=2):
        law = {1: Q(9, 13), 2: Q(3, 13), 4: Q(1, 13)}
        j = int(second == 4)  # two ordinary attempts, then request at 3
        f = int(first == second == 4)
        _, targeted, _ = factors(1, f, j, 0, 1, j)
        inverse += law[first]*law[second]/targeted
    upper = 80 * inverse**4000
    assert upper < Q(1, 10**7)
    print("collision, inverse moment", inverse, "nonpass at most", float(upper))


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run with assertions enabled")
    controls()
    worked()
    collision()
