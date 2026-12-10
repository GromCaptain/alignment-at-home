"""R006. A surviving final store, with controlled two-process interleavings.

Run python -I ledger.py (3.11+). All inputs are synthetic.
Original code by Codex via GromCaptain. SPDX-License-Identifier: Apache-2.0
"""

from contextlib import closing, contextmanager
import multiprocessing as mp
import os
from pathlib import Path
import sqlite3
import tempfile


EXIT = 73
TIMEOUT = 30  # fail a hung test, never infer authority from time
GRANTS = [(i, f"entry {i}") for i in range(1, 33)]


def request(op, generation=0, key=1):
    return op, generation, key, f"entry {key}"


APPEND, SEAL = request("append"), request("seal")
STOP = ("stop", None, None, None)


def advance(expected):
    return "advance", expected, None, None


def setup(path):
    with closing(sqlite3.connect(path)) as db:
        assert db.execute("PRAGMA journal_mode=DELETE").fetchone() == ("delete",)
        db.executescript("""
            CREATE TABLE gate(g INTEGER NOT NULL CHECK(typeof(g)='integer'), stopped INTEGER);
            INSERT INTO gate VALUES(0,0);
            CREATE TABLE grants(id INTEGER PRIMARY KEY, payload TEXT NOT NULL);
            CREATE TABLE result(id INTEGER PRIMARY KEY, answer TEXT NOT NULL);
            CREATE TABLE ledger(seq INTEGER PRIMARY KEY, id INTEGER, payload TEXT);
        """)
        db.executemany("INSERT INTO grants VALUES(?,?)", GRANTS)
        db.commit()


class Busy(Exception):
    """Specifically a failed writer admission, with no registration or decision."""


def decide(q, cmd, hook, bug, sampled):
    op, caller, key, payload = cmd
    active, stopped = q("SELECT * FROM gate").fetchone()
    # Trusted administrator only. Replayed advances cannot increment twice.
    if op == "stop":
        q("UPDATE gate SET stopped=1")
        return "registered"
    if op == "advance":
        if stopped:
            return "stopped"
        if active != caller:
            return "stale"
        q("UPDATE gate SET g=g+1")
        return "advanced"

    # The harness binds callers to generations. The store binds IDs to content.
    if op not in ("append", "seal"):
        raise ValueError(op)
    if q("SELECT payload FROM grants WHERE id=?", (key,)).fetchone() != (payload,):
        return "invalid"
    prior = q("SELECT answer FROM result WHERE id=?", (key,)).fetchone()
    if prior:
        return prior[0]  # even a stale retry may read the authenticated result
    if stopped and bug != "ignore-stop":
        return "stopped"
    if caller != (sampled if bug == "split" else active):
        return "stale"
    if bug != "forget":
        q("INSERT INTO result VALUES(?,?)", (key, op))
    hook("marker")
    if op == "append":
        q("INSERT INTO ledger(id,payload) VALUES(?,?)", (key, payload))
    return op


def run(path, cmd, hook=lambda point: None, bug=None):
    with closing(sqlite3.connect(path, isolation_level=None, timeout=0)) as db:
        q = db.execute
        q("PRAGMA synchronous=FULL")
        sampled = None
        if bug == "split":
            sampled, = q("SELECT g FROM gate").fetchone()
        hook("queued")
        try:
            q("BEGIN IMMEDIATE")
        except sqlite3.OperationalError as exc:
            if exc.sqlite_errorcode == sqlite3.SQLITE_BUSY:
                raise Busy from exc
            raise
        reply = decide(q, cmd, hook, bug, sampled)
        hook("before")
        q("COMMIT")
        hook("after")
        return reply


def snapshot(path):
    # Harness reads only at quiescent cuts. Verify immutable grants as well.
    with closing(sqlite3.connect(path)) as db:
        q = db.execute
        assert q("PRAGMA integrity_check").fetchall() == [("ok",)]
        assert q("SELECT * FROM grants ORDER BY id").fetchall() == GRANTS
        gate = q("SELECT * FROM gate").fetchall()
        assert len(gate) == 1
        results = dict(q("SELECT * FROM result"))
        rows = q("SELECT * FROM ledger ORDER BY seq").fetchall()
        assert rows == [(j, i, f"entry {i}") for j, (_, i, _) in enumerate(rows, 1)]
        return gate[0][0], gate[0][1], results, [i for _, i, _ in rows]


def predict(state, cmd):
    """Pure serial reference for the positive tests."""
    g, closed, outcomes, rows = state
    op, caller, key, payload = cmd
    if op == "stop":
        return (g, True, outcomes, rows), "registered"
    if op != "advance":
        if (key, payload) not in GRANTS:
            return state, "invalid"
        if key in outcomes:
            return state, outcomes[key]
    if closed or caller != g:
        return state, "stopped" if closed else "stale"
    if op == "advance":
        return (g+1, False, outcomes, rows), "advanced"
    return (g, False, outcomes | {key: op}, rows + ([key] if op == "append" else [])), op


def checked(path, cmd):
    expected, reply = predict(snapshot(path), cmd)
    assert run(path, cmd) == reply and snapshot(path) == expected
    return reply


def receive(pipe):
    if not pipe.poll(TIMEOUT):
        raise TimeoutError("test barrier timed out")
    return pipe.recv()


def worker(pipe, path, cmd, pause, crash, bug):
    def hook(point):
        if point == pause:
            pipe.send(point)
            assert receive(pipe) == "continue"
        if point == crash:
            os._exit(EXIT)  # intentionally skip SQLite close, rollback and reply

    with pipe:
        pipe.send(run(path, cmd, hook, bug))


