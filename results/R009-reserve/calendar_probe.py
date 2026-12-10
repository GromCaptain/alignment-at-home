# SPDX-License-Identifier: Apache-2.0
"""Replay small calendars against two SQLite writers. No model imports."""
from collections import Counter
from contextlib import ExitStack, closing
from itertools import product
from pathlib import Path
import sqlite3
import sys
from tempfile import TemporaryDirectory


def calendars(s=0, end=3):
    if s == end:
        yield ()
        return
    yield from calendars(s + 1, end)
    for f in range(s + 1, end + 1):
        for lane in (0, 1):
            for tail in calendars(f, end):
                yield ((s, f, lane),) + tail


def predict(jobs, t, h, first, delay):
    # Up to the first successful probe the original calendar runs unchanged.
    def free(lane, tick):
        return all(i != lane or tick < s or tick >= f for s, f, i in jobs)

    if free(first, t):
        v, lane = t, first
    elif free(1 - first, t + h):
        v, lane = t + h, 1 - first
    else:
        return None, list(jobs), []
    end = v + delay
    blocked = [j for j in jobs if v < j[0] <= end and j[2] == lane]
    return (end, lane), [j for j in jobs if j[0] <= end and j not in blocked], blocked


def gaps(jobs, first, d, k, delay):
    for i, (_, f, lane) in enumerate(jobs):
        later = jobs[i + 1:]
        if lane in first and later:
            s, _, other = later[0]
            if lane != other and s - f < d:
                return False
        same = [s for s, _, a in later if a == lane]
        if len(same) >= k and same[k - 1] - f < delay + (d if lane in first else 0):
            return False
    return True


def acquire(db):
    try:
        db.execute("BEGIN IMMEDIATE")
    except sqlite3.OperationalError as exc:
        if exc.sqlite_errorcode == sqlite3.SQLITE_BUSY:
            return False
        raise
    return True


def replay(work, proxy, jobs, t, h, first, delay):
    # Isolate cases. Connections never share transactions across replays.
    for db in work:
        db.execute("DELETE FROM log")
    active = pending = None
    sent = False
    blocked = []
    end = max([t + h + delay] + [f for s, f, i in jobs])
    for tick in range(end + 1):
        if active is not None and active[1] == tick:
            db = work[active[2]]
            db.execute("INSERT INTO log VALUES (?, ?)", active[:2])
            db.commit()
            active = None
        for job in jobs:
            if job[0] != tick:
                continue
            db = work[job[2]]
            assert active is None
            if not acquire(db):
                blocked.append(job)
                continue
            # One read uses the job's own transaction. The other connection
            # runs a fresh autocommit SELECT. Both queries finish here.
            stop = [c.execute("SELECT s FROM log WHERE f IS NULL").fetchall()
                    for c in work]
            if any(stop):
                db.rollback()
            else:
                active = job
        if pending is not None and pending[1] == tick:
            # Keep the write private through starts on the registration tick.
            db, _ = pending
            db.commit()
            pending = None
        if not sent and tick in (t, t + h):
            db = proxy[first if tick == t else 1 - first]
            if acquire(db):
                sent = True
                registered = tick + delay
                db.execute("INSERT INTO log VALUES (?, NULL)", (registered,))
                if delay:
                    pending = db, registered
                else:
                    db.commit()
    assert active is None and pending is None
    assert all(not c.in_transaction for c in work + proxy)
    receipts, effects = [], []
    for lane, db in enumerate(proxy):
        for s, f in db.execute("SELECT s, f FROM log"):
            if f is None:
                receipts.append((s, lane))
            else:
                effects.append((s, f, lane))
    assert len(receipts) == int(sent)
    return (receipts[0] if sent else None), sorted(effects), blocked


def category(result, t, k):
    receipt, effects, _ = result
    if receipt is None:
        return "miss"
    return "over" if sum(f > t for s, f, i in effects) > k else "ok"


def sweep(work, proxy, plans, delay):
    counts = Counter()
    safe = Counter()
    checks = 0
    for jobs in plans:
        horizon = max([3] + [f for s, f, i in jobs])
        cases = {}
        for key in product(range(horizon + 1), (1, 2), (0, 1)):
            observed = replay(work, proxy, jobs, *key, delay)
            assert observed == predict(jobs, *key, delay), (jobs, key, delay, observed)
            cases[key] = observed
            counts[category(observed, key[0], 1)] += 1
        safe["total"] += 1
        for first, d, k in product([(0,), (0, 1)], (1, 2), (1, 2, 3)):
            good = all(category(result, t, k) == "ok"
                       for (t, h, a), result in cases.items() if a in first and h <= d)
            assert good == gaps(jobs, first, d, k, delay), (jobs, first, d, k, delay)
            checks += 1
            if (d, k) == (2, 1):
                safe["left" if len(first) == 1 else "both"] += good
    print("J", delay, dict(sorted(counts.items())), dict(sorted(safe.items())), checks)


def run(work, proxy):
    for delay in (0, 1, 2):
        sweep(work, proxy, calendars(), delay)
    # K=1,2. Span the equality and one tick short at D=J=2.
    longer = []
    for gap in (3, 4):
        for middle in ((), ((1, 2, 0),)):
            longer.append(((0, 1, 0),) + middle + ((1+gap, 2+gap, 0),))
    sweep(work, proxy, longer, 2)

    for pair, expected in [("LR", "miss"), ("LL", "over"), ("RL", "ok")]:
        jobs = tuple((s, s + 1, "LR".index(i)) for s, i in enumerate(pair))
        observed = replay(work, proxy, jobs, 0, 1, 0, 0)
        assert category(observed, 0, 1) == expected
        print(pair, expected, observed)
    jobs = ((0, 1, 1), (1, 2, 1))
    normal = replay(work, proxy, jobs, 0, 1, 0, 0)
    delayed = replay(work, proxy, jobs, 0, 1, 0, 1)
    assert normal == ((0, 0), [jobs[0]], [])
    assert delayed == ((1, 0), list(jobs), [])
    print("RR atomic", normal, "delayed", delayed)


def main():
    print("Python", sys.version.split()[0], "SQLite", sqlite3.sqlite_version)
    with TemporaryDirectory() as tmp, ExitStack() as stack:
        work, proxy = [], []
        for name in ("left.db", "right.db"):
            path = Path(tmp) / name
            for group in (work, proxy):
                db = stack.enter_context(closing(sqlite3.connect(
                    path, timeout=0, isolation_level=None)))
                mode = db.execute("PRAGMA journal_mode=WAL").fetchone()
                assert mode == ("wal",)
                group.append(db)
            work[-1].execute("CREATE TABLE log(s INTEGER, f INTEGER)")
        run(work, proxy)


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    main()
