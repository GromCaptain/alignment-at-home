"""R010 r1. Ordered local writes, no services, users or model data. Apache-2.0."""

from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from itertools import product
from pathlib import Path
import sqlite3
import sys
import tempfile
from threading import Event

KINDS = ("once", "revise", "train")
POSITIONS = ("before", "middle", "after")
READERS = ("reuse", "cycle", "finish", "new", "split", "together",
           "retry", "partial", "selective")
HOLD = "-"


def connect(path):
    return closing(sqlite3.connect(path, autocommit=True, timeout=3))


def one(db, sql):
    [(v,)] = db.execute(sql).fetchall()
    return v


def setup(source, dest, initial):
    with connect(source) as s, connect(dest) as d:
        assert one(s, "pragma journal_mode=wal") == "wal"
        s.executescript("""
            create table display(i integer primary key);
            insert into display values (1),(2),(3);
            create table answer(id integer primary key, bit integer);
            create table frozen(id integer primary key);
        """)
        if initial is not None:
            s.execute("insert into answer values(1, ?)", (initial,))
        d.executescript("""
            create table inbox(id integer primary key, bit integer);
            create table decision(id integer primary key, action text);
        """)


def wait(event):
    if not event.wait(10):
        raise TimeoutError("missing test barrier")


def relay(source, dest, kind, y, position, early, pin, pinned, ready, decided):
    def pause(at):
        if position == at:
            pin.set()
            wait(pinned)

    with connect(source) as s, connect(dest) as d:
        pause("before")
        # A single authorized source. For training, 0 leaves no withdrawal.
        if kind != "train" or y:
            s.execute("insert or replace into answer values(1, ?)", (y,))
        # The front desk now acknowledges. Its report is not a decision input.
        pause("middle")
        s.execute("insert into frozen values(1)")
        pause("after")
        if not early:
            ready.set()
            wait(decided)
        if kind != "train":
            reply = one(s, "select bit from answer where id=1")
            d.execute("insert into inbox values(1, ?)", (reply,))
        ready.set()


def view(db):
    # Both observations in the same statement on the same source.
    [row] = db.execute("""
        select exists(select 1 from frozen where id=1),
               (select bit from answer where id=1)
    """).fetchall()
    return row


def decision(source, s, d, cursor, mode, kind):
    if mode == "delivery":
        return one(d, "select (select bit from inbox where id=1)"), 0
    if mode == "cycle":
        s.execute("begin")
        bit = view(s)[1]
        s.execute("commit")
        assert not s.in_transaction
        return bit, 0
    if mode == "finish":
        cursor.close()
    assert not s.in_transaction
    if mode == "split":
        with connect(source) as fresh:
            frozen = one(fresh, "select exists(select 1 from frozen where id=1)")
        return (view(s)[1] if frozen else HOLD), 1
    if mode == "new":
        with connect(source) as fresh:
            frozen, bit = view(fresh)
        return (bit if frozen else HOLD), 1

    frozen, bit = view(s)
    if mode == "reuse" or frozen:
        return bit, 0
    if mode in ("partial", "selective") and kind != "revise" and bit is not None:
        return bit, 0
    if mode in ("retry", "selective"):
        with connect(source) as fresh:
            frozen, bit = view(fresh)
        return (bit if frozen else HOLD), 1
    assert mode in ("together", "partial")
    return HOLD, 0


def action(kind, bit):
    if bit == HOLD:
        return HOLD
    if kind == "train":
        return "skip" if bit == 1 else "use"
    return "A" if bit == 1 else "B"


def commit(d, value):
    d.execute("insert into decision values(1, ?) on conflict(id) do nothing",
              (value,))
    return one(d, "select action from decision")


def allocate(source, dest, kind, mode, pin, pinned, ready, decided):
    with connect(source) as s, connect(dest) as d:
        wait(pin)
        cursor = s.execute("select i from display order by i")
        assert cursor.fetchone() == (1,)
        version = one(s, "pragma data_version")
        assert not s.in_transaction
        pinned.set()
        wait(ready)

        d.execute("begin immediate")
        bit, extra = decision(source, s, d, cursor, mode, kind)
        unchanged = one(s, "pragma data_version") == version
        result = commit(d, action(kind, bit))
        d.execute("commit")
        decided.set()
        cursor.close()
        return result, extra, unchanged


def trial(pool, kind, y, position, mode, initial=None, early=False):
    with tempfile.TemporaryDirectory() as td:
        source, dest = Path(td) / "source.db", Path(td) / "final.db"
        setup(source, dest, initial)
        events = [Event() for _ in range(4)]
        worker = pool.submit(allocate, source, dest, kind, mode, *events)
        sender = pool.submit(relay, source, dest, kind, y, position, early, *events)
        actual, extra, unchanged = worker.result()
        sender.result()

        # Reopen both files. Retry under the correct final answer.
        with connect(source) as s, connect(dest) as d:
            final = None if kind == "train" and not y else y
            assert view(s) == (1, final)
            if kind != "train":
                assert one(d, "select bit from inbox where id=1") == y
            assert one(d, "select action from decision") == actual
            assert commit(d, action(kind, final)) == actual

        # Oracle uses the input schedule and the stipulated rights.
        ambiguous = (position == "before" or
                     (position == "middle" and
                      (kind == "revise" or (kind == "train" and y == 0))))
        if mode == "delivery":
            expected = y if early else 0
            assert not extra
        elif mode == "together" and position != "after":
            expected = HOLD
        elif mode == "partial" and ambiguous:
            expected = HOLD
        elif position == "before" and mode in ("reuse", "cycle", "split"):
            expected = initial if kind == "revise" else 0
        else:
            expected = y
        assert actual == action(kind, expected), (kind, y, position, mode, actual)
        if mode != "finish":
            assert unchanged
        assert extra == (mode in ("new", "split") or
                         (mode == "retry" and position != "after") or
                         (mode == "selective" and ambiguous))
        return actual, extra


def run():
    if not __debug__:
        raise SystemExit("Enable assertions")
    print(sys.version.split()[0], sqlite3.sqlite_version)
    with connect(":memory:") as s:
        print(one(s, "select sqlite_source_id()"))
    with ThreadPoolExecutor(max_workers=2) as pool:
        for y, early in product((0, 1), (False, True)):
            result, _ = trial(pool, "once", y, "before", "delivery", early=early)
            print("copy", y, "early" if early else "late", result)

        for mode in READERS:
            counts = Counter()
            inputs = [(k, i) for k in KINDS
                      for i in ((0, 1) if k == "revise" else (None,))]
            for (kind, initial), y, pos in product(inputs, (0, 1), POSITIONS):
                out, extra = trial(pool, kind, y, pos, mode, initial)
                if out == HOLD:
                    counts["hold"] += 1
                elif out != action(kind, y):
                    counts[kind] += 1
                counts["new"] += extra
            print(mode, *(counts[k] for k in (*KINDS, "hold", "new")))


if __name__ == "__main__":
    run()
