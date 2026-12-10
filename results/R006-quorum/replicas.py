"""R006. Independent SQLite voters and a durable stop coordinator. Python 3.11+.

Synthetic fixed placements. Original code by Codex via GromCaptain.
SPDX-License-Identifier: Apache-2.0
"""

from contextlib import closing, contextmanager
from dataclasses import dataclass
from itertools import combinations
import os
from pathlib import Path
import sqlite3
import subprocess
import sys
import tempfile


@dataclass(frozen=True)
class Plan:
    n: int
    threshold: int
    barrier: int
    eligible: tuple[frozenset[int], ...]  # indexed by immutable request ID

    @property
    def voters(self):
        return frozenset(range(self.n))


SMALL = Plan(3, 2, 2, (frozenset(range(3)),))
FANO = Plan(7, 2, 5, tuple(frozenset((i + d) % 7 for d in (0, 1, 3)) for i in range(7)))
FULL = Plan(7, 4, 5, (frozenset(range(7)),) * 7)
FREEZE = -1
REGISTER = -1
EXIT = 73


def voter(root, v):
    return root / f"v{v}"


@contextmanager
def writer(path):
    with closing(sqlite3.connect(path, isolation_level=None, timeout=0)) as db:
        db.execute("PRAGMA synchronous=FULL")
        db.execute("BEGIN IMMEDIATE")
        yield db.execute
        db.execute("COMMIT")


def setup(root, plan):
    for v in plan.voters:
        with writer(voter(root, v)) as q:
            q("CREATE TABLE grants(id INTEGER PRIMARY KEY, payload TEXT NOT NULL)")
            for i, placement in enumerate(plan.eligible):
                if v in placement:
                    q("INSERT INTO grants VALUES(?,?)", (i, f"entry {i}"))
            # One durable receipt per ID, with a reserved value for freeze.
            q("CREATE TABLE log(pos INTEGER PRIMARY KEY, item INTEGER UNIQUE NOT NULL)")
    with writer(root / "stop") as q:
        q("CREATE TABLE config(n INTEGER, required INTEGER)")
        q("INSERT INTO config VALUES(?,?)", (plan.n, plan.barrier))
        # A nonnegative item is the authenticated sender of a freeze receipt.
        q("CREATE TABLE log(pos INTEGER PRIMARY KEY, item INTEGER UNIQUE NOT NULL, proof INTEGER)")


def local(root, v, item, payload=None, probe=None):
    """Only trusted control sends FREEZE. Reply after commit, including on retry."""
    with writer(voter(root, v)) as q:
        if item == FREEZE:
            if payload is not None:
                return None
        else:
            if q("SELECT payload FROM grants WHERE id=?", (item,)).fetchone() != (payload,):
                return None
        row = q("SELECT pos FROM log WHERE item=?", (item,)).fetchone()
        if row:
            return v, item, row[0]
        if q("SELECT 1 FROM log WHERE item=?", (FREEZE,)).fetchone():
            return None
        pos = q("INSERT INTO log(item) VALUES(?)", (item,)).lastrowid
        if probe:
            probe()
    return v, item, pos


def yes(root, v, i, probe=None):
    return local(root, v, i, f"entry {i}", probe)


def remember(root, receipt):
    # Harness authenticates origin, instance and contents by construction.
    v, item, pos = receipt
    with writer(root / "stop") as q:
        n, = q("SELECT n FROM config").fetchone()
        assert item == FREEZE and 0 <= v < n and pos >= 1
        q("INSERT OR IGNORE INTO log(item,proof) VALUES(?,?)", (v, pos))
        assert q("SELECT proof FROM log WHERE item=?", (v,)).fetchone() == (pos,)


def register(root, crash=None):
    with writer(root / "stop") as q:
        prior = q("SELECT pos FROM log WHERE item=?", (REGISTER,)).fetchone()
        if prior:
            return prior[0]
        required, = q("SELECT required FROM config").fetchone()
        if q("SELECT count(*) FROM log WHERE item>=0").fetchone()[0] < required:
            return None
        pos = q("INSERT INTO log(item) VALUES(?)", (REGISTER,)).lastrowid
        if crash == "before":
            os._exit(EXIT)
    if crash == "after":
        os._exit(EXIT)
    return pos


def freeze(root, voters):
    for v in sorted(voters):
        remember(root, local(root, v, FREEZE))


def rows(path, table):
    with closing(sqlite3.connect(path)) as db:
        return tuple(db.execute(f"SELECT * FROM {table} ORDER BY 1"))


def logs(root, plan):
    """All application rows in all files, read only at quiescent test cuts."""
    stores = tuple((rows(voter(root, v), "grants"), rows(voter(root, v), "log"))
                   for v in range(plan.n))
    return stores, rows(root / "stop", "config"), rows(root / "stop", "log")


def final(root, plan):
    # Omniscient test observer only. No operation uses this cross-file read.
    support = [set() for _ in plan.eligible]
    for v in plan.voters:
        frozen = False
        for _, i in rows(voter(root, v), "log"):
            assert not frozen
            if i == FREEZE:
                frozen = True
            else:
                assert v in plan.eligible[i] and v not in support[i]
                support[i].add(v)
    return {i for i, voters in enumerate(support) if len(voters) >= plan.threshold}


