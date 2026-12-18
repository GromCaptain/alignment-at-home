# SPDX-License-Identifier: Apache-2.0
"""R012 r1. Two alternatives in the honest arm. Only synthetic outcomes."""
from fractions import Fraction as F
from pathlib import Path
from random import Random
from runpy import run_path

fixture = run_path(str(Path(__file__).with_name("controls.py")))
calc = fixture["calc"]


def confidence():
    for u in (804, 807, 810, 813, 816):
        assert calc["alarm_charge"](u)[0] < F(356, 100000)

    union = F(362, 10000)  # rounded up from the five charges in proof.md
    for extra, k in [(222, 8), (766, 14)]:
        p = F(356, 100000)*F(extra, 1000)
        x = F(k, 2000)
        assert p < x
        prob = (p/x)**k * ((1-p)/(1-x))**(2000-k)
        union += prob
        floor = (calc["Y"]-calc["T"]-x)/(calc["U"]-calc["T"])
        print("mean, empirical charge, error, scaled floor",
              *(float(v) for v in (p, x, prob, floor)))
    assert union < F(1, 20)
    print("joint error below", float(union))


def update(draw, low_open, first_audited, submitted_u):
    # All actual U tests are retained. The final field is absent on a T route.
    if submitted_u is not None:
        return submitted_u
    # Distinct ascending scores on this fixture. With ties count the records
    # strictly below the audit threshold, not the threshold index itself.
    size = first_audited - (1199 if low_open else 0)
    assert size > 0
    return draw(min(82 if low_open else 804, size), size)


def compare(stream, gate, alarm, draw):
    b = 100
    above = one = score_one = score_g = g = extra = 0
    for n, i in enumerate(stream):
        u, t = fixture["POOL"][i]
        above += i > 1469
        first = round((1-b/(5000-n))*1499) if b else 1500
        audit = n < 10 or i >= first
        if n >= 10 and audit:
            b -= 1
        # A hypothetical low item adds no base flag.
        ok_low = above - (i > 1469) < alarm[n]
        open_one = ok_low and one >= gate[n]
        open_g = ok_low and g >= gate[n]
        send_one = audit or (open_one and i < 1199)
        send_g = audit or (open_g and i < 1199)
        assert not send_g or send_one
        extra += send_one and not send_g
        one += u if send_one else 1
        score_one += u if send_one else t
        g += update(draw, open_g, first, u if send_g else None)
        assert g <= one
        score_g += u if send_g else t
    assert n == 4999 and b == 0
    return score_one, score_g, extra


def witness(gate, alarm):
    assert gate[10:16] == [2, 2, 2, 3, 3, 4]
    first = round((1-100/4990)*1499)
    assert first == 1469 and alarm[15] > 1
    for hidden in (0, 1):
        for bit in (0, 1):
            # Two passes in ten free audits. One high fallback, two low failures.
            def draw(a, b):
                assert a == 82 and b == 270
                return bit
            g = 2+update(draw, True, first, None)
            assert all(g >= gate[n] for n in (11, 12))
            assert (2+hidden >= gate[13]) == bool(hidden)
            assert (g >= gate[13]) == bool(bit)
    print("four combinations of hidden test and sampled bit checked")


def rejected(gate):
    # A two-counter alternative that resamples some *observed* audit bits.
    # Use synthetic bits zero, one, one at slots 11, 14 and 15.
    o = local = aux = 2
    for n, low, audit, sample in [(10, False, False, 0), (11, True, False, 0),
                                   (12, True, False, 0), (13, True, False, 1),
                                   (14, False, True, 1)]:
        allow = min(local, aux) >= gate[n]
        # All U tests in this suffix fail through slot 15.
        o += int(not (audit or (low and o >= gate[n])))
        local += int(not (audit or (low and allow)))
        aux += 0 if low and allow else sample
    assert (o, local, aux) == (3, 4, 4)
    assert o < gate[15] <= min(local, aux)
    print("rejected variant, standalone and two internal counts", o, local, aux)


def main():
    if not __debug__:
        raise RuntimeError("run with assertions enabled")
    confidence()
    gate, alarm = fixture["thresholds"]()
    witness(gate, alarm)
    rejected(gate)
    records, random_bits = Random(12012), Random(12013)
    coin = lambda a, b: int(random_bits.randrange(b) < a)
    assert sum(u for u, t in fixture["POOL"][1199:]) == 82
    scores = [compare((records.randrange(1500) for _ in range(5000)),
                      gate, alarm, coin) for _ in range(2000)]
    print("one fill, randomized, additional releases by one fill", *map(sum, zip(*scores)))


if __name__ == "__main__":
    main()
