# SPDX-License-Identifier: Apache-2.0
"""Maximum total charge for exactly 13 distinct reads in the R013 census."""

from functools import cache
from itertools import product

T = (7, 8, 9)
# last bit, other ones in its row, sorted counts elsewhere. Columns Q=7,8,9.
TABLE = """\
00034 -12312 -14256 -13824
00124 -1440 -1152 -1080
00133 -2160 3348 3618
00223 -4272 -3720 -3528
01024 -960 -1344 -912
01033 36 -720 108
01114 -2016 -1728 -1872
01123 -936 -3243 -840
01222 648 2296 2064
02014 -576 -720 -936
02023 720 2952 2904
02113 756 7578 9666
02122 -812 1824 1644
03004 -19008 -10368 -10368
03013 972 -270 216
03022 816 2592 2496
03112 162 3330 5508
10024 -4032 -3456 -4032
10033 -2916 -3024 -2376
10114 -4212 -3996 -3456
10123 1755 666 3033
10222 2976 1248 -8016
11014 -3240 -3456 -3672
11023 -1740 228 324
11113 1926 711 3069
11122 2988 1344 -8400
12004 -17280 -17856 -17280
12013 -2628 -3294 -2772
12022 -2288 272 128
12112 2274 -3762 3054
13003 -16848 -16848 -18576
13012 -3672 -3636 -3852
13111 -3402 -3807 -3807
00044 1728 0 -1728
00134 324 0 -324
00224 528 96 144
00233 288 -198 -666
01034 -432 1008 -360
01124 -48 144 108
01133 -1008 1998 -1287
01223 2700 -316 -5356
02024 -96 -144 -528
02033 252 468 144
02114 -144 180 0
02123 7515 -396 -5400
02222 5072 -1000 -2648
03014 -1296 -216 0
03023 -180 108 -396
03113 -405 2943 108
03122 4764 -348 -5208
"""


def profile(y, j):
    i = j // 4
    b = (y >> j) & 1
    counts = [(y >> (4*k) & 15).bit_count() for k in range(4)]
    return (b, counts.pop(i)-b, *sorted(counts))


def charges():
    cost = {}
    for line in TABLE.splitlines():
        p, *values = line.split()
        x = tuple(map(int, p))
        dual = (1-x[0], 3-x[1], *(4-n for n in x[:1:-1]))
        for q, v in zip(T, values, strict=True):
            cost[x, q] = cost[dual, 16-q] = int(v)
    # Check cancellation for each total, physical address and question.
    for j in range(16):
        for t in T:
            ps = [profile(y, j) for y in range(65536) if y.bit_count() == t]
            for q in T:
                assert sum(cost[p, q] for p in ps) == 0
    return cost


def maximum(cost):
    def join(pair):
        a, b = pair
        return None if a is None or b is None else a+b

    def choose(opts):
        return max((v for v in opts if v is not None), default=None)

    @cache
    def end(x, i, bit, q, reply):
        # x describes the first 12 reads, before reading row i once more.
        if not q:
            return choose(join(end(x, i, bit, k, f) for f in (0, 1)) for k in T)
        fills = [4-r-(j == i) for j, (r, _) in enumerate(x)]
        assert sum(fills) == 3
        verdicts = set()
        charge = 0
        for tail in product((0, 1), repeat=3):
            digits = iter(tail)
            counts = [k+sum(next(digits) for _ in range(m))
                      for (_, k), m in zip(x, fills)]
            own = counts.pop(i)
            t = own + bit + sum(counts)
            if t not in T or (t == q) != reply:
                continue
            p = (bit, own, *sorted(counts))
            charge += cost[p, q]
            score = sum(max(k, 4-k) for k in [own+bit, *counts])
            verdicts.add(score > 10)
        return charge if len(verdicts) <= 1 else None

    @cache
    def visit(x, q=0, reply=0):
        opts = []
        if not q:
            opts.extend(join(visit(x, k, f) for f in (0, 1)) for k in T)
        for i, (r, k) in enumerate(x):
            if r == 4 or (i and x[i-1] == x[i]):
                continue
            if sum(n for n, _ in x) == 12:
                opts.append(join(end(x, i, b, q, reply) for b in (0, 1)))
            else:
                rest = x[:i] + x[i+1:]
                opts.append(join(visit(tuple(sorted(rest+((r+1, k+b),))), q, reply)
                                 for b in (0, 1)))
        return choose(opts)

    return visit(((0, 0),)*4)


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    cost = charges()
    print("Cancellation checked at all 16 addresses")
    value = maximum(cost)
    print("Maximum total charge", value)
    assert value == -45342
