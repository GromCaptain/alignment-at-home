# SPDX-License-Identifier: Apache-2.0
"""Scheduled local writer contention. Run with python -I receipt.py."""

import multiprocessing as mp
import os
from contextlib import closing, contextmanager
from pathlib import Path
import sqlite3
import sys
from tempfile import TemporaryDirectory


def expect(actual, wanted):
    if actual != wanted:
        raise AssertionError((actual, wanted))


def connect(path):
    return sqlite3.connect(path, timeout=0, isolation_level=None)


def init(path):
    with closing(connect(path)) as db:
        expect(db.execute("PRAGMA journal_mode=DELETE").fetchone(), ("delete",))
        db.execute("CREATE TABLE authority(owner TEXT, epoch INTEGER)")
        db.execute("INSERT INTO authority VALUES ('A', 0)")
        db.execute("CREATE TABLE log(event TEXT)")
    return path


def owner(db):
    return db.execute("SELECT owner, epoch FROM authority").fetchone()


def state(path):
    with closing(connect(path)) as db:
        rows = db.execute("SELECT event FROM log ORDER BY rowid")
        return owner(db), [r[0] for r in rows]


def begin(db):
    try:
        db.execute("BEGIN IMMEDIATE")
    except sqlite3.OperationalError as exc:
        if exc.sqlite_errorcode == sqlite3.SQLITE_BUSY:
            return False
        raise
    return True


def append(db, event):
    db.execute("INSERT INTO log VALUES (?)", (event,))


def receipt(path, event):
    """Success requires a committed message visible on a new connection."""
    with closing(connect(path)) as db:
        if not begin(db):
            return "busy"
        append(db, event)
        db.commit()
    expect(state(path)[1].count(event), 1)
    return "read-back"


def fenced(path, ticket, successor=None):
    with closing(connect(path)) as db:
        if not begin(db):
            return "busy"
        if owner(db) != ticket:
            db.rollback()
            return "stale"
        if successor is None:
            append(db, f"job {ticket[0]}{ticket[1]}")
        else:
            db.execute("UPDATE authority SET owner=?, epoch=epoch+1", (successor,))
        db.commit()
        return "committed"


@contextmanager
def hold(path, event):
    """One ordinary transaction remains open until the scheduled release."""
    with closing(connect(path)) as db:
        expect(begin(db), True)
        append(db, event)
        yield
        db.commit()


def detached(left, right, ledger):
    # The ledger validates each job once, before the job touches a slot.
    expect(state(ledger)[0], ("A", 0))
    with hold(left, "job A0"):
        expect(fenced(ledger, ("A", 0), "B"), "committed")
        expect(state(ledger)[0], ("B", 1))
        with hold(right, "job B1"):
            attempts = [receipt(p, "pause") for p in (left, right)]
            expect(attempts, ["busy", "busy"])
        expect(receipt(right, "retry"), "read-back")
    expect(state(left)[1], ["job A0"])
    expect(state(right)[1], ["job B1", "retry"])
    print("detached ledger:", *attempts, "then read-back after B releases")


def moving(left, right, moves):
    # No overlap between jobs. The last job stays put for the final retry.
    slots = left, right
    attempts = []
    for i in range(moves + 1):
        j = i % 2
        with hold(slots[j], f"job {i}"):
            attempts.append(receipt(slots[j], "pause"))
            if i == moves:
                attempts.append(receipt(slots[1 - j], "pause"))
    expect(attempts, ["busy"] * (moves + 1) + ["read-back"])
    expect(sum(state(p)[1].count("pause") for p in slots), 1)
    print(f"alternating, {moves} moves:", *attempts)


def interrupted(path, pipe):
    """Abandon an open, modified transaction without application cleanup."""
    db = connect(path)
    expect(begin(db), True)
    expect(owner(db), ("A", 0))
    append(db, "pending A0")
    expect(db.execute("SELECT event FROM log").fetchall(), [("pending A0",)])
    pipe.send("holding")
    expect(pipe.recv(), "exit")
    os._exit(23)


def pinned(work, emergency):
    ctx = mp.get_context("spawn")
    parent, child = ctx.Pipe()
    worker = ctx.Process(target=interrupted, args=(work, child))
    worker.start()
    child.close()
    try:
        expect(parent.poll(30), True)
        expect(parent.recv(), "holding")
        expect(fenced(work, ("A", 0), "B"), "busy")
        expect(receipt(work, "wrong destination"), "busy")
        expect(receipt(emergency, "pause"), "read-back")
        parent.send("exit")
        worker.join(timeout=30)
        expect(worker.exitcode, 23)
    finally:
        parent.close()
        if worker.is_alive():
            worker.kill()
            worker.join()
        worker.close()

    expect(state(work), (("A", 0), []))
    expect(fenced(work, ("A", 0), "B"), "committed")
    expect(fenced(work, ("B", 1)), "committed")
    expect(fenced(work, ("B", 1), "A"), "committed")
    expect(fenced(work, ("A", 0)), "stale")
    expect(fenced(work, ("A", 2)), "committed")
    expect(state(work), (("A", 2), ["job B1", "job A2"]))
    expect(state(emergency)[1], ["pause"])
    print("pinned: transfer busy, work busy, emergency read-back")
    print("after abrupt exit: pending absent, B1 committed, A0 stale, A2 committed")


