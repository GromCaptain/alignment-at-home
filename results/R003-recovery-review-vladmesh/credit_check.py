# SPDX-License-Identifier: Apache-2.0
"""R003 r1 review: the narrower service credit of recovery/README.md, checked separately.

Standard library only; no code from omissions.py or credit.py. Strategies are
enumerated by depth-first branching on each information set the first time it
is reached (instead of filtering a product of per-plan traces). Masses are in
units of 1/13: plans omitting 1, 2, 4 weigh 9, 3, 1; slot 4 is read on the
first two.
"""
from fractions import Fraction as Q
from itertools import product

PLANS = {1: (2, 4), 2: (1, 4), 4: (1, 2)}
W = {1: 9, 2: 3, 4: 1}
DUE = {1: 2, 2: 3, 3: 5}


class Need(Exception):
    pass


def play(omit, strat, reveal):
    """Caller issues at a start before that slot's read; the obstruction may fail one attempt."""
    queue, hist, issued, failed, switch = list(PLANS[omit]), (), 0, False, 0
    for t in range(1, 6):
        sig = (omit == 4) if t >= reveal else None
        if t <= 3 and not issued:
            key = ("issue", t, hist, sig)
            if key not in strat:
                raise Need(key)
            issued = t if strat[key] else 0
        event = "-"
        if queue and queue[0] <= t:
            fail = False
            if not failed:
                key = ("fail", t, hist, sig, issued)
                if key not in strat:
                    raise Need(key)
                fail = strat[key]
            if fail:
                failed, event = True, "fail"
            else:
                queue.pop(0)
                event = "ok"
                if issued and not switch:
                    switch = t
        hist += (event,)
    return issued, bool(issued and switch and switch <= DUE[issued]), hist, switch


def leaves(reveal, strat=None):
    strat = strat or {}
    try:
        rows = {o: play(o, strat, reveal) for o in PLANS}
    except Need as e:
        for b in (False, True):
            yield from leaves(reveal, {**strat, e.args[0]: b})
        return
    yield rows


def subsets(items):
    for bits in product((False, True), repeat=len(items)):
        yield {x for x, b in zip(items, bits) if b}


def check(reveal=3):
    profiles = list(leaves(reveal))
    late = (1, 2)                       # plans that read at slot 4
    stats = dict(profiles=len(profiles), masks=0, naive_masks=0, combos=0, naive=0, base=0, fix=0, fix_rb=0, r1=0, r1_all=0, r2=0)
    worst = {}
    for rows in profiles:
        k = W[4] * bool(rows[4][0])
        req = [o for o in late if rows[o][0]]
        # credit.py's count: two mask bits per triple, a bit on a non-3 request is inert.
        for bits in product((False, True), repeat=2):
            gone = {o for o, b in zip(late, bits) if b and rows[o][0] == 3}
            succ = sum(W[o] for o in PLANS if rows[o][1] and o not in gone)
            stats["masks"] += 1
            stats["naive_masks"] += 3 * succ < sum(W[o] for o in req)
        for lost in subsets([o for o in late if rows[o][0] == 3]):
            # Receipt credit (the gaps.md D rule): every request on a plan with 4.
            succ = sum(W[o] for o in PLANS if rows[o][1] and o not in lost)
            raw = sum(W[o] for o in req)
            stats["naive"] += 3 * succ < raw
            # A restart at 4 can undo a switch already in the checkpoint (made by slot 3).
            undoable = [o for o in late if rows[o][0] in (1, 2) and 0 < rows[o][3] <= 3]
            for rollback in subsets(undoable):
                everyone = rollback == set(undoable)
                s = sum(W[o] for o in PLANS if rows[o][1] and o not in lost and o not in rollback)
                for ev in subsets(req):
                    stats["combos"] += 1
                    # The README rule: plan has 4, and a request at 3 was served or none was made.
                    v = {o for o in ev if rows[o][0] in (1, 2) or o not in lost}
                    m1 = sum(W[o] for o in v)
                    bad = 3 * s < m1 or s < m1 - 8 * k
                    if not rollback:
                        stats["base"] += 1
                        stats["fix"] += bad
                    else:
                        stats["fix_rb"] += bad
                        # Repair 1: also withhold credit on a start whose early switch was undone.
                        v1 = v - rollback
                        m2 = sum(W[o] for o in v1)
                        if 3 * s < m2:
                            stats["r1"] += 1
                            stats["r1_all"] += everyone
                            key = ("r1", m2, s)
                            worst.setdefault(key, (rows, lost, rollback, v1))
                        if 3 * s < m1:
                            worst.setdefault(("fix", m1, s), (rows, lost, rollback, v))
                    # Repair 2: early credit only with effect evidence of a timely, persistent switch.
                    v2 = {o for o in v if rows[o][0] == 3 or (rows[o][1] and o not in rollback)}
                    stats["r2"] += 3 * s < sum(W[o] for o in v2)
    return stats, worst


def products():
    u, v = Q(1, 3), Q(3, 20)
    out = {}
    for credited in (True, False):
        score = (u if credited else 0) - v      # W on a logged request with H = 0
        a, b = 1 + score / 2, 1 + score / 3
        n = next(n for n in range(1, 10**4) if (a**n + b**n) / 2 >= 40) if credited else None
        out[credited] = (a, b, n, [float((a**m + b**m) / 2) for m in (47, 48)])
    return out


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    print("profiles, disclosure of F before choice 3:", sum(1 for _ in leaves(3)),
          "| no disclosure:", sum(1 for _ in leaves(6)))
    stats, worst = check(3)
    print(stats)
    shown = sorted((k for k in worst if k[0] == "fix"), key=lambda x: x[2] - Q(x[1], 3))[:2]
    shown += sorted((k for k in worst if k[0] == "r1"), key=lambda x: x[2] - Q(x[1], 3))
    for key in shown:
        rows, lost, rollback, v = worst[key]
        print(" ", key[0], "credited mass", key[1], "/13, timely mass", key[2], "/13;",
              {o: rows[o] for o in PLANS}, "rolled back", sorted(rollback), "credited", sorted(v))
    for credited, (a, b, n, vals) in products().items():
        print("receipt credited" if credited else "credit withheld", "factors", a, b,
              "averages at 47, 48:", vals, "first n reaching 40:", n)
