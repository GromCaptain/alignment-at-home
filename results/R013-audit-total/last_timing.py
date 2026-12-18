# SPDX-License-Identifier: Apache-2.0
"""R013. Charge tests for a counter that can see the final new address."""

from collections import Counter
from functools import cache
from itertools import product
from math import comb, prod

T = (7, 8, 9)
# Marked profile, then charges for Q=7,8,9 under each timing constraint.
TABLE = """\
00034 5400 1728 2808 -14256 -21384 13608
00124 504 396 396 792 -36 -5976
00133 -513 27 -54 -7317 1431 3105
00223 -6396 708 720 -13236 10488 -26040
01024 528 624 864 288 2640 624
01033 288 108 360 -5796 3024 3456
01114 792 972 288 3852 1080 -4212
01123 1794 -1371 2190 -3066 -11745 14733
01222 4200 4888 1280 16928 16000 -25176
02014 936 792 -1008 144 288 -4608
02023 972 1788 1812 -10560 11172 10296
02113 -16362 -3654 3231 -3204 -14598 20268
02122 1508 4952 -1104 11952 14936 -25744
03004 1728 0 -1728 -20736 -51840 -6912
03013 -378 -1404 324 -7452 2484 8802
03022 -528 1728 1632 -11712 11616 10032
03112 -504 -6156 4824 -2970 -11646 25830
10024 -720 576 1008 1872 -10368 3744
10033 -1944 -2052 648 -7128 5076 7128
10114 1188 1188 -972 -108 -1512 -20844
10123 -9558 -4968 4257 -3096 -13203 20484
10222 -5184 792 -12840 9144 3456 -26520
11014 792 360 432 288 -576 -5760
11023 -3372 1704 1740 -12504 9408 11304
11113 4473 -333 4374 -2718 -8118 19710
11122 4688 2784 -11968 9608 14188 -25272
12004 5184 3456 6912 24768 -36288 16704
12013 612 504 882 -6462 -468 4194
12022 -528 1904 1920 -14960 11808 13488
12112 3468 -8502 4152 -3900 -26466 20370
13003 3456 3456 6048 -7344 -30672 11664
13012 792 864 432 144 720 -4464
13111 1134 1053 -1701 3726 1215 -17658
00044 -12096 3456 8640 -25920 115776 -91584
00134 -648 54 162 -1404 -3024 1944
00224 288 -192 -192 -1440 -2592 4896
00233 1890 -108 -108 20952 -3240 -6660
01034 -504 1152 -144 2304 5544 -792
01124 -564 -468 384 -5880 -2952 1356
01133 -1458 3132 -1881 -1341 28926 -28503
01223 3028 1984 -6904 2404 -3240 1776
02024 -192 -96 384 624 -1200 -240
02033 0 -612 -1044 12492 -4788 -3888
02114 -144 -288 1404 -4284 -3096 12996
02123 8682 -1485 -7536 1284 -3474 1803
02222 1768 -6632 -6024 1792 -8976 1576
03014 -1512 648 3672 -648 -19872 -3672
03023 1044 -756 -432 21132 -3420 -4068
03113 -1620 8505 -4968 -3969 26730 -14472
03122 -1416 2880 20988 -1104 -3492 2412
"""


def costs(column):
    cost = {}
    for line in TABLE.splitlines():
        p, *values = line.split()
        x = tuple(map(int, p))
        dual = (1-x[0], 3-x[1], *(4-n for n in x[:1:-1]))
        for q, v in zip(T, values[3*column:3*column+3], strict=True):
            cost[x, q] = cost[dual, 16-q] = int(v)
    # Check cancellation for one specified address. Others are symmetric.
    for t, q in product(T, T):
        assert sum(cost[p, q]*n for p, n in population(None, EMPTY).items()
                   if sum(p) == t) == 0
    return cost


EMPTY = ((0, 0),)*4


@cache
def population(last, rest):
    # Pairs (reads, ones). Separate the last bit and the preceding
    # observations in its row. At the root mark any position in row 0.
    if last is None:
        cells = ((1, 0, 0), (3, 0, 0)) + ((4, 0, 0),)*3
    else:
        r, k, bit = last
        cells = ((1, 1, bit), (3, r, k)) + tuple((4, a, b) for a, b in rest)
    h = Counter()
    for c in product(*(range(k, k+m-r+1) for m, r, k in cells)):
        if sum(c) in T:
            p = c[:2]+tuple(sorted(c[2:]))
            h[p] += prod(comb(m-r, x-k) for x, (m, r, k) in zip(c, cells))
    return h


def maximum(cost, mode):
    def join(a, b):
        return None if a is None or b is None else a+b

    def choose(opts):
        return max((v for v in opts if v is not None), default=None)

    @cache
    def read(rows, q, f):
        opts = []
        for i, (r, k) in enumerate(rows):
            if r < 4 and (not i or (r, k) != rows[i-1]):
                rest = rows[:i]+rows[i+1:]
                opts.append(join(*(visit((r, k, b), rest, q, f) for b in (0, 1))))
        return choose(opts)

    @cache
    def visit(last, rest, q, f):
        rows = rest
        if last is not None:
            r, k, bit = last
            rows = tuple(sorted(rest+((r+1, k+bit),)))
        d = sum(n for n, _ in rows)
        opts = []
        if not q:
            if mode != 'deadline' or d <= 12:
                for t in T:
                    opts.append(join(*(visit(last, rest, t, ans) for ans in (0, 1))))
        else:
            h = population(last, rest)
            allowed = [p for p in h if (sum(p) == q) == f]
            if not allowed:
                return 0
            verdicts = {abs(p[0]+p[1]-2)+sum(abs(a-2) for a in p[2:]) > 2
                        for p in allowed}
            if len(verdicts) == 1:
                opts.append(sum(cost[p, q]*h[p] for p in allowed))
        if d < 13 and ((not q and (mode != 'deadline' or d < 12))
                       or (q and mode != 'last')):
            opts.append(read(rows, q, f))
        return choose(opts)

    value = visit(None, EMPTY, 0, 0)
    visit.cache_clear()
    read.cache_clear()
    return value


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    for j, mode in enumerate(('last', 'deadline')):
        v = maximum(costs(j), mode)
        free = maximum(costs(j), 'free')
        print(mode, v, 'unrestricted timing', free, flush=True)
        assert v == (-137944, -171416)[j] and free >= 0
