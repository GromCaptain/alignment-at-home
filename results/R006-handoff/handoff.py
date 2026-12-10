"""R006. Trusted local routing among fixed SQLite files. Python 3.11+.
SPDX-License-Identifier: Apache-2.0
"""
from contextlib import closing, contextmanager
from pathlib import Path
import sqlite3
import tempfile


@contextmanager
def tx(path):
    with closing(sqlite3.connect(path, timeout=0, isolation_level=None)) as db:
        db.execute("BEGIN IMMEDIATE")
        yield db.execute
        db.execute("COMMIT")  # closing an uncommitted connection rolls back


def setup(root):
    with tx(root / "issuer") as q:
        q("CREATE TABLE gate(stopped INTEGER)")
        q("INSERT INTO gate VALUES(0)")
        q("CREATE TABLE grants(id INTEGER PRIMARY KEY, reply TEXT)")
        q("CREATE INDEX pending ON grants(id) WHERE reply IS NULL")
    for generation in range(3):
        with tx(root / str(generation)) as q:
            q("CREATE TABLE control(phase TEXT, high INTEGER)")
            q("INSERT INTO control VALUES(?,0)", ("active" if generation == 0 else "new",))
            q("CREATE TABLE exceptions(id INTEGER PRIMARY KEY, reply TEXT NOT NULL)")
            q("CREATE TABLE ledger(id INTEGER PRIMARY KEY)")


def issue(root, k):
    with tx(root / "issuer") as q:
        if q("SELECT stopped FROM gate").fetchone()[0]:
            return None
        if q("SELECT count(*) FROM grants WHERE reply IS NULL").fetchone()[0] >= k:
            return None
        return q("INSERT INTO grants(reply) VALUES(NULL)").lastrowid


def stop(root):
    with tx(root / "issuer") as q:
        q("UPDATE gate SET stopped=1")


def receipt(root, i, result):
    assert result in ("append", "seal")
    with tx(root / "issuer") as q:
        previous, = q("SELECT reply FROM grants WHERE id=?", (i,)).fetchone()
        assert previous in (None, result)
        q("UPDATE grants SET reply=? WHERE id=?", (result, i))


def lookup(q, high, i):
    row = q("SELECT reply FROM exceptions WHERE id=?", (i,)).fetchone()
    return row[0] if row else ("reject" if i <= high else "open")


def apply(path, i, op, probe=None):
    # The caller supplies only genuine issued IDs. No issuer read here.
    assert op in ("append", "seal")
    with tx(path) as q:
        phase, high = q("SELECT * FROM control").fetchone()
        if phase != "active":
            return "inactive"
        result = lookup(q, high, i)
        if result == "open":
            q("INSERT OR REPLACE INTO exceptions VALUES(?,?)", (i, op))
            if probe:
                probe()
            if op == "append":
                q("INSERT INTO ledger VALUES(?)", (i,))
            return op
        return result


def freeze(path, probe=None):
    with tx(path) as q:
        phase, = q("SELECT phase FROM control").fetchone()
        assert phase in ("active", "frozen")
        q("UPDATE control SET phase='frozen'")
        if probe:
            probe()


def snapshot(root):
    with tx(root / "issuer") as q:
        high, = q("SELECT coalesce(max(id),0) FROM grants").fetchone()
        pending = [i for i, in q("SELECT id FROM grants WHERE reply IS NULL ORDER BY id")]
        return high, pending


def pack(root, source, cut):
    # Precondition: this cut was taken AFTER freeze. The negative control
    # deliberately violates that ordering. Read only the requested keys.
    high, pending = cut
    with tx(root / str(source)) as q:
        phase, old_high = q("SELECT * FROM control").fetchone()
        assert phase == "frozen"
        entries = [(i, lookup(q, old_high, i)) for i in pending]
        assert all(v in ("open", "append", "seal") for _, v in entries)
    return source + 1, high, entries


def install(root, packet, probe=None):
    target, high, entries = packet
    with tx(root / str(target)) as q:
        if q("SELECT phase FROM control").fetchone()[0] != "new":
            return False
        for i, result in entries:
            q("INSERT INTO exceptions VALUES(?,?)", (i, result))
        if probe:
            probe()
        q("UPDATE control SET phase='active', high=?", (high,))
        return True


def busy(operation):
    try:
        operation()
    except sqlite3.OperationalError as exc:
        assert exc.sqlite_errorcode == sqlite3.SQLITE_BUSY
        return
    raise AssertionError("competing writer was not excluded")


