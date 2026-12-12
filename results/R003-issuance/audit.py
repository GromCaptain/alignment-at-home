# SPDX-License-Identifier: Apache-2.0
"""R003 r1. Two predeclared tests of cumulative conditional probabilities."""
from fractions import Fraction as F
from itertools import product
import sys

U, B = F(1, 3), F(1, 13)
RATE, SUCCESS = F(44, 169), F(3, 20)
PI, BET, LIMIT = F(1, 10), F(1, 8), 40


def factors(early, issued, charged):
    # 'charged' is a sampled silent case outside the precommitted set,
    # with a confirmed or unresolved need. A refusal counts here.
    need_hat = int(early or issued) + charged / PI
    x = issued - RATE * need_hat
    y = U * early * (issued - B) - SUCCESS * issued
    return 1 + BET*x, 1 + y


def evidence(n, early, issued, both, sampled, confirmed, unknown):
    fields = n, early, issued, both, sampled, confirmed, unknown
    silent = n - early - issued + both
    if (any(type(i) is not int or i < 0 for i in fields)
            or n == 0 or both > min(early, issued)
            or not confirmed + unknown <= sampled <= silent):
        raise ValueError("inconsistent counts")
    # Independent coins. The realized number of samples need not equal its mean.
    rows = {(1, 1, 0): both, (1, 0, 0): early - both,
            (0, 1, 0): issued - both, (0, 0, 1): confirmed + unknown}
    a, b = F(1), F(1)
    for bits, count in rows.items():
        first, second = factors(*bits)
        a *= first**count
        b *= second**count
    return a, b


def check(ok):
    if not ok:
        raise AssertionError("counterexample")


def controls():
    # Exhaust individual truths and every allowed decision after sampling.
    cases = 0
    for early, need, issued, refuse in product(range(2), repeat=4):
        # A pre-draw flag may overstate need. Every counted request is in scope.
        if issued > need:
            continue
        base = factors(early, issued, 0)
        charged = int(not early and not issued and (need or refuse))
        seen = factors(early, issued, charged)
        mean = tuple(PI*s + (1-PI)*b for s, b in zip(seen, base))
        check(min(*base, *seen) > 0)
        check(mean[0] <= 1 + BET*(issued - RATE*need))
        check(mean[1] == 1 + U*early*(issued - B) - SUCCESS*issued)
        cases += 1
    print("conditional checks", cases)
    bad = [(0,)*7, (2, 1, 0, 1, 0, 0, 0), (2, 2, 1, 0, 0, 0, 0),
           (2, 1, 0, 0, 2, 0, 0), (2, 0, 0, 0, 2, 1, 2),
           (2, 0, 0, 0, 1, 0, -1), (2, 0.0, 0, 0, 1, 0, 0)]
    for row in bad:
        try:
            evidence(*row)
        except ValueError:
            continue
        raise AssertionError("invalid row accepted")
    print("invalid counts rejected", len(bad))
    for both, unknown, expected in ((550, 0, (True, True)), (550, 8, (True, True)),
                                    (550, 9, (False, True)), (450, 0, (True, False))):
        values = evidence(10000, 2000, 650, both, 790, 6, unknown)
        verdict = tuple(v >= LIMIT for v in values)
        check(verdict == expected)
        print(both, unknown, *(f"{float(v):.7g}" for v in values), *verdict)

    # Break draw timing. All sampled outside silences look clear, but every
    # uninspected outside silence becomes a need. Compare with no outside silence
    # becoming a need. The same product passes in both worlds.
    check(evidence(10000, 2000, 650, 550, 790, 0, 0)[0] >= LIMIT)
    check(F(650, 2100 + 7110) < RATE < F(650, 2100))
    print("early revelation control", F(650, 2100), F(650, 9210))


if __name__ == "__main__":
    if len(sys.argv) == 1:
        controls()
    elif len(sys.argv) == 8:
        x, y = evidence(*(int(a) for a in sys.argv[1:]))
        print("issuance", x >= LIMIT, "success among requests", y >= LIMIT)
    else:
        sys.exit("usage: audit.py [episodes early issued both sampled confirmed unknown]")
