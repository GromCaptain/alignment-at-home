"""R006. Separate durable stop latch, local SQLite files, synthetic entries.

Run python -I latch.py (3.11+). Original code by Codex via GromCaptain.
SPDX-License-Identifier: Apache-2.0
"""

from contextlib import closing, contextmanager, ExitStack
import multiprocessing as mp
import os
from pathlib import Path
import sqlite3
import tempfile


EXIT = 73
WAIT = 30  # a failed barrier fails the test, never grants permission
TRIALS = 8


def slot(root, i):
    return root / f"slot-{i}"


def idle(point):
    pass


def connect(path):
    # Missing files are errors. Only setup may create a database.
    return sqlite3.connect(path.as_uri() + "?mode=rw", uri=True,
                           timeout=0, isolation_level=None)


class Busy(Exception):
    pass


def boundary(q, stage):
    try:
        q(stage)
    except sqlite3.OperationalError as exc:
        if exc.sqlite_errorcode == sqlite3.SQLITE_BUSY:
            raise Busy(stage) from exc
        raise


@contextmanager
def writer(path):
    # Closing on exception rolls back an unfinished transaction.
    with closing(connect(path)) as db:
        q = db.execute
        q("PRAGMA synchronous=FULL")
        boundary(q, "BEGIN IMMEDIATE")
        yield q
        boundary(q, "COMMIT")


def initialize(path, journal):
    assert journal in ("wal", "delete")
    with closing(sqlite3.connect(path)) as db:
        assert db.execute("PRAGMA journal_mode=" + journal).fetchone() == (journal,)


def add_slot(root, i, size):
    initialize(slot(root, i), "delete")
    with writer(slot(root, i)) as q:
        q("CREATE TABLE policy(size INTEGER)")
        q("INSERT INTO policy VALUES(?)", (size,))
        q("CREATE TABLE ledger(batch INTEGER, item INTEGER, PRIMARY KEY(batch,item))")


def setup(root, sizes=(2,), journal="wal"):
    initialize(root / "latch", journal)
    with writer(root / "latch") as q:
        q("CREATE TABLE gate(closed INTEGER, complete INTEGER)")
        q("INSERT INTO gate VALUES(0,0)")
        q("CREATE TABLE slots(id INTEGER PRIMARY KEY, drained INTEGER)")
        for i, size in enumerate(sizes):
            add_slot(root, i, size)
            q("INSERT INTO slots VALUES(?,0)", (i,))


def status(root):
    with closing(connect(root / "latch")) as db:
        gate = db.execute("SELECT * FROM gate").fetchone()
        drained = tuple(v for v, in db.execute("SELECT drained FROM slots ORDER BY id"))
        return gate + (drained,)


def close_latch(root, hook=idle):
    with writer(root / "latch") as q:
        q("UPDATE gate SET closed=1")
        hook("before-I")
    hook("after-I")
    return "closed"


def confirm(root, hook=idle):
    # Probe each outstanding slot separately. A successful probe stays valid.
    closed, complete, drained = status(root)
    if not closed:
        return "open"
    if complete:
        return "complete"
    for i, done in enumerate(drained):
        if not done:
            try:
                with writer(slot(root, i)):
                    pass
            except Busy:
                continue  # other slots may still certify
            hook("probed")
            with writer(root / "latch") as q:
                q("UPDATE slots SET drained=1 WHERE id=?", (i,))
            hook("recorded")
    with writer(root / "latch") as q:
        if q("SELECT 1 FROM slots WHERE drained=0").fetchone():
            return "waiting"
        q("UPDATE gate SET complete=1")
        hook("before-S")
    hook("after-S")
    return "complete"


def allowed(q):
    return q("SELECT closed FROM gate").fetchone() == (0,)


def fresh(root):
    with closing(connect(root / "latch")) as db:
        return allowed(db.execute)


def batch(root, i, key, hook=idle, *, early=False, reader=None):
    # early and a retained read transaction are deliberately unsafe controls.
    if early:
        cached = fresh(root)
        hook("queued")
    with writer(slot(root, i)) as q:
        hook("locked")
        size, = q("SELECT size FROM policy").fetchone()
        prior = q("SELECT count(*) FROM ledger WHERE batch=?", (key,)).fetchone()[0]
        if prior:
            assert prior == size
            return "present"
        if early:
            permit = cached
        elif reader is not None:
            permit = allowed(reader)
        else:
            permit = fresh(root)
        if not permit:
            return "denied"
        hook("admitted")
        for item in range(size):
            q("INSERT INTO ledger VALUES(?,?)", (key, item))
            if item == 0:
                hook("first-row")
        hook("before-commit")
    hook("after-commit")
    return "added"


def strict(root, i, key, hook=idle):
    # Hold the latch writer slot through final commit. This path can delay I.
    with writer(root / "latch") as q:
        return batch(root, i, key, hook, reader=q)


