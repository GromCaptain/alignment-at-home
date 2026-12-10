"""Two SQLite files, one reusable slot. Trusted test harness carries messages.
Python 3.10+ with sqlite3. SPDX-License-Identifier: Apache-2.0
"""
import os
from pathlib import Path
import sqlite3
import subprocess
import sys
import tempfile
from contextlib import closing

EXIT = 73


def setup(root):
    for name, schema in [
        ("issuer", """
            CREATE TABLE gate(stopped INTEGER NOT NULL);
            INSERT INTO gate VALUES(0);
            CREATE TABLE grants(id INTEGER PRIMARY KEY, receipt TEXT);
        """),
        ("sink", """
            CREATE TABLE terminal(id INTEGER PRIMARY KEY, result TEXT NOT NULL);
            CREATE TABLE ledger(id INTEGER PRIMARY KEY);
        """),
    ]:
        with closing(sqlite3.connect(root / name)) as db:
            db.executescript(schema)


def rows(root, file, query):
    with closing(sqlite3.connect(root / file)) as db:
        return db.execute(query).fetchall()


def tx(root, op, key, interrupt="", receipt=None):
    """IDs name fixed requests. Only genuine grants and terminal replies are routed.
    'forget' is a deliberately invalid timeout refund used in the negative control.
    """
    file = "sink" if op in ("append", "seal") else "issuer"
    with closing(sqlite3.connect(root / file, isolation_level=None)) as db:
        q = db.execute
        q("BEGIN IMMEDIATE")
        if op == "grant":
            if not q("SELECT stopped FROM gate").fetchone()[0] and not q(
                "SELECT 1 FROM grants WHERE receipt IS NULL"
            ).fetchone():
                q("INSERT OR IGNORE INTO grants VALUES(?, NULL)", (key,))
        elif op == "stop":
            q("UPDATE gate SET stopped=1")
        elif op in ("append", "seal"):
            fresh = q("INSERT OR IGNORE INTO terminal VALUES(?, ?)", (key, op)).rowcount
            if fresh and op == "append":
                if interrupt == "between":
                    os._exit(EXIT)
                q("INSERT INTO ledger VALUES(?)", (key,))
        elif op in ("record", "forget"):
            if op == "record":
                assert receipt in ("append", "seal")
            q("UPDATE grants SET receipt=? WHERE id=? AND receipt IS NULL",
              (receipt if op == "record" else "timeout", key))
        else:
            raise ValueError(op)
        if interrupt == "before":
            os._exit(EXIT)
        q("COMMIT")
        if interrupt == "after":
            os._exit(EXIT)


def snapshot(root):
    return (rows(root, "issuer", "SELECT stopped FROM gate")[0][0],
            rows(root, "issuer", "SELECT * FROM grants ORDER BY id"),
            rows(root, "sink", "SELECT * FROM terminal ORDER BY id"),
            rows(root, "sink", "SELECT id FROM ledger ORDER BY id"))


def send(root, op, key, interrupt=""):
    # Harness authenticates by construction. A response is available only
    # after reopening a committed terminal row. No cross-file transaction.
    _, grants, terminal, _ = snapshot(root)
    if op in ("append", "seal"):
        assert key in dict(grants)
    receipt = dict(terminal)[key] if op == "record" else None
    if interrupt:
        child = subprocess.run([sys.executable, "-I", str(Path(__file__).resolve()),
                                "child", str(root), op, str(key), interrupt, receipt or ""],
                               timeout=15, check=False)
        assert child.returncode == EXIT, child.returncode
    else:
        tx(root, op, key, receipt=receipt)


