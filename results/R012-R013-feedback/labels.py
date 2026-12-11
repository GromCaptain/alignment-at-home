# SPDX-License-Identifier: Apache-2.0
"""Can an adversary keep both verdicts possible for 11 individual reads?"""
from itertools import combinations
from functools import lru_cache


# One bit per possible complete assignment, preserving all 16 identities.
worlds = list(combinations(range(16), 8))
all_worlds = (1 << len(worlds)) - 1
ones = [0] * 16
reversals = 0
for j, subset in enumerate(worlds):
    for i in subset:
        ones[i] |= 1 << j
    # Try all choices of the prefix rows on which to predict one.
    best = max(sum((i in subset) == bool(plan & (1 << (i//4)))
                   for i in range(16)) for plan in range(16))
    if best > 10:
        reversals |= 1 << j


@lru_cache(16384)
def hold(possible, left):
    if not (possible & reversals and possible & ~reversals):
        return False
    if left == 0:
        return True
    for start in range(0, 16, 4):
        for bit in ones[start:start+4]:
            a, b = possible & bit, possible & ~bit
            if not a or not b:
                continue  # the answer is already forced
            if not (hold(a, left-1) or hold(b, left-1)):
                return False
            break  # unread identities within this row are interchangeable
    return True


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run with assertions enabled")
    assert hold(all_worlds, 11)
    assert not hold(all_worlds, 12)
    print(len(worlds), "assignments,", reversals.bit_count(), "strict reversals")
    print("both verdicts can persist through 11 reads but not through 12")