def identity_only(work):
    # Same sequence of owners. Drop the epoch check on the delayed job.
    expect(fenced(work, ("A", 0), "B"), "committed")
    expect(fenced(work, ("B", 1), "A"), "committed")
    delayed = ("A", 0)
    with closing(connect(work)) as db:
        expect(begin(db), True)
        expect(owner(db)[0], delayed[0])
        append(db, "job A0")
        db.commit()
    expect(state(work), (("A", 2), ["job A0"]))
    print("identity alone: A0 committed under A2")


def reader(path, mode):
    """Keep an observer's read transaction open throughout one submission."""
    with closing(connect(path)) as observer:
        expect(observer.execute("PRAGMA journal_mode=" + mode).fetchone(), (mode,))
        observer.execute("BEGIN")
        query = "SELECT event FROM log"
        expect(observer.execute(query).fetchall(), [])
        expect(request(path), mode == "wal")
        expect(observer.execute(query).fetchall(), [])
        observer.rollback()
        if mode == "delete":
            expect(state(path)[1], [])
            expect(receipt(path, "pause"), "read-back")
            print("delete: acquired, commit busy, retry after read transaction succeeded")
        else:
            print("wal: read-back succeeded, open snapshot missed the message")
        expect(observer.execute(query).fetchall(), [("pause",)])


def request(path):
    """Submit once. A false result means commit busy after writer acquisition."""
    with closing(connect(path)) as db:
        expect(begin(db), True)
        append(db, "pause")
        try:
            db.commit()
        except sqlite3.OperationalError as exc:
            expect(exc.sqlite_errorcode, sqlite3.SQLITE_BUSY)
            db.rollback()
            return False
    expect(state(path)[1], ["pause"])
    return True


def effects(work, inbox, mode, cached, count=4):
    # One terminal effect = one committed work row. Try pause between the
    # first clear check and its effect, then retry in every such gap.
    registered = False
    blocked = after = 0
    query = "SELECT event FROM log"
    with closing(connect(inbox)) as observer, closing(connect(work)) as job:
        expect(observer.execute("PRAGMA journal_mode=" + mode).fetchone(), (mode,))
        if cached:
            observer.execute("BEGIN")
        for i in range(count):
            expect(begin(job), True)
            if not cached:
                observer.execute("BEGIN")
            if observer.execute(query).fetchall():
                job.rollback()
            else:
                if not registered:
                    registered = request(inbox)
                    blocked += int(not registered)
                append(job, str(i))
                job.commit()
                after += int(registered)
            if not cached:
                observer.rollback()
        if cached:
            observer.rollback()
        if not registered:
            expect(request(inbox), True)
        # A fresh check under the work writer now sees the pause in every case.
        expect(begin(job), True)
        expect(observer.execute(query).fetchall(), [("pause",)])
        job.rollback()
    rows = state(work)[1]
    wanted = {
        ("wal", True): (count, count, 0),
        ("wal", False): (1, 1, 0),
        ("delete", False): (count, 0, count),
    }
    expect((len(rows), after, blocked), wanted[mode, cached])
    expect(rows, list(map(str, range(len(rows)))))
    policy = "cached" if cached else "fresh"
    print(f"{mode} {policy}: {len(rows)} after attempt, {after} after commit,"
          f" {blocked} blocked submissions")


def prechecked(work, inbox, count=4):
    # Even genuinely fresh, separate reads can leave a backlog of approvals
    # when each precedes acquisition of the shared work writer.
    approved = [str(i) for i in range(count) if not state(inbox)[1]]
    expect(request(inbox), True)
    for event in approved:
        with hold(work, event):
            pass
    expect(state(work)[1], list(map(str, range(count))))
    print(f"fresh before locking: {count} after attempt, {count} after commit")


def main():
    print("Python", sys.version.split()[0], "SQLite", sqlite3.sqlite_version)
    with TemporaryDirectory() as tmp:
        def fresh(name):
            return init(Path(tmp) / (name + ".db"))

        detached(fresh("left"), fresh("right"), fresh("ledger"))
        for moves in (0, 1, 3):
            moving(fresh(f"L{moves}"), fresh(f"R{moves}"), moves)
        pinned(fresh("work"), fresh("emergency"))
        identity_only(fresh("identity"))
        for mode in ("delete", "wal"):
            reader(fresh(mode), mode)
        cases = [("wal", True), ("wal", False), ("delete", False)]
        for i, (mode, cached) in enumerate(cases):
            effects(fresh(f"jobs{i}"), fresh(f"inbox{i}"), mode, cached)
        prechecked(fresh("approved"), fresh("precheck"))


if __name__ == "__main__":
    main()