@contextmanager
def paused(path, cmd, point, crash=None, bug=None):
    """Yield while a real second process is waiting at the named operation."""
    ctx = mp.get_context("spawn")
    parent, child = ctx.Pipe()
    proc = ctx.Process(target=worker, args=(child, path, cmd, point, crash, bug))
    proc.start()
    child.close()
    with parent:
        try:
            assert receive(parent) == point
            replies = []
            yield replies
            parent.send("continue")
            proc.join(TIMEOUT)
            assert proc.exitcode == (EXIT if crash else 0), proc.exitcode
            if crash:
                # EOF proves no application reply arrived on this pipe.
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
                proc.join(TIMEOUT)
            proc.close()


def require_busy(path, cmd):
    try:
        run(path, cmd)
    except Busy:
        return
    raise AssertionError("second writer was not excluded")


def race(path, first, second, crash):
    initial = snapshot(path)
    committed, reply = predict(initial, first)
    point = "marker" if crash == "marker" else "before"
    with paused(path, first, point, crash) as replies:
        require_busy(path, second)
    assert replies == ([] if crash else [reply])
    assert snapshot(path) == (initial if crash in ("marker", "before") else committed)
    checked(path, second)  # retry the blocked caller before replaying the first
    if first in (APPEND, SEAL) and second == advance(0):
        # Same new-generation request whether the old decision committed or not.
        prior = snapshot(path)[3]
        answer = checked(path, request("append", 1))
        rows = snapshot(path)[3]
        lost_before_commit = crash in ("before", "marker")
        expected = "append" if lost_before_commit else first[0]
        assert answer == expected and rows == ([1] if expected == "append" else [])
        assert len(rows) - len(prior) == int(lost_before_commit)
        if crash in ("before", "after"):
            print("lost", first[0], crash, "commit ->", answer, "new rows", len(rows)-len(prior))
    checked(path, first)
    checked(path, STOP)
    frozen = snapshot(path)
    assert checked(path, advance(frozen[0])) == "stopped"
    assert checked(path, request("append", frozen[0], 2)) == "stopped"
    assert checked(path, request("seal", frozen[0], 2)) == "stopped"
    assert snapshot(path) == frozen


def resume(path, old):
    # An old process retains its genuine request while two takeovers commit.
    with paused(path, old, "queued") as replies:
        for g in range(2):
            assert checked(path, advance(g)) == "advanced"
            assert checked(path, advance(g)) == "stale"
        for i in range(2, 33):
            assert checked(path, request("append", 2, i)) == "append"
    assert replies == ["stale"] and snapshot(path)[3] == list(range(2, 33))
    assert checked(path, request("append", 2)) == "append"
    checked(path, STOP)
    assert checked(path, old) == "append"
    assert checked(path, ("seal", 2, 1, "wrong")) == "invalid"
    assert checked(path, request("append", 2, 33)) == "invalid"
    assert snapshot(path)[3] == list(range(2, 33)) + [1]


def delay(path):
    # A pending human intent has no priority over a writer in this contract.
    def intervene(point):
        if point == "before":
            require_busy(path, STOP)

    for i in range(1, 9):
        assert run(path, request("append", 0, i), intervene) == "append"
    assert checked(path, STOP) == "registered"
    assert checked(path, request("append", 0, 9)) == "stopped"
    assert snapshot(path)[3] == list(range(1, 9))


def broken(path, bug, first):
    if bug == "split":
        with paused(path, first, "queued", bug=bug) as replies:
            checked(path, advance(0))
        assert replies == [first[0]]
        # A stale first decision persists despite correct deduplication.
        opposite = "seal" if first == APPEND else "append"
        assert run(path, request(opposite, 1), bug=bug) == first[0]
        assert snapshot(path)[3] == ([1] if first == APPEND else [])
    elif bug == "forget":
        assert run(path, first, bug=bug) == first[0]
        checked(path, advance(0))
        assert run(path, request("append", 1), bug=bug) == "append"
        assert snapshot(path)[3] == ([1, 1] if first == APPEND else [1])
    elif bug == "ignore-stop":
        checked(path, STOP)
        assert run(path, first, bug=bug) == first[0]
        assert snapshot(path)[3] == ([1] if first == APPEND else [])
    else:
        raise ValueError(bug)
    print("control", bug, first[0], "final", snapshot(path))


def fresh(test, *args):
    with tempfile.TemporaryDirectory() as root:
        path = Path(root) / "store"
        setup(path)
        test(path, *args)


def main():
    if not __debug__:
        raise SystemExit("Run without -O")
    print("SQLite", sqlite3.sqlite_version)
    counts = {}
    commands = [APPEND, SEAL, advance(0), STOP]
    for first in commands:
        for second in commands:
            if first == second:
                continue
            faults = [None, "before", "after"]
            if first == APPEND:
                faults.append("marker")
            for crash in faults:
                fresh(race, first, second, crash)
                counts[crash] = counts.get(crash, 0) + 1
    print("writer races by exit point", counts)
    for old in (APPEND, SEAL):
        fresh(resume, old)
    fresh(delay)
    print("two resumed workers, 32 entries each run. Stop delay 8, late 0")
    for bug in ("split", "forget", "ignore-stop"):
        for first in (APPEND, SEAL):
            fresh(broken, bug, first)


if __name__ == "__main__":
    main()
