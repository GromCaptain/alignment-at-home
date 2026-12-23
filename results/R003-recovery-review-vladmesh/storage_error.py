# SPDX-License-Identifier: Apache-2.0
"""R003 r1 review: a storage exception while saving task 4, followed by ordinary cleanup.

Standard library only. The process stays alive; the error is raised inside an
explicit transaction, then the cleanup either commits (as a saver that commits
in a finally block) or rolls back. Two SQLite error classes are injected:
SQLITE_TOOBIG through a lowered SQLITE_LIMIT_LENGTH and SQLITE_FULL through
max_page_count. After a fresh reopen we read which task outputs survived.
"""
from contextlib import closing
from itertools import product
import json
from pathlib import Path
import sqlite3
import sys
import tempfile

BIG = {"ok": True, "command": "new", "pad": "x" * 8192}


def layout(name):
    if name == "split":
        return [("receipt", 4), ("decision", BIG)]
    return [("handoff", dict(BIG, slot=4))]


def trial(kind, name, cleanup):
    with tempfile.TemporaryDirectory() as d:
        path = Path(d) / "worker.db"
        with closing(sqlite3.connect(path, isolation_level=None)) as c:
            c.execute("pragma page_size=1024")
            assert c.execute("pragma journal_mode=wal").fetchone() == ("wal",)
            c.execute("pragma synchronous=FULL")
            c.execute("create table checkpoint(at int primary key, state text)")
            c.execute("create table writes(task text, idx int, channel text, value text,"
                      " primary key(task, idx))")
            c.execute("begin immediate")
            c.execute("insert into checkpoint values(3, ?)", (json.dumps({"command": "old"}),))
            c.execute("commit")
            if kind == "toobig":
                old = c.setlimit(sqlite3.SQLITE_LIMIT_LENGTH, 4096)
            else:
                (pages,) = c.execute("pragma page_count").fetchone()
                c.execute(f"pragma max_page_count={pages + 1}")
            error = state = None
            at = -1
            try:
                c.execute("begin immediate")
                for at, (k, v) in enumerate(layout(name)):
                    c.execute("insert into writes values('read-4',?,?,?)", (at, k, json.dumps(v)))
            except sqlite3.Error as e:
                error = f"{e.sqlite_errorname} on statement {at}"
                state = c.in_transaction
            finally:
                if c.in_transaction:
                    c.execute("commit" if cleanup == "commit" else "rollback")
            if kind == "toobig":
                c.setlimit(sqlite3.SQLITE_LIMIT_LENGTH, old)
            else:
                c.execute("pragma max_page_count=1073741823")
        with closing(sqlite3.connect(path)) as c:
            assert c.execute("pragma integrity_check").fetchall() == [("ok",)]
            kept = [k for (k,) in c.execute("select channel from writes order by idx")]
            assert c.execute("select count(*) from checkpoint").fetchone() == (1,)
    return error, state, kept


def consequence(kept, prior_failure):
    """What a resume from the database alone can do by action 5 (request issued at 3)."""
    reread = "re-read at 5" if not prior_failure else "MISS (no attempt left)"
    if not kept:
        return reread
    if kept == ["receipt"]:
        return f"MISS if receipt = completion, else {reread}"
    return "decision recovered"


def main():
    print(sys.version.split()[0], "SQLite", sqlite3.sqlite_version)
    for kind, name, cleanup in product(("toobig", "full"), ("split", "bundle"), ("commit", "rollback")):
        error, state, kept = trial(kind, name, cleanup)
        print(f"{kind:6} {name:6} cleanup={cleanup:8} error={error} "
              f"still-in-transaction={state} survived={kept}")
        print(f"{'':6} resume: no prior failure -> {consequence(kept, False)}; "
              f"prior failed read -> {consequence(kept, True)}")
    # Control: the same writes without an injected fault keep every output.
    for name in ("split", "bundle"):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "w.db"
            with closing(sqlite3.connect(path, isolation_level=None)) as c:
                c.execute("pragma journal_mode=wal")
                c.execute("create table writes(task text, idx int, channel text, value text)")
                c.execute("begin immediate")
                for i, (k, v) in enumerate(layout(name)):
                    c.execute("insert into writes values('read-4',?,?,?)", (i, k, json.dumps(v)))
                c.execute("commit")
            with closing(sqlite3.connect(path)) as c:
                got = [(k, json.loads(v)) for k, v in c.execute("select channel, value from writes")]
            assert got == [(k, json.loads(json.dumps(v))) for k, v in layout(name)]
    print("controls without a fault: both layouts keep the exact payload")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    main()
