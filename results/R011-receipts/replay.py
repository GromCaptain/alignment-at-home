# SPDX-License-Identifier: Apache-2.0
"""One reservation, two local files. Run with python -I -S -B replay.py."""

from contextlib import closing, contextmanager
import os
from pathlib import Path
import sqlite3
import subprocess
import sys
from tempfile import TemporaryDirectory


POLICIES = ("retry", "mark", "live", "first", "joint")
EXIT = 71


@contextmanager
def fresh():
    with TemporaryDirectory() as name:
        root = Path(name)
        for side in "AB":
            with closing(sqlite3.connect(root / side)) as db:
                assert db.execute("PRAGMA journal_mode=DELETE").fetchone() == ("delete",)
                db.execute("CREATE TABLE events (kind TEXT PRIMARY KEY NOT NULL)")
        yield root


def uri(root, side):
    return (root / side).as_uri() + "?mode=rw"


@contextmanager
def connect(root, side, attach=False):
    with closing(sqlite3.connect(uri(root, side), uri=True, timeout=0,
                                 isolation_level=None)) as db:
        if attach:
            db.execute("ATTACH DATABASE ? AS peer", (uri(root, "A" if side == "B" else "B"),))
        for schema in (("main", "peer") if attach else ("main",)):
            db.execute(f"PRAGMA {schema}.synchronous=FULL")
            assert db.execute(f"PRAGMA {schema}.journal_mode").fetchone() == ("delete",)
            assert db.execute(f"PRAGMA {schema}.synchronous").fetchone() == (2,)
        yield db


def rows(db, schema="main"):
    sql = f"SELECT kind FROM {schema}.events ORDER BY rowid"
    return "".join(r[0] for r in db.execute(sql))


def read(root, side):
    with connect(root, side) as db:
        return rows(db)


def observe(root):
    # Called only between operations with no competing writer.
    return read(root, "A"), read(root, "B")


def apply(root, policy, op, cut=None, between=None):
    """The driver delivers only generated messages. A return means processed."""
    def stop(point):
        if cut == point:
            os._exit(EXIT)  # child only, no close, rollback or reply

    def add(kind, schema="main"):
        db.execute(f"INSERT INTO {schema}.events VALUES (?)", (kind,))
        stop(kind)

    shared = op == "P" and policy == "live"
    with connect(root, "A" if op in "RCJ" else "B", shared or op == "J") as db:
        db.execute("BEGIN IMMEDIATE")
        stop("before")
        seen = rows(db)
        if op == "R":
            if not seen:
                add("R")
        elif op == "J":
            assert policy == "joint"
            assert ("C" in seen) == ("V" in rows(db, "peer"))
            if "C" not in seen:
                add("C")
                add("V", "peer")
        elif op in ("V", "C"):
            if op not in seen:
                add(op)
        elif op == "P":
            allowed = policy == "retry" or "V" not in seen
            if shared:
                allowed &= rows(db, "peer") == "R"
            if policy == "split":  # control: release A before committing B
                allowed &= read(root, "A") == "R"
            if between:
                between()
            if allowed and "P" not in seen:
                add("P")
        else:
            raise ValueError(op)
        db.execute("COMMIT")
        stop("after")


# Hand predictions. Each character means the named transaction commits,
# or '-' for a processed command that writes nothing. J adds C and V together.
def cases(policy):
    yield "RP", "RP"
    if policy == "joint":
        yield from [("RPJ", "RPJ"), ("RJP", "RJ-"), ("JR", "J-")]
    elif policy == "first":
        yield from [("RPVC", "RPVC"), ("RVPC", "RV-C"), ("RVCP", "RVC-"),
                    ("VRPC", "VR-C"), ("VRCP", "VRC-"), ("VCR", "VC-")]
    else:
        yield from [("RPCV", "RPCV"), ("CRV", "C-V"), ("CVR", "CV-")]
        yield "RCPV", "RC-V" if policy == "live" else "RCPV"
        yield "RCVP", "RCVP" if policy == "retry" else "RCV-"


def expected(writes):
    return ("".join(c for c in writes.replace("J", "C") if c in "RC"),
            "".join(c for c in writes.replace("J", "V") if c in "PV"))