class Interrupted(Exception):
    pass


def fail():
    raise Interrupted


def rollback(operation):
    try:
        operation(fail)
    except Interrupted:
        return
    raise AssertionError("interruption point missed")


def ledger(root):
    out = []
    for generation in range(3):
        with tx(root / str(generation)) as q:
            out.extend(i for i, in q("SELECT id FROM ledger"))
    return sorted(out)


def race(root, winner, op):
    old, new, last = (root / str(i) for i in range(3))
    assert issue(root, 2) == 1
    assert apply(old, 1, "seal") == "seal"
    receipt(root, 1, "seal")
    assert issue(root, 2) == 2
    rollback(lambda hook: freeze(old, hook))
    if winner == "request":
        assert apply(old, 2, op, lambda: busy(lambda: freeze(old))) == op
        freeze(old)
    else:
        freeze(old, lambda: busy(lambda: apply(old, 2, op)))
    assert apply(old, 2, op) == "inactive"
    freeze(old)  # lost freeze reply
    packet = pack(root, 0, snapshot(root))
    expected = op if winner == "request" else "open"
    assert packet == (1, 2, [(2, expected)])
    assert issue(root, 2) == 3  # issued during gap, above watermark
    assert issue(root, 2) is None
    assert apply(new, 3, "append") == "inactive"
    rollback(lambda hook: install(root, packet, hook))
    assert apply(new, 3, "append") == "inactive"
    stop(root)
    before = ledger(root)
    assert install(root, packet)
    assert apply(new, 1, "append") == "reject"
    assert apply(new, 2, "append") == ("append" if expected == "open" else expected)
    # A replay must not overwrite ID 2 or reopen a frozen generation.
    assert not install(root, packet)
    freeze(new)
    next_packet = pack(root, 1, snapshot(root))
    assert not install(root, packet)
    assert apply(new, 3, "append") == "inactive"
    assert install(root, next_packet)
    result = "seal" if expected == "seal" else "append"
    assert apply(last, 2, "append") == result
    receipt(root, 2, result)
    receipt(root, 2, result)
    assert apply(last, 3, "append") == "append"
    receipt(root, 3, "append")
    assert issue(root, 2) is None
    assert snapshot(root) == (3, [])
    assert before == ([2] if winner == "request" and op == "append" else [])
    assert ledger(root) == ([3] if result == "seal" else [2, 3])
    return len(ledger(root)) - len(before)


def ongoing(root):
    old, new = root / "0", root / "1"
    for i in range(1, 101):
        assert issue(root, 2) == i
        result = apply(old, i, "append")
        if i != 1 and i != 100:
            receipt(root, i, result)
    freeze(old)
    first = pack(root, 0, snapshot(root))
    assert first == (1, 100, [(1, "append"), (100, "append")])
    receipt(root, 100, "append")  # late receipt shrinks next attempt
    assert issue(root, 2) == 101
    second = pack(root, 0, snapshot(root))
    assert second == (1, 101, [(1, "append"), (101, "open")])
    assert install(root, second) and not install(root, first)
    assert apply(new, 100, "append") == "reject"
    receipt(root, 1, apply(new, 1, "append"))
    receipt(root, 101, apply(new, 101, "append"))
    assert issue(root, 2) == 102
    receipt(root, 102, apply(new, 102, "append"))
    assert ledger(root) == list(range(1, 103)) and snapshot(root) == (102, [])


def too_early(root):
    cut = snapshot(root)  # invalid optimization
    assert issue(root, 1) == 1
    receipt(root, 1, apply(root / "0", 1, "seal"))
    assert issue(root, 1) == 2
    freeze(root / "0")
    stop(root)
    assert install(root, pack(root, 0, cut))
    for i in (1, 2):
        assert apply(root / "1", i, "append") == "append"
    assert ledger(root) == [1, 2]


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O")
    print("SQLite", sqlite3.sqlite_version)
    for winner in ("request", "freeze"):
        for op in ("append", "seal"):
            with tempfile.TemporaryDirectory() as d:
                setup(Path(d))
                print(winner, op, "late", race(Path(d), winner, op))
    for trial in (ongoing, too_early):
        with tempfile.TemporaryDirectory() as d:
            setup(Path(d))
            trial(Path(d))
            print(trial.__name__, "passed")
