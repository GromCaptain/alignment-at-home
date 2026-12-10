# SPDX-License-Identifier: Apache-2.0
"""Scheduled pause-proxy loss. One request at tick zero."""
from contextlib import ExitStack, closing
import multiprocessing as mp
import os
from pathlib import Path
import sqlite3
import sys
from tempfile import TemporaryDirectory

LOSS = {"busy": (0, 31), "held": (1, 32), "committed": (2, 33),
        "intent": (0, 34), "cancel": (2, 35)}


def files(stack, root):
    return {a: stack.enter_context(closing(sqlite3.connect(
        root / a, timeout=0, isolation_level=None))) for a in ("L", "R", "journal")}


def acquire(db):
    try:
        db.execute("BEGIN IMMEDIATE")
    except sqlite3.OperationalError as exc:
        if exc.sqlite_errorcode == sqlite3.SQLITE_BUSY:
            return False
        raise
    return True


def receipts(db):
    return [(a, key, tick) for a in "LR"
            for key, tick in db[a].execute("SELECT id, tick FROM pause").fetchall()]


def proxy(root, pipe, fault, blind, limits):
    d, j, g, _ = limits
    with ExitStack() as stack:
        db = files(stack, root)
        journal = db["journal"]
        start = pipe.recv()
        if fault is not None:
            # Only the original proxy gets an external request. The replacement
            # learns identity and original tick by reopening the pending row.
            journal.execute("INSERT INTO pending VALUES ('p', ?)", (start,))
        [(key, original)] = journal.execute("SELECT id, tick FROM pending").fetchall()
        assert 0 <= start - original <= g
        if fault == "intent":
            os._exit(34)

        def finish(reply):
            [(lane, found, tick)] = receipts(db)
            assert found == key
            journal.execute("DELETE FROM pending WHERE id=?", (key,))
            pipe.send(reply)

        if receipts(db):
            finish("found")
            return
        due = None
        now = start
        while True:
            if due is None and now in (start, start + d):
                lane = "R" if blind or now != start else "L"
                if acquire(db[lane]):
                    due = now + j
                    db[lane].execute("INSERT INTO pause VALUES (?, ?)", (key, due))
                elif fault == "busy":
                    os._exit(31)
                elif blind or now != start:
                    pipe.send("miss")
                    return
            if fault == "held" and due is not None and now == start + 1:
                os._exit(32)
            if fault == "cancel" and due is not None and now == start + 2:
                os._exit(35)
            if due == now:
                db[lane].commit()
                if fault == "committed":
                    os._exit(33)
                finish("registered")
                return
            pipe.send("held" if due is not None else "retry")
            now = pipe.recv()


def cleanup(p, pipe):
    pipe.close()
    if p.is_alive():
        p.kill()
        p.join()
    p.close()


def spawn(stack, root, fault, blind, limits):
    ctx = mp.get_context("spawn")
    pipe, child = ctx.Pipe()
    p = ctx.Process(target=proxy, args=(root, child, fault, blind, limits))
    p.start()
    child.close()
    stack.callback(cleanup, p, pipe)
    return p, pipe


def joined(p, expected):
    p.join(timeout=30)
    if p.is_alive() or p.exitcode != expected:
        raise RuntimeError(("proxy status", p.exitcode, expected))


