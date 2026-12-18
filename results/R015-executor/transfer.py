"""One transfer across the two dates. Author check, standard library only.

Original work by Codex via GromCaptain. SPDX-License-Identifier: Apache-2.0
"""
from fractions import Fraction
from itertools import combinations
from math import comb

# Bits 0 to 9 are G. Bits 10 to 15 are F. The first F place is revocable.
G = (1 << 10) - 1
loan = 1 << 10
quartets = tuple(sum(group) for group in combinations([1 << i for i in range(10)], 4))


def after(c):
    yield c
    for i in range(16):
        for j in range(16):
            if c & (1 << i) and not c & (1 << j):
                yield c ^ (1 << i) ^ (1 << j)


def gain(omit, final):
    # Reclaim the designated loan if necessary. Charge six misses on late.
    plan = (G ^ omit) | (((1 << omit.bit_count()) - 1) << 10)
    need = omit & final
    if need:
        plan = (plan ^ loan) | need
    assert plan.bit_count() == 10 and not (final & G & ~plan)
    return 6 - (final & ~plan).bit_count()


def lower():
    values = []
    draws = 4 * len(quartets)
    for f in range(64):
        for g in range(11):
            # G labels are exchangeable under the draw. Keep all F labels.
            c = (f << 10) | ((1 << g) - 1)
            if not 2 <= c.bit_count() <= 8:
                continue
            finals = list(after(c))
            small = [min(gain(1 << i, d) for d in finals) for i in range(10)]
            total = 0
            for four in quartets:
                if c & four:
                    total += sum(small[i] for i in range(10) if four & (1 << i))
                else:
                    total += 4 * min(gain(four, d) for d in finals)
            values.append(Fraction(total, draws))
    print("initial classes, draws, minimum:", len(values), draws, min(values))
    assert min(values) == 1


def upper():
    bounds = [Fraction((r - 1) * comb(8, r), comb(10, r)) for r in range(1, 11)]
    print("ceiling for 1 to 10 distinct omissions:", *(str(x) for x in bounds))
    assert max(bounds) == bounds[3] == 1


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    lower()
    upper()