def interrupt(root, policy, op, cut):
    args = [sys.executable, "-I", "-S", "-B", str(Path(__file__).resolve()),
            "--child", policy, op, cut]
    child = subprocess.run(args, cwd=root, timeout=15, stdin=subprocess.DEVNULL,
                           stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
    assert child.returncode == EXIT, (policy, op, cut, child.returncode, child.stderr)


def run_case(policy, ops, writes, index=None, cut=None):
    with fresh() as root:
        def verify(prefix):
            actual = observe(root)
            assert actual == expected(prefix), (policy, ops, index, cut, prefix, actual)
            return actual

        assert len(ops) == len(writes)
        for i, op in enumerate(ops):
            if i == index:
                interrupt(root, policy, op, cut)
                verify(writes[:i + (cut == "after")])
            # Retry a missing reply, including when the commit survived.
            apply(root, policy, op)
            verify(writes[:i + 1])
        # A delayed extra copy of the queued confirmation and of the reserve.
        if "P" in ops:
            apply(root, policy, "P")
            verify(writes)
        apply(root, policy, "R")
        return verify(writes)


def matrix():
    total = clean = 0
    print("policy  deliveries  writes   A  B  exits")
    for policy in POLICIES:
        for ops, writes in cases(policy):
            a, b = run_case(policy, ops, writes)
            clean += 1
            count = 0
            for i, change in enumerate(writes):
                inner = change.replace("J", "CV").replace("-", "")
                for cut in ("before", *inner, "after"):
                    run_case(policy, ops, writes, i, cut)
                    count += 1
            total += count
            print(f"{policy:6}  {ops:10}  {writes:7}  {a:2} {b:2} {count:3}")
    print(f"{clean} uninterrupted, {total} abrupt exits")


def attempt(root, policy, op):
    try:
        apply(root, policy, op)
    except sqlite3.OperationalError as err:
        if err.sqlite_errorcode != sqlite3.SQLITE_BUSY:
            raise
        return False
    return True


@contextmanager
def busy(root, side):
    with connect(root, side) as blocker:
        blocker.execute("BEGIN EXCLUSIVE")
        yield


def paired(policy, cancel):
    stages = {"joint": "J", "first": "VC"}.get(policy, "CV")
    with fresh() as root:
        apply(root, policy, "R")
        with busy(root, "B"):
            if cancel:
                for op in stages:
                    if not attempt(root, policy, op):
                        break
                else:
                    raise AssertionError("B was available")
            released = read(root, "A") == "RC"
        with busy(root, "A"):
            assert read(root, "B") == ""
            handled = attempt(root, policy, "P")
            published = read(root, "B") == "P"
            assert handled == published
        # Let P retry before any outstanding cancellation work.
        apply(root, policy, "P")
        if cancel:
            for op in stages:
                apply(root, policy, op)
        return released, published, observe(root)


def contention():
    print("policy  ordinary P / early release / P in cancellation run / final B")
    for policy in POLICIES:
        idle, ordinary, final = paired(policy, False)
        assert not idle and final == ("R", "P")
        released, published, (a, b) = paired(policy, True)
        assert ordinary == published == (policy != "live")
        assert released == (policy in ("retry", "mark", "live"))
        assert (a, b) == ("RC", "V" if policy == "live" else "PV")
        print(f"{policy:6}  {int(ordinary)} {int(released)} {int(published)} {b}")

    # Insert a competing cancellation between reading A and committing B.
    for policy in ("split", "live"):
        with fresh() as root:
            apply(root, policy, "R")
            replies = []
            apply(root, policy, "P", between=lambda: replies.append(attempt(root, policy, "C")))
            assert replies == [policy == "split"]
            assert observe(root) == ("RC" if replies[0] else "R", "P")
            apply(root, policy, "C")
            apply(root, policy, "V")
            assert observe(root) == ("RC", "PV")
            print(policy, "C before P commit", int(replies[0]))


def interrupted_forwarding():
    # A caller knows it sent V, but received no reply. A has only R.
    # B-only, A-only, B-only, A-only. No joint opportunity.
    for cut in ("before", "after"):
        for guess in (False, True):
            with fresh() as root:
                apply(root, "first", "R")
                with busy(root, "A"):
                    interrupt(root, "first", "V", cut)
                with busy(root, "B"):
                    assert read(root, "A") == "R"
                    if guess:  # deliberately violate the V-before-C rule
                        apply(root, "first", "C")
                with busy(root, "A"):
                    apply(root, "first", "P")  # old packet gets priority
                    visible = read(root, "B")
                    assert visible == ("P" if cut == "before" else "V")
                    apply(root, "first", "V")  # retry or recover existing marker
                    ticket = "V" in read(root, "B")
                with busy(root, "B"):
                    assert ticket
                    apply(root, "first", "C")
                state = observe(root)
                assert state == ("RC", "PV" if cut == "before" else "V")
                print("lost V reply", cut, "guess" if guess else "wait", *state,
                      "late", int(guess and "P" in visible))

    with fresh() as root:
        apply(root, "joint", "R")
        for side in "ABAB":
            with busy(root, side):
                assert not attempt(root, "joint", "J")
            assert observe(root) == ("R", "")
        apply(root, "joint", "J")
        assert observe(root) == ("RC", "V")
        print("joint 0/4 while alternating, released on joint retry")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Assertions required")
    if sys.argv[1:2] == ["--child"]:
        _, _, policy, op, cut = sys.argv
        apply(Path.cwd(), policy, op, cut)
        raise AssertionError("missed exit")
    elif sys.argv[1:] == ["--smoke"]:
        assert run_case("live", "RP", "RP") == ("R", "P")
        assert run_case("mark", "RCPV", "RCPV", 2, "after") == ("RC", "PV")
        assert run_case("joint", "RJP", "RJ-", 1, "C") == ("RC", "V")
        print("clean, lost reply and interrupted joint write passed")
    elif not sys.argv[1:]:
        print(sys.version.split()[0], sqlite3.sqlite_version)
        matrix()
        contention()
        interrupted_forwarding()
    else:
        raise SystemExit("usage: replay.py [--smoke]")
