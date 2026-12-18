# SPDX-License-Identifier: Apache-2.0
"""R003 r1. Enumerate physical traces and check the missing-request examples."""
from fractions import Fraction as Q
from itertools import product
from typing import NamedTuple

OMIT = (1, 2, 4)
WEIGHT = (9, 3, 1)
DUE = {1: 2, 2: 3, 3: 5}


class Trace(NamedTuple):
    issue: int
    success: bool
    visible: tuple
    choices: dict


def run(omit, issue, failure, reveal=6):
    """0 means no request or no failure. Otherwise failure is an attempt ordinal."""
    plan = [slot for slot in OMIT if slot != omit]
    attempts = 0
    history = ()
    choices = {}
    switch = 0
    for t in range(1, 6):
        signal = omit == 4 if t >= reveal else None
        if t <= 3 and not 0 < issue < t:
            choices["issue", signal, history] = issue == t
        current = 0 < issue <= t
        event = "-"
        if plan and plan[0] <= t:
            attempts += 1
            if failure == attempts:
                event = "failed"
            else:
                plan.pop(0)
                event = "changed" if current else "ordinary"
                if current and not switch:
                    switch = t
            # The obstruction sees the attempt, without its result or the plan.
            if "failed" not in history:
                choices["fail", signal, history, issue if current else 0] = event == "failed"
        history += (event,)
    assert not plan and 2 <= attempts <= 3
    assert history.count("failed") == int(failure != 0)
    assert (history[3] == "-") == (omit == 4)
    return Trace(issue, bool(switch and switch <= DUE[issue]), history, choices)


def compatible(rows):
    decisions = {}
    for row in rows:
        for key, value in row.choices.items():
            if decisions.setdefault(key, value) != value:
                return False
    return True


def outcomes(reveal=6):
    # Generate each private plan's possibilities separately. Only combine rows
    # whose actions agree at every information set they share.
    candidates = [[run(o, i, f, reveal) for i in range(4) for f in range(3)]
                  for o in OMIT]
    points = set()
    count = 0
    for rows in product(*candidates):
        if compatible(rows):
            count += 1
            m = sum(w for w, r in zip(WEIGHT[:2], rows[:2]) if r.issue)
            k = int(bool(rows[2].issue))
            s = sum(w for w, r in zip(WEIGHT, rows) if r.success)
            points.add((m, k, s))
    return count, points


def boundary():
    count, points = outcomes()
    print("compatible triples, distinct points", count, len(points))
    # Integer masses out of 13. Four corners and two lower faces suffice.
    assert (count, len(points)) == (222, 15)
    assert all(3*s >= m and s >= m-8*k for m, k, s in points)
    assert {(0, 0, 0), (0, 1, 0), (12, 0, 12), (12, 1, 4)} <= points
    delayed, late = outcomes(3)
    print("disclose at 3", delayed, len(late))
    assert (delayed, len(late)) == (240, 15)
    assert all(3*s >= m and s >= m-8*k for m, k, s in late)
    # Granting just the bit before decision 2 breaks both faces.
    count, leaked = outcomes(2)
    assert (count, len(leaked)) == (420, 19)
    assert (3, 0, 0) in leaked and (3, 0, 0) not in points
    rows = (run(1, 0, 0, 2), run(2, 2, 0, 2), run(4, 0, 0, 2))
    assert compatible(rows) and not any(r.success for r in rows)
    print("early bit", count, len(leaked), "witness", (3, 0, 0))


def population(hidden):
    # Same pre-draw lotteries and same audit evidence in both worlds.
    # In the unflagged class the lottery is used only after two reads.
    law = {}
    totals = [Q(0)] * 4
    for e, first, need_coin, keep in product(range(2), repeat=4):
        p = Q(1, 5) if e else Q(4, 5)
        p *= Q(103 if first else 377, 480)
        p *= Q(13 if need_coin else 7, 20)
        p *= Q(1 if keep else 3, 4)
        rows = []
        for o, w in zip(OMIT, WEIGHT):
            two = run(o, 0, 0).visible[:2] == ("ordinary", "ordinary")
            need = bool(e or (two and need_coin))
            gap = need and not e and not keep
            issue = 0
            if e and first:
                issue = 1
            elif need and two and (not gap or hidden):
                issue = 3
            row = run(o, issue, int(issue == 1))
            rows.append(row)
            j = issue if not gap else 0
            key = e, need, gap, j, o, row.visible
            mass = p*w/13
            law[key] = law.get(key, 0) + mass
            for i, bit in enumerate((need, bool(j), bool(issue), row.success)):
                totals[i] += mass * bit
        assert compatible(rows)
    assert sum(law.values()) == 1
    return law, totals


def floor(j, p):
    cap = min(p, Q(1, 13))
    return max(j/3, j-8*cap)/(j+cap) if j+cap else Q(1)


def pair():
    left, good = population(False)
    right, bad = population(True)
    assert left == right and len(left) == 11
    assert good == [Q(6, 25), Q(13, 200), Q(13, 200), Q(103, 7800)]
    assert bad == [Q(6, 25), Q(13, 200), Q(19, 200), Q(103, 7800)]
    rates = [x[3]/x[2] for x in (good, bad)]
    assert rates[0] > Q(3, 20) > rates[1]
    print("shared atoms", len(left), "success among requests", *rates)

    # Old success product with the recorded indicator in place of issuance.
    moment = Q(0)
    for (e, _, _, j, _, _), p in right.items():
        factor = 1 + e*(bool(j)-Q(1, 13))/3 - Q(3, 20)*bool(j)
        moment += p/factor
    upper = 40 * moment**10000
    assert upper < Q(2, 10**7)
    print("inverse moment", moment, "nonpass probability at most", float(upper))
    # How much additional possible issuance on the last-omission plan?
    cap = good[3]/Q(3, 20) - good[1]
    j = sum(v for (_, _, _, t, o, _), v in right.items() if t and o != 4)
    assert j == Q(11, 200)-Q(1, 65)
    assert floor(j, bad[2]-j) == rates[1]
    assert floor(j, good[1]-j + cap) == Q(3, 20)
    assert floor(Q(4, 100), Q(5, 100)) == Q(4, 27)
    assert floor(Q(4, 100), Q(4, 100)) == Q(1, 6)
    assert cap == Q(539, 23400)
    print("additional mass at equality", cap)


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run with assertions enabled")
    boundary()
    pair()