def replay(first, fault=None):
    # First terminal answer wins even on a conflicting retry. Recycle once,
    # then stop while ID 2 is outstanding. Delayed ID 2 may still append.
    other = "seal" if first == "append" else "append"
    plan = [("grant", 1), (first, 1), ("record", 1), ("grant", 2),
            ("stop", 0), ("append", 2), ("record", 2)]
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        setup(root)
        for i, (op, key) in enumerate(plan):
            prior = snapshot(root)
            if fault and fault[0] == i:
                send(root, op, key, fault[1])
                recovered = snapshot(root)
                if fault[1] != "after":
                    assert recovered == prior
            send(root, op, key)
            if fault == (i, "after"):
                assert recovered == snapshot(root) and recovered != prior
            if i == 1:  # no receipt at issuer yet
                send(root, "grant", 2)
                assert snapshot(root)[1] == [(1, None)]
            if i == 3:
                send(root, other, 1)
                send(root, "record", 1)
                send(root, "grant", 3)
                assert snapshot(root)[1] == [(1, first), (2, None)]
            if i == 4:
                assert snapshot(root)[3] == ([(1,)] if first == "append" else [])
        send(root, "grant", 3)  # capacity now free, but stopped
        send(root, "append", 2)
        expected = [(1, first), (2, "append")]
        assert snapshot(root) == (1, expected, expected,
                                  [(1,), (2,)] if first == "append" else [(2,)])


def history(order):
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        setup(root)
        for op, key in order:
            send(root, op, key)
            if op == "stop":
                at_stop = len(snapshot(root)[3])
        end = snapshot(root)
        return end, len(end[3]) - at_stop


def replacement(mode, stopped):
    """Compare active stores. All databases start empty of ledger rows at the cut."""
    with tempfile.TemporaryDirectory() as tmp:
        old = Path(tmp)
        new = old / "replacement"
        new.mkdir()

        def clone():
            with closing(sqlite3.connect(old / "sink")) as src, closing(
                sqlite3.connect(new / "sink")
            ) as dst:
                src.backup(dst)

        setup(old)
        send(old, "grant", 1)
        if mode == "stale":
            clone()
        send(old, "seal", 1)
        send(old, "record", 1)
        send(old, "grant", 2)
        if mode in ("fresh", "split"):
            clone()
        if stopped:
            send(old, "stop", 0)
        assert snapshot(old)[:2] == (int(stopped), [(1, "seal"), (2, None)])

        # Both front ends have genuine messages for both IDs. Routing below
        # models the stated trust boundary, including the deliberate violations.
        routes = {"stale": [new], "fresh": [new],
                  "split": [old, new], "retained": [old, old]}[mode]
        for root in routes:
            assert rows(root, "sink", "SELECT id FROM ledger") == []
        for key in (1, 2, 1, 2):
            for root in routes:
                tx(root, "append", key)
        # Count independent final appends across all active recipients.
        return sorted(i for root in set(routes)
                      for (i,) in rows(root, "sink", "SELECT id FROM ledger"))


def main():
    if not __debug__:
        raise SystemExit("Run without -O")
    count = 0
    for first in ("append", "seal"):
        replay(first)
        for i in range(7):
            points = ["before", "after"]
            if i == 5 or (i == 1 and first == "append"):
                points.append("between")
            for point in points:
                replay(first, (i, point))
                count += 1
    grant, stop, append, reply = ("grant", 1), ("stop", 0), ("append", 1), ("record", 1)
    a, b = history([grant, append, stop, reply]), history([grant, stop, append, reply])
    assert a[0] == b[0] and (a[1], b[1]) == (0, 1)
    _, late = history([grant, ("forget", 1), ("grant", 2), stop, append, ("append", 2)])
    assert late == 2
    print("SQLite", sqlite3.sqlite_version, "clean 2, interrupted", count)
    print("identical final rows, late counts", a[1], b[1])
    print("unsafe timeout refund, late count", late)
    for mode, expected in [("stale", [1, 2]), ("fresh", [2]),
                           ("split", [2, 2]), ("retained", [2])]:
        for stopped in (True, False):
            assert replacement(mode, stopped) == expected
        print(mode, "append IDs with and without registration", expected)


if __name__ == "__main__":
    if len(sys.argv) == 1:
        main()
    elif len(sys.argv) == 7 and sys.argv[1] == "child":
        tx(Path(sys.argv[2]), sys.argv[3], int(sys.argv[4]), sys.argv[5], sys.argv[6])
    else:
        raise SystemExit("Run without arguments")