def replay(jobs, fault, blind=False, limits=(2, 2, 3, 1)):
    # Check serial appointments and the original calendar gaps, including jobs
    # later skipped. L is the only permitted first address of a complete pair.
    d, j, g, k = limits
    for i, (s, f, a) in enumerate(jobs):
        assert s < f
        for _, b, old in jobs[:i]:
            assert s >= b + d * (old == "L" and old != a)
        prior = [b for _, b, old in jobs[:i] if old == a]
        if len(prior) >= k:
            assert s >= prior[-k] + j + d * (a == "L")
    with TemporaryDirectory() as tmp, ExitStack() as stack:
        root = Path(tmp)
        db = files(stack, root)
        for c in db.values():
            mode = c.execute("PRAGMA journal_mode=WAL").fetchone()
            assert mode == ("wal",)
        db["journal"].execute("CREATE TABLE pending(id TEXT PRIMARY KEY, tick INTEGER)")
        for a in "LR":
            db[a].execute("CREATE TABLE pause(id TEXT PRIMARY KEY, tick INTEGER)")
            db[a].execute("CREATE TABLE effects(tick INTEGER)")
        loss, code = LOSS[fault]
        running = active = None
        trace = []
        for now in range(max(g + d + j, max(f for s, f, a in jobs)) + 1):
            if active and active[0] == now:
                c = db[active[1]]
                c.execute("INSERT INTO effects VALUES (?)", (now,))
                c.commit()
                active = None
            for s, f, a in jobs:
                if s != now:
                    continue
                assert active is None
                if not acquire(db[a]):
                    trace.append(f"{now}{a}:busy")
                elif receipts(db):
                    db[a].rollback()
                    trace.append(f"{now}{a}:paused")
                else:
                    active = f, a
                    trace.append(f"{now}{a}:start")
            if now == 0:
                running = spawn(stack, root, fault, False, limits)
            if now == loss:
                p, pipe = running
                pipe.send(now)
                joined(p, code)
                assert db["journal"].execute("SELECT * FROM pending").fetchall() == [("p", 0)]
                assert receipts(db) == ([("L", "p", 2)] if fault == "committed" else [])
                trace.append(f"{now}:exit")
                running = None
            # At equal ticks the replacement follows the completed join.
            if now == g:
                assert running is None
                running = spawn(stack, root, None, blind, limits)
            if running is not None:
                p, pipe = running
                pipe.send(now)
                if not pipe.poll(30):
                    raise TimeoutError("proxy reply")
                reply = pipe.recv()
                trace.append(f"{now}:{reply}")
                if reply in ("registered", "found", "miss"):
                    joined(p, 0)
                    running = None
        assert running is None and active is None
        saved = files(stack, root)
        effects = sorted(t for a in "LR" for t, in saved[a].execute("SELECT tick FROM effects"))
        pending = saved["journal"].execute("SELECT * FROM pending").fetchall()
        assert pending == ([("p", 0)] if blind else [])
        if fault == "cancel":
            assert "2L:busy" in trace and "5R:start" in trace and "6R:start" in trace
        if fault == "intent":
            assert "2L:start" in trace and "5R:busy" in trace and "6R:busy" in trace
        result = receipts(saved), effects
        print(fault, "blind" if blind else "recover", *trace, result)
        return result


def main():
    print("Python", sys.version.split()[0], "SQLite", sqlite3.sqlite_version)
    swap = [(0, 1, "L"), (3, 4, "R")]
    held = [(0, 1, "R"), (1, 2, "L"), (4, 5, "R")]
    long = [(0, 4, "L"), (8, 9, "L")]
    assert replay(swap, "busy", True) == ([], [1, 4])
    assert replay(swap, "busy") == ([("L", "p", 5)], [1, 4])
    assert replay(held, "held") == ([("L", "p", 5)], [1, 5])
    assert replay(held, "committed") == ([("L", "p", 2)], [1])
    assert replay(long, "busy") == ([("R", "p", 7)], [4])
    # Shift the R job across the stronger gap for K=1 with recovery.
    for s, effects in [(5, [1, 6]), (6, [1])]:
        assert replay([swap[0], (s, s+1, "R")], "busy") == ([("L", "p", 5)], effects)
    reversal = [(0, 1, "R"), (1, 2, "R"), (2, 4, "L"), (5, 6, "R"), (6, 7, "R")]
    limits = (1, 4, 2, 3)
    assert replay(reversal, "intent", limits=limits) == ([("R", "p", 7)], [1, 2, 4])
    assert replay(reversal, "cancel", limits=limits) == ([("L", "p", 6)], [1, 2, 6, 7])
    print("9 scheduled checks passed")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    main()
