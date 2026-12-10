# SPDX-License-Identifier: Apache-2.0
"""Sharp bounds for optional ordered occupation records, versus enumeration."""
from itertools import product
from pathlib import Path
import runpy


def latest(records, cut, lane, k, duration):
    # best[r] is the largest possible first finish of r packed occupations.
    # best[0] is a sentinel allowing the first chosen interval to end at cut.
    best = [cut+duration] + [None]*(k)
    for release, cap, lanes in reversed(records):
        if lane not in lanes:
            continue
        for r in range(k, 0, -1):
            if best[r-1] is None:
                continue
            f = min(cap, best[r-1]-duration)
            if f-duration >= release and (best[r] is None or f > best[r]):
                best[r] = f
    return best[1:]


def reconstruct(records, cut, first, d, j, k, duration):
    fs = [latest(records, cut, a, k, duration) for a in range(2)]
    out = []
    for a in range(2):
        f = fs[1-a][0]
        cross = f+d if 1-a in first and f is not None else 0
        row = tuple(0 if f is None else f+j+d*(a in first) for f in reversed(fs[a]))
        out.append((cross, *row))
    return tuple(out)


def histories(records, start, cut, duration):
    if not records:
        yield ()
        return
    (release, cap, lanes), *tail = records
    yield from histories(tail, start, cut, duration)
    for s in range(max(start, release), min(cut, cap)):
        for f in range(s+duration, min(cut, cap)+1):
            for a, w, rest in product(lanes, (0, 1), histories(tail, f, cut, duration)):
                yield ((s, f, a, w),) + rest


def main():
    m = runpy.run_path(str(Path(__file__).with_name('memory.py')))
    options = [(0, 2, (0,)), (1, 4, (1,)), (0, 5, (0, 1)), (3, 5, (0,))]
    cut = 4
    count = 0
    for records, duration in product(product(options, repeat=3), (1, 2)):
        pasts = list(set(histories(records, 0, cut, duration)))
        for first, d, j, k in product([(0,), (0, 1)], (1, 3), (0, 2), (1, 2, 3)):
            possible = [m['run'](m['empty'](k), p, first, d, j) for p in pasts]
            exact = m['join']([st for st in possible if st is not None])
            found = reconstruct(records, cut, first, d, j, k, duration)
            assert exact == found
            count += 1
    print(count, "optional record families")
    # Both caps can be true individually but two serial occupations ending
    # by 10 must put the first finish at or before 7 for duration >= 3.
    records = [(0, 10, (0,))]*2
    assert reconstruct(records, 10, (0,), 2, 4, 2, 3) == ((0, 13, 16), (12, 0, 0))
    print("two caps of 10: first L at 13, second at 16, R at 12")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    main()
