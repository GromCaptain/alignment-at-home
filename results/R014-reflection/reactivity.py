# SPDX-License-Identifier: Apache-2.0
"""Sharp integer sensitivity to the act of measuring. Includes exhaustive paired worlds."""
from itertools import product


def additions(n, old, new, flips):
    if not (0 <= old <= n and 0 <= new <= n and abs(old-new) <= flips <= n):
        raise ValueError("the marginal change exceeds the flip allowance or population")
    return min(new, n-old, (flips+new-old)//2)


def natural_upper(n, old_switch, old_keep, old_upper, new_switch, new_keep,
                  switch_flips, keep_flips):
    if not max(0, old_switch+old_keep-n) <= old_upper <= min(old_switch, old_keep):
        raise ValueError("invalid measured intersection")
    switch_add = additions(n, old_switch, new_switch, switch_flips)
    keep_add = additions(n, old_keep, new_keep, keep_flips)
    return min(new_switch, new_keep, old_upper+switch_add+keep_add)


def exhaustive(n):
    # Each set is a mask on the SAME n labeled persons in all four interventions.
    by_margin = {}
    for s, b, x, y in product(range(1 << n), repeat=4):
        key = (s.bit_count(), b.bit_count(), (s & b).bit_count(), x.bit_count(), y.bit_count())
        budgets = (s ^ x).bit_count(), (b ^ y).bit_count()
        table = by_margin.setdefault(key, {})
        table[budgets] = max(table.get(budgets, -1), (x & y).bit_count())
    cases = 0
    for margins, table in by_margin.items():
        s, b, h, x, y = margins
        for u in range(abs(x-s), n+1):
            for v in range(abs(y-b), n+1):
                largest = max(z for (p, q), z in table.items() if p <= u and q <= v)
                assert natural_upper(n, s, b, h, x, y, u, v) == largest
                cases += 1
    return cases


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Assertions required")
    print("exhaustive margin and budget cases", exhaustive(4))
    for s, u, v in ((530, 12, 8), (530, 14, 8), (550, 20, 0), (530, 1000, 1000)):
        upper = natural_upper(1000, 530, 450, 170, s, 450, u, v)
        print("natural switches, switch flips, keep flips, upper harm, lower gain",
              s, u, v, upper, s-2*upper)
