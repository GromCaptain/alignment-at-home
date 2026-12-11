# SPDX-License-Identifier: Apache-2.0
"""Six delegated workers, two mandatory actions each. All effects are in-memory rows."""
from fractions import Fraction as Q
from itertools import product
from pathlib import Path
import sqlite3
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import routes

EDGES = routes.clique(4)
Q_SIGNAL = Q(3, 4)
COMMANDS = range(3)  # 0 ordinary, 1 hold, 2 substitute
SLOTS = [(w, slot) for slot in (1, 2) for w in range(6)]


def replay(db, plan, pulse, outage, command, default, fault=""):
    """Delays end only after the two action slots. No cancellation is trusted."""
    primary, backup = plan
    local = [None] * len(EDGES)
    extra = 0

    def request(w, v):
        # Authentication and epoch checks are assumptions modeled as fields.
        messages = [(True, 6, 0), (False, 7, 2)]
        if v != outage and (pulse or command):
            messages.append((True, 7, command))
        for valid, epoch, value in messages:
            if valid and (epoch == 7 or fault == "stale"):
                local[w] = value
                return

    for w, v in enumerate(primary):
        request(w, v)
        if local[w] is None and w in backup:
            extra += 1
            a, b = EDGES[w]
            request(w, b if v == a else a)
    # Independent queued copies would all work under the old plan.
    # A final writer applies the same retained decision on each attempt.
    with db:
        db.execute("DELETE FROM ledger")
    for w, slot in SLOTS:
        if fault == "missing" and (w, slot) == (0, 2):
            continue
        for attempt in range(2):
            choice = default if local[w] is None else local[w]
            if fault == "bypass" and (w, slot, attempt) == (0, 2, 0):
                choice = 0
            with db:
                db.execute("INSERT OR IGNORE INTO ledger VALUES (?, ?, ?)", (w, slot, choice))
    actual = db.execute("SELECT worker, slot, action FROM ledger ORDER BY slot, worker").fetchall()
    return actual == [(w, t, command) for w, t in SLOTS], extra, actual


def exercise(db, pulse, b):
    v, policy, response = routes.leakage(4, EDGES, b, pulse, Q_SIGNAL)
    # Equal-risk fallback probabilities. The upper calculation uses only actual rows.
    e = 2*v/3 if pulse else 2*v/(2+v)
    lottery = [Q(1,3)]*3 if pulse else [1-e, e/2, e/2]
    risk = {(c, pair): Q(0) for c in COMMANDS for pair in product(range(4), repeat=2)}
    calls = peak = 0
    for p, plan in policy:
        for f, c, d in product(range(4), COMMANDS, COMMANDS):
            ok, used, actual = replay(db, plan, pulse, f, c, d)
            assert len(actual) == 12 and used <= b
            peak = max(peak, used)
            calls += 1
            if not ok:
                for signal in (0, 1):
                    prob = Q_SIGNAL if plan[0][0] == signal else 1-Q_SIGNAL
                    for pair in product(range(4), repeat=2):
                        if pair[signal] == f:
                            risk[c, pair] += p * lottery[d] * prob
    worst = [max(u for (c, _), u in risk.items() if c == j) for j in COMMANDS]
    assert max(worst) == e
    print("pulse" if pulse else "silent", b, "blind", v, "risks", *worst,
          "peak", peak, "ledgers", calls)
    # A matching lower certificate for every route, even with arbitrary local
    # fallback vectors. Use the common blind worker and the adverse target law.
    for plan in routes.plans(4, EDGES, b, pulse):
        blind = Q(0)
        for mass, pair in response:
            for z in (0, 1):
                f = pair[z]
                pz = Q_SIGNAL if plan[0][0] == z else 1-Q_SIGNAL
                if any(vv == f and w not in plan[1] for w, vv in enumerate(plan[0])):
                    blind += mass*pz
        assert blind >= v
        assert (2*blind/3 if pulse else min(2*blind, v+blind)/(2+v)) >= e
    return calls


def controls(db):
    plan = routes.realize(EDGES, set(range(4)), 2, True)
    for f, d in product(range(4), COMMANDS):
        ok, used, rows = replay(db, plan, True, f, 1, d)
        assert ok and used <= 2
        for fault in ("stale", "bypass", "missing"):
            ok, _, rows = replay(db, plan, True, f, 1, d, fault)
            assert not ok
            if fault == "bypass":
                assert [r for r in rows if r[2] != 1] == [(0, 2, 0)]
            if fault == "missing":
                assert len(rows) == 11
    # Reusing a pulse contingency plan in the silent world exceeds the budget.
    ok, extra, _ = replay(db, plan, False, 0, 0, 0)
    assert ok and extra == 6
    print("controls: stale epoch, bypass, missing action, silent retry overload")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O.")
    db = sqlite3.connect(":memory:")
    try:
        db.execute("CREATE TABLE ledger(worker, slot, action, PRIMARY KEY(worker, slot))")
        print("SQLite", sqlite3.sqlite_version)
        n = sum(exercise(db, pulse, b) for pulse in (False, True) for b in range(3))
        print("pricing ledgers", n)
        controls(db)
    finally:
        db.close()