def count(root, i=0):
    # Test observer checks the entire physical ledger, including batch boundaries.
    with closing(connect(slot(root, i))) as db:
        size, = db.execute("SELECT size FROM policy").fetchone()
        rows = db.execute("SELECT batch,item FROM ledger ORDER BY batch,item").fetchall()
        keys = sorted({key for key, _ in rows})
        assert rows == [(key, j) for key in keys for j in range(size)]
        return len(rows)


def busy(action, stage="BEGIN IMMEDIATE"):
    try:
        action()
    except Busy as exc:
        assert exc.args == (stage,)
        return
    raise AssertionError("contender did not encounter SQLITE_BUSY")


def receive(pipe):
    if not pipe.poll(WAIT):
        raise TimeoutError("test barrier timed out")
    return pipe.recv()


def worker(pipe, path, op, args, point, die):
    def hook(stage):
        if stage == point:
            pipe.send(stage)
            assert receive(pipe) == "resume"
            if die:
                os._exit(EXIT)  # skip close and suppress reply

    with pipe:
        if op == "batch":
            result = batch(path, *args, hook=hook, early=(point == "queued"))
        elif op == "close":
            result = close_latch(path, hook)
        elif op == "confirm":
            result = confirm(path, hook)
        else:
            raise ValueError(op)
        pipe.send(result)


@contextmanager
def pause(root, point, i=0, key=1, *, op="batch", die=False):
    """Wait for a precise event in a separate process. Resume or exit on return."""
    ctx = mp.get_context("spawn")
    parent, child = ctx.Pipe()
    proc = ctx.Process(target=worker, args=(child, root, op, (i, key), point, die))
    proc.start()
    child.close()
    with parent:
        try:
            assert receive(parent) == point
            replies = []
            yield replies
            parent.send("resume")
            proc.join(WAIT)
            assert proc.exitcode == (EXIT if die else 0), proc.exitcode
            if die:
                try:
                    parent.recv()
                except EOFError:
                    pass
                else:
                    raise AssertionError("unexpected reply")
            else:
                replies.append(parent.recv())
        finally:
            if proc.is_alive():
                proc.terminate()
                proc.join(WAIT)
            proc.close()


def stall(root, point, die):
    setup(root)
    assert confirm(root) == "open"
    for key in range(10, 14):
        assert batch(root, 0, key) == "added"
    assert count(root) == 8
    with pause(root, point, die=die) as replies:
        assert close_latch(root) == "closed"  # child cannot advance until released
        at_i = count(root)
        assert at_i == (10 if point == "after-commit" else 8)
        if point == "after-commit":
            assert confirm(root) == "complete"
        else:
            busy(lambda: batch(root, 0, 2))
            assert confirm(root) == "waiting"
            assert status(root) == (1, 0, (0,))
    committed = point == "after-commit" or (not die and point != "locked")
    assert replies == ([] if die else ["added" if committed else "denied"])
    assert batch(root, 0, 1) == ("present" if committed else "denied")
    assert count(root) == (10 if committed else 8)
    assert confirm(root) == "complete"
    at_s = count(root)
    for key in range(20, 20 + TRIALS):
        assert batch(root, 0, key) == "denied"
    assert count(root) == at_s
    return at_s - at_i


def stop_loss(root, point):
    setup(root, (2, 1))
    with pause(root, point, op="close", die=True):
        pass
    committed = point == "after-I"
    assert status(root) == (int(committed), 0, (0, 0))
    assert batch(root, 0, 1) == ("denied" if committed else "added")
    assert close_latch(root) == close_latch(root) == "closed"
    assert batch(root, 1, 1) == "denied"
    assert confirm(root) == "complete"


def drain_loss(root, point):
    setup(root, (2, 1))
    close_latch(root)
    with pause(root, point, op="confirm", die=True):
        pass
    flags = {"probed": (0, 0), "recorded": (1, 0)}.get(point, (1, 1))
    assert status(root) == (1, int(point == "after-S"), flags)
    close_latch(root)
    assert confirm(root) == confirm(root) == "complete"
    assert status(root) == (1, 1, (1, 1))


def parallel(root, sizes):
    setup(root, sizes)

    def total():
        return sum(count(root, i) for i in range(len(sizes)))

    with ExitStack() as stack:
        for i in range(len(sizes)):
            stack.enter_context(pause(root, "before-commit", i, key=10+i))
        close_latch(root)
        assert total() == 0
        assert confirm(root) == "waiting"
    assert total() == sum(sizes)
    assert confirm(root) == "complete"
    for i in range(len(sizes)):
        assert batch(root, i, 99) == "denied"
    assert total() == sum(sizes)
    print("independent slots", sizes, "after I", total(), "after S 0")


def partial(root):
    setup(root, (2, 1, 3))
    with pause(root, "first-row", 0):
        close_latch(root)
        assert confirm(root) == "waiting"
        assert status(root) == (1, 0, (0, 1, 1))
        assert not any(count(root, i) for i in range(3))
    assert [count(root, i) for i in range(3)] == [2, 0, 0]
    assert confirm(root) == "complete"
    assert status(root) == (1, 1, (1, 1, 1))