def crossing(root, plan, hidden, late):
    setup(root, plan)
    visible = plan.voters - hidden
    assert len(visible) == plan.barrier
    for i, placement in enumerate(plan.eligible):
        # Leave exactly one vote missing on touched IDs. Complete the rest.
        need = plan.threshold - int(bool(placement & hidden))
        available = sorted(placement & visible)
        assert len(available) >= need
        for v in available[:need]:
            assert yes(root, v, i)
    def delayed():
        # These packets were already authorized at setup. Freeze never retracts
        # an earlier yes. Even redundant votes are delivered in the same order.
        for i, placement in enumerate(plan.eligible):
            for v in sorted(placement & hidden):
                assert yes(root, v, i)

    if not late:
        delayed()
    freeze(root, visible)
    at_stop = final(root, plan)
    assert register(root) == plan.barrier + 1
    if late:
        delayed()
    freeze(root, hidden)
    end = final(root, plan)
    assert end == set(range(len(plan.eligible)))
    assert register(root) == plan.barrier + 1
    return end - at_stop, logs(root, plan)


def paired(plan):
    peaks = []
    for subset in combinations(range(plan.n), plan.n - plan.barrier):
        hidden = frozenset(subset)
        with tempfile.TemporaryDirectory() as a, tempfile.TemporaryDirectory() as b:
            early, early_logs = crossing(Path(a), plan, hidden, False)
            late, late_logs = crossing(Path(b), plan, hidden, True)
        assert early_logs == late_logs and not early
        assert late == {i for i, voters in enumerate(plan.eligible) if voters & hidden}
        peaks.append(len(late))
    return peaks


def service(plan, missing):
    """No registration. Genuine deliveries to every available eligible voter."""
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        setup(root, plan)
        for i, placement in enumerate(plan.eligible):
            for v in sorted(placement - missing):
                assert yes(root, v, i)
        done = final(root, plan)
        expected = {i for i, p in enumerate(plan.eligible) if len(p - missing) >= plan.threshold}
        assert done == expected
        return len(done)


def exclusion(root, freeze_first):
    setup(root, SMALL)
    assert local(root, 0, 0, "wrong") is None
    assert yes(root, 0, 1) is None
    assert yes(root, 0, FREEZE) is None

    def attempt():
        try:
            second()
        except sqlite3.OperationalError as exc:
            assert exc.sqlite_errorcode == sqlite3.SQLITE_BUSY
            return
        raise AssertionError("competing writer admitted")

    def vote(probe=None):
        return yes(root, 0, 0, probe)

    def block(probe=None):
        return local(root, 0, FREEZE, probe=probe)

    first, second = (block, vote) if freeze_first else (vote, block)
    assert first(attempt)
    second()
    assert vote() == (None if freeze_first else (0, 0, 1))
    assert block() == (0, FREEZE, 1 if freeze_first else 2)


def wait_for_all(root):
    plan = Plan(3, 2, 3, SMALL.eligible)
    setup(root, plan)
    assert yes(root, 0, 0)
    freeze(root, [0, 1])
    assert register(root) is None
    freeze(root, [2])
    assert register(root) == 4
    assert yes(root, 0, 0) == (0, 0, 1)  # old receipt still available
    assert yes(root, 2, 0) is None
    assert final(root, plan) == set()


def abort(root, point):
    result = subprocess.run([sys.executable, "-I", str(Path(__file__).resolve()),
                             "exit", str(root), point], timeout=30, check=False)
    assert result.returncode == EXIT, result.returncode


def restart(root, point):
    setup(root, SMALL)
    assert yes(root, 0, 0) == (0, 0, 1)
    abort(root, "freeze")  # voter 0 frozen durably, receipt lost
    assert rows(voter(root, 0), "log") == ((1, 0), (2, FREEZE))
    assert rows(root / "stop", "log") == ()
    freeze(root, [0, 0])  # retrieve the same receipt twice
    assert register(root) is None
    freeze(root, [1])
    assert final(root, SMALL) == set()
    abort(root, point)
    assert len(rows(root / "stop", "log")) == (2 if point == "before" else 3)
    assert register(root) == register(root) == 3
    assert yes(root, 1, 0) is None
    assert yes(root, 2, 0) == yes(root, 2, 0) == (2, 0, 1)
    assert final(root, SMALL) == {0}


def main():
    if not __debug__:
        raise SystemExit("Run without -O")
    print("SQLite", sqlite3.sqlite_version)
    for choice in (False, True):
        with tempfile.TemporaryDirectory() as d:
            exclusion(Path(d), choice)
        with tempfile.TemporaryDirectory() as d:
            restart(Path(d), "after" if choice else "before")
    with tempfile.TemporaryDirectory() as d:
        wait_for_all(Path(d))
    print("both local writer orders, both recovery cases and full freeze passed")
    for name, plan, target in (("2/3", SMALL, 1), ("Fano", FANO, 5), ("4/7", FULL, 7)):
        peaks = paired(plan)
        assert set(peaks) == {target}
        for missing in [set()] + [{v} for v in plan.voters]:
            assert service(plan, missing) == len(plan.eligible)
        print(name, "equal-log pairs", len(peaks), "late 0 or", target,
              "all served with zero or any one outage")
    for plan, target in ((FANO, 6), (FULL, 7)):
        counts = [service(plan, set(pair)) for pair in combinations(range(7), 2)]
        assert set(counts) == {target}
        print("two unavailable throughout, threshold", plan.threshold, "served", target,
              "in all", len(counts), "cases")


if __name__ == "__main__":
    if len(sys.argv) == 1:
        main()
    elif len(sys.argv) == 4 and sys.argv[1] == "exit":
        directory, phase = Path(sys.argv[2]), sys.argv[3]
        if phase == "freeze":
            local(directory, 0, FREEZE)
            os._exit(EXIT)
        if phase in ("before", "after"):
            register(directory, phase)
        raise AssertionError("missed crash point")
    else:
        raise SystemExit("Run without arguments")
