"""Enumerative code for one frozen handoff, conditional on H and K.
SPDX-License-Identifier: Apache-2.0
"""
from itertools import product
from math import comb

STATES = ("open", "append", "seal")


def blocks(h, k, alphabet=3):
    assert h >= 0 and k >= 1
    for j in range(min(h, k) + 1):
        # A full pending set must contain the last issued ID.
        fixed = int(j == k)
        yield j, comb(h - fixed, j - fixed) * alphabet**j


def width(h, k, alphabet=3):
    return (sum(size for _, size in blocks(h, k, alphabet)) - 1).bit_length()


def encode(h, k, entries):
    ids = sorted(entries)
    j = len(ids)
    assert j <= k and all(1 <= i <= h for i in ids)
    assert j < k or ids[-1] == h
    offset = sum(size for count, size in blocks(h, k) if count < j)
    variable = ids[:-1] if j == k else ids
    rank = sum(comb(i-1, r) for r, i in enumerate(variable, 1))
    digits = sum(STATES.index(entries[i]) * 3**r for r, i in enumerate(ids))
    return offset + rank * 3**j + digits


def decode(h, k, value):
    if value < 0:
        raise ValueError("negative code")
    for j, size in blocks(h, k):
        if value < size:
            break
        value -= size
    else:
        raise ValueError("unused code")
    rank, digits = divmod(value, 3**j)
    ids = [h] if j == k else []
    limit = h - int(j == k)
    for r in range(j - int(j == k), 0, -1):
        lo, hi = r-1, limit
        while hi - lo > 1:
            mid = (lo + hi) // 2
            if comb(mid, r) <= rank:
                lo = mid
            else:
                hi = mid
        ids.append(lo + 1)
        rank -= comb(lo, r)
        limit = lo
    assert rank == 0
    return {i: STATES[digits // 3**r % 3] for r, i in enumerate(reversed(ids))}


def reachable(h, k):
    # Build pending masks from actual grant and receipt steps. All pending
    # statuses can be chosen by withholding receipts at the final cut.
    masks = {0}
    for i in range(h):
        fresh = {m | (1 << i) for m in masks if m.bit_count() < k}
        masks = set()
        while fresh:
            m = fresh.pop()
            if m not in masks:
                masks.add(m)
                fresh.update(m ^ (1 << b) for b in range(i+1) if m >> b & 1)
    for m in masks:
        ids = [b+1 for b in range(h) if m >> b & 1]
        for values in product(STATES, repeat=len(ids)):
            yield dict(zip(ids, values))


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O")
    cases = 0
    for h in range(8):
        for k in range(1, 10):
            seen = set()
            for entries in reachable(h, k):
                code = encode(h, k, entries)
                assert code not in seen and decode(h, k, code) == entries
                seen.add(code)
            assert seen == set(range(sum(size for _, size in blocks(h, k))))
            cases += len(seen)
    print("round trips", cases)
    for k in (1, 2, 10, 100):
        h = 1_000_000
        entries = {i: STATES[i % 3] for i in range(h-k+1, h+1)}
        assert decode(h, k, encode(h, k, entries)) == entries
        print("K, relaxed lower bits, exact strict bits", k, width(h, k, 2), width(h, k))
