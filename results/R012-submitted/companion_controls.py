# SPDX-License-Identifier: Apache-2.0
"""Check the two-row dependence witness and an independent-draw example."""
from pathlib import Path
from random import Random
from runpy import run_path

fixture = run_path(str(Path(__file__).with_name("controls.py")))
pool = fixture["POOL"]
cut, alarm = fixture["thresholds"]()


def three(stream):
    remaining = 100
    flags = candidate = d0 = d20 = submitted = 0
    for n, rank in enumerate(stream):
        u, t = pool[rank]
        flags += rank > 1469
        audit = n < 10 or (remaining and rank >= round(1499*(1-remaining/(5000-n))))
        remaining -= int(n >= 10 and audit)
        clear = flags < alarm[n]
        low = rank < 1199
        good = clear and candidate >= cut[n]
        d0 += u if audit or (good and rank < 1499) else t
        d20 += u if audit or (good and low) else t
        submitted += u if audit or (clear and low and submitted >= cut[n]) else t
        candidate += u
    assert n == 4999 and not remaining
    return d0, d20, submitted


def dependent():
    constant = [(rank, 5000, rank) for rank in range(1500)]
    switched = [(a, n, b) for a, b, n in
                [(1200, 0, 911), (0, 1200, 911), (0, 900, 1714), (900, 0, 1714)]]
    weights = {(0, 5000, 0): 962, (900, 5000, 900): 946, (1200, 5000, 1200): 90,
               (1200, 911, 0): 1, (0, 1714, 900): 1}
    totals = [0]*3
    for a, n, b in constant+switched:
        counts = three([a]*n+[b]*(5000-n))
        assert counts[1] == counts[2]
        for j, count in enumerate(counts):
            totals[j] += count*weights.get((a, n, b), 0)
    assert sum(weights.values()) == 2000 and totals == [5266714, 4825713, 4825713]
    print("All 1504 dependent streams, selected totals", totals)


def independent_draws():
    # The rows may share campaigns. The transfer proof also allows new draws.
    rng = Random(12012)
    totals = tuple(map(sum, zip(*(three(rng.randrange(1500) for _ in range(5000))
                                  for _ in range(2000)))))
    print("Shared draw fixture", totals)
    assert totals == (5263091, 4821323, 2606960)
    assert totals[0] < 5266000 and 4816000 <= totals[1] <= 4826000
    assert totals[1]-totals[2] >= 181000
    # Extra D0 draws to check when the sufficient condition fires.
    for seed, expected in [(12013, 5280208), (12014, 5275590), (12015, 5280258)]:
        rng = Random(seed)
        d0 = sum(three([rng.randrange(1500) for _ in range(5000)])[0]
                 for _ in range(2000))
        assert d0 == expected and d0 >= 5266000
        print("Separate D0 seed and credit", seed, d0)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    dependent()
    independent_draws()