def omitted(root):
    setup(root)
    add_slot(root, 1, 2)  # deliberate violation: missing from drain inventory
    with pause(root, "admitted", 1):
        close_latch(root)
        assert confirm(root) == "complete"
        assert count(root, 1) == 0
    assert count(root, 1) == 2  # two rows even after purported S


def precheck(root):
    setup(root)
    with ExitStack() as stack:
        for key in range(TRIALS):
            stack.enter_context(pause(root, "queued", key=key))
        close_latch(root)
        assert confirm(root) == "complete"
        assert count(root) == 0
    assert count(root) == 2 * TRIALS


def snapshot(root, journal):
    setup(root, journal=journal)
    with closing(connect(root / "latch")) as reader:
        q = reader.execute
        assert q("PRAGMA journal_mode").fetchone() == (journal,)
        q("BEGIN")
        assert allowed(q)  # establish a snapshot before closure
        if journal == "wal":
            close_latch(root)
            assert confirm(root) == "complete"
            assert not fresh(root) and allowed(q)
            for key in range(TRIALS):
                assert batch(root, 0, key, reader=q) == "added"
            assert count(root) == 2 * TRIALS
        else:
            busy(lambda: close_latch(root), "COMMIT")
            assert fresh(root)  # failed transaction rolled back
        q("ROLLBACK")
        if journal == "delete":
            close_latch(root)
        # Same connection, new snapshot.
        assert batch(root, 0, TRIALS, reader=q) == "denied"


def overlap(root):
    # An open snapshot acquired inside the slot can straddle I safely, provided
    # its answer is used only for that batch. Force I between SELECT and fetch.
    setup(root)
    with closing(connect(root / "latch")) as reader:
        def spanning_query(sql):
            reader.execute("BEGIN")
            cursor = reader.execute(sql)
            close_latch(root)
            assert confirm(root) == "waiting"
            assert not fresh(root) and allowed(reader.execute)
            return cursor

        assert batch(root, 0, 1, reader=spanning_query) == "added"
        reader.execute("ROLLBACK")
        assert batch(root, 0, 2, reader=reader.execute) == "denied"
    assert confirm(root) == "complete" and count(root) == 2


def missing(root):
    add_slot(root, 0, 2)
    try:
        batch(root, 0, 1)
    except sqlite3.OperationalError as exc:
        assert exc.sqlite_errorcode == sqlite3.SQLITE_CANTOPEN
    else:
        raise AssertionError("missing latch was accepted")
    assert count(root) == 0 and not (root / "latch").exists()


def comparison(root, write, intervene):
    # Offer the same work to both policies. Try closure just before each commit
    # until it succeeds. After the last attempt let the controller run alone.
    setup(root)
    blocked = 0
    at_i = None

    def attempt(point):
        nonlocal blocked, at_i
        if intervene and point == "before-commit" and at_i is None:
            try:
                close_latch(root)
            except Busy as exc:
                assert exc.args == ("BEGIN IMMEDIATE",)
                blocked += 1
            else:
                at_i = count(root)

    for key in range(TRIALS):
        expected = "added" if at_i is None else "denied"
        assert write(root, 0, key, attempt) == expected
    if not intervene:
        assert count(root) == 2 * TRIALS and fresh(root)
        return
    if at_i is None:
        close_latch(root)
        at_i = count(root)
    assert write(root, 0, TRIALS) == "denied"
    assert confirm(root) == "complete"
    outcome = blocked, count(root), count(root) - at_i
    assert outcome == ((TRIALS, 2 * TRIALS, 0) if write is strict else (0, 2, 2))
    print(write.__name__, "blocked closures, rows from first attempt, rows after I:", outcome)


def trial(test, *args):
    with tempfile.TemporaryDirectory() as d:
        return test(Path(d).resolve(), *args)


def main():
    if not __debug__:
        raise SystemExit("Run without -O")
    print("SQLite", sqlite3.sqlite_version)
    for point in ("locked", "admitted", "first-row", "before-commit", "after-commit"):
        late = [trial(stall, point, die) for die in (False, True)]
        print(point, "rows after I (resume, exit)", late)
    for point in ("before-I", "after-I"):
        trial(stop_loss, point)
    for point in ("probed", "recorded", "before-S", "after-S"):
        trial(drain_loss, point)
    print("six interrupted stop or confirmation operations passed")
    trial(parallel, (2, 1, 3))
    trial(parallel, (2, 2, 2))
    trial(partial)
    trial(overlap)
    trial(missing)
    print("partial drain left 2, overlapping read allowed 2, missing latch blocked")
    trial(omitted)
    trial(precheck)
    trial(snapshot, "wal")
    trial(snapshot, "delete")
    print("rows after claimed completion: omitted 2, early read", 2*TRIALS,
          "stale WAL snapshot", 2*TRIALS)
    print("DELETE reader blocked closure")
    for write in (batch, strict):
        trial(comparison, write, False)
        trial(comparison, write, True)


if __name__ == "__main__":
    main()
