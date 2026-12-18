# SPDX-License-Identifier: Apache-2.0
"""One sender, four local readers. Trusted serial driver, no real messages."""

from contextlib import closing, contextmanager, ExitStack
from itertools import permutations
import os
from pathlib import Path
import sqlite3
import subprocess
import sys
from tempfile import TemporaryDirectory

IDS = "1234"
EXIT = 73


@contextmanager
def fresh():
    with TemporaryDirectory() as name:
        root = Path(name)
        for side in "S" + IDS:
            with closing(sqlite3.connect(root / side)) as db:
                assert db.execute("PRAGMA journal_mode=DELETE").fetchone() == ("delete",)
                db.execute("CREATE TABLE log (event TEXT PRIMARY KEY NOT NULL)")
        yield root


@contextmanager
def connect(root, side, peer=None):
    def uri(key):
        assert key in ("S", *IDS)
        return (root / key).as_uri() + "?mode=rw"

    with closing(sqlite3.connect(uri(side), uri=True, timeout=0, isolation_level=None)) as db:
        if peer:
            db.execute("ATTACH DATABASE ? AS peer", (uri(peer),))
        for schema in (("main", "peer") if peer else ("main",)):
            db.execute(f"PRAGMA {schema}.synchronous=FULL")
            assert db.execute(f"PRAGMA {schema}.journal_mode").fetchone() == ("delete",)
            assert db.execute(f"PRAGMA {schema}.synchronous").fetchone() == (2,)
        yield db


def rows(db):
    return "".join(r[0] for r in db.execute("SELECT event FROM log ORDER BY rowid"))


def read(root, side):
    with connect(root, side) as db:
        return rows(db)


@contextmanager
def unavailable(root, sides):
    with ExitStack() as stack:
        for side in sides:
            db = stack.enter_context(connect(root, side))
            db.execute("BEGIN EXCLUSIVE")
        yield


def write(root, cmd, cut="", report="M"):
    """One trusted command. Only stop X returns evidence, one local bit."""
    op, r = cmd[0], cmd[-1]
    assert cmd in ("F", "C") or (len(cmd) == 2 and r in IDS and op in "AJMIXD")
    side = "S" if op in "AJFC" else r

    def stop(point):
        if cut == point:
            os._exit(EXIT)

    def put(value, schema="main"):
        db.execute(f"INSERT INTO {schema}.log VALUES (?)", (value,))
        stop(schema)

    with connect(root, side, r if op == "J" else None) as db:
        db.execute("BEGIN IMMEDIATE")
        seen = rows(db)
        stop("before")
        if op in "AJ":
            if "F" not in seen and r not in seen and len(seen) < 2:
                put(r)
                if op == "J":
                    put("M", "peer")
        elif op not in seen:
            if op == "C":
                assert "F" in seen
            if op in "FCX" or ("X" not in seen and (op != "D" or "I" in seen)):
                put(op)
        db.execute("COMMIT")
        stop("after")
        if op == "X":
            return report in seen


def admit(root, rule, r):
    # Serial sender. A marker alone never enables a packet.
    prior = read(root, "S")
    assert "F" not in prior and r not in prior and len(prior) < 2
    pivot = r in "13"
    if (pivot and rule == "early") or (rule == "select" and prior + r in ("34", "43")):
        write(root, "M" + r)  # wait for commit, reacquire on retry
    write(root, ("J" if pivot and rule == "joint" else "A") + r)


def encode(rule, order):
    if rule == "fixed":
        return int("3" in order) + 2 * int("4" in order)
    if rule in ("select", "forget"):
        if order in ("34", "43"):
            return int(rule != "forget" and order[-1] == "4")
        return int("4" in order)
    return int("".join(sorted(order)) in ("3", "14", "23", "34"))


def contacts(rule, message, ask):
    if rule == "fixed":
        for r in ("123", "123", "124", "34")[message]:
            ask(r)
        return
    if rule in ("select", "forget"):
        first = "34"[message]
        rest = ("14", "23")[message] if ask(first) else "12"
    elif message:
        rest = "24" if ask("3") else "14"
    else:
        rest = "23" if ask("1") else "24"
    for r in rest:
        ask(r)


def exit_at(root, cmd, point):
    args = [sys.executable, "-I", "-S", "-B", str(Path(__file__).resolve()),
            "--worker", str(root), cmd, point]
    assert subprocess.run(args, timeout=15).returncode == EXIT


def cancel(root, rule, lost=None, point="after"):
    # A missing reply here always leads to retry. Check the surviving prefix.
    report = "I" if rule == "inbox" else "M"

    def step(cmd):
        if cmd == lost:
            side = cmd[1] if cmd.startswith("X") else "S"
            old = read(root, side)
            exit_at(root, cmd, point)
            assert read(root, side) == (old + cmd[0] if point == "after" else old)
        return write(root, cmd, report=report)

    step("F")
    order = read(root, "S")[:-1]
    code = encode(rule, order)
    path = []

    def ask(r):
        path.append(r)
        answer = step("X" + r)
        assert answer == write(root, "X" + r, report=report)
        return answer

    with unavailable(root, "S"):
        contacts(rule, code, ask)
    assert len(set(path)) == len(path) <= 3
    if lost:
        assert lost in ("F", "C") or lost in ["X" + r for r in path]
    step("C")
    assert read(root, "S") == order + "FC"
    for r in IDS:
        write(root, "A" + r)  # frozen, even for an old request
    assert read(root, "S") == order + "FC"
    with unavailable(root, "S"):
        for r in order * 2:
            write(root, "I" + r)
            write(root, "D" + r)
    return "".join(path), " ".join(read(root, s) or "-" for s in "S" + IDS)


# Before the interrupted command, suffix after restart, expected path & full logs.
# The suffix may abandon a registration. No outside read supplies a missing bit.
CASES = (
    ("inbox", "A3", "A1", "", "314 3FC X - X X", "124 31FC X X ID X"),
    ("inbox", "A1 A3 I3", "I1", "", "124 13FC X X ID X", "123 13FC IX X IX -"),
    ("early", "", "M1", "A2 A4", "124 24FC X X - X", "123 24FC MX X X ID"),
    ("joint", "J3", "J1", "", "324 3FC - X MX X", "123 31FC MX X MX -"),
    ("select", "A3", "M4", "A2", "312 32FC X X X -", "312 32FC X X X M"),
    ("select", "A3 M4", "A4", "", "312 3FC X X X M", "423 34FC - X X MX"),
    ("select", "A4 M3", "A3", "", "412 4FC X X M X", "314 43FC X - MX X"),
    ("select", "A1 I1", "D1", "", "312 1FC IX X X -", "312 1FC IDX X X -"),
    ("fixed", "A3", "A4", "", "123 3FC X X X -", "34 34FC - - X X"),
)


def interruptions():
    count = 0
    for rule, prefix, cmd, suffix, old, new in CASES:
        points = ["before", "main", "after"]
        if cmd[0] == "J":
            points.insert(2, "peer")
        for point in points:
            with fresh() as root:
                for c in prefix.split():
                    write(root, c)
                exit_at(root, cmd, point)
                for c in suffix.split():
                    write(root, c)
                result = " ".join(cancel(root, rule))
                assert result == (new if point == "after" else old), (rule, cmd, point, result)
                count += 1
        print(rule, cmd, old, "/", new)
    retries = 0
    for lost in ("F", "X4", "X2", "X3", "C"):
        for point in ("before", "main", "after"):
            with fresh() as root:
                for r in "34":
                    admit(root, "select", r)
                assert cancel(root, "select", lost, point) == ("423", "34FC - X X MX")
                retries += 1
    print("cuts", count, "cancellation retries", retries)


def controls():
    with fresh() as root:
        for r in "24":
            admit(root, "inbox", r)
        assert cancel(root, "inbox") == ("124", "24FC X X - X")
    for rule, marked, expected in (
        ("select", False, ("412", "34FC X X ID X")),
        ("forget", True, ("312", "34FC X X X MID")),
    ):
        with fresh() as root:
            write(root, "A3")
            if marked:
                write(root, "M4")
            write(root, "A4")  # deliberately skip the wait in the first case
            assert cancel(root, rule) == expected
            write(root, "M4")  # a late or duplicate marker cannot repair the miss
            assert read(root, "4") == expected[1].split()[-1]
            print("broken", rule, expected)
    for rule in ("joint", "select", "fixed"):
        for length in range(3):
            for word in permutations(IDS, length):
                with fresh() as root:
                    for r in word:
                        admit(root, rule, r)
                    path, logs = cancel(root, rule)
                    assert set(word) <= set(path) and "D" not in logs
    print("fully delayed", 3 * 17)


def service():
    for rule, expected in (("inbox", (12, 24)), ("early", (2, 8)), ("joint", (2, 8)),
                           ("select", (10, 22)), ("fixed", (12, 24))):
        complete = delivered = 0
        for word in permutations(IDS, 2):
            with fresh() as root:
                with unavailable(root, IDS):
                    for r in word:
                        try:
                            admit(root, rule, r)
                        except sqlite3.OperationalError as exc:
                            assert exc.sqlite_errorcode == sqlite3.SQLITE_BUSY
                            break  # keep request order
                accepted = read(root, "S")
                assert "".join(word).startswith(accepted)
                complete += len(accepted) == 2
                with unavailable(root, "S"):
                    for r in accepted:
                        write(root, "I" + r)
                        write(root, "D" + r)
                    on_time = {r for r in IDS if "D" in read(root, r)}
                    assert on_time == set(accepted)
                    delivered += len(on_time)
                for r in word[len(accepted):]:
                    admit(root, rule, r)
                for r in word * 2:
                    write(root, "I" + r)
                    write(root, "D" + r)
                assert read(root, "S") == "".join(word)
                assert all(read(root, r).endswith("ID") == (r in word) for r in IDS)
        print("on time", rule, complete, delivered)
        assert (complete, delivered) == expected


def started():
    # Separate boundary test. Files 1 and 2 stand for workers, 3 for the sink.
    # Local flags are stronger than volatile replies. No library or backend model.
    for stop_sink in (False, True):
        for active in (False, True):
            with fresh() as root:
                write(root, "A1")
                write(root, "I1")

                def start():
                    return read(root, "1") == "I"

                if active:
                    ran = start()
                for cmd in ("F", "X2", "X1"):
                    write(root, cmd)
                if stop_sink:
                    write(root, "X3")
                write(root, "C")
                assert [read(root, s) for s in "S12"] == ["1FC", "IX", "X"]
                if not active:
                    ran = start()
                if ran:
                    write(root, "I3")
                    write(root, "D3")
                sink = read(root, "3") or "-"
                print("sink stop", int(stop_sink), "active", int(active), "sink", sink)
                assert sink == ("X" if stop_sink else "ID" if active else "-")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Assertions required")
    if len(sys.argv) == 5 and sys.argv[1] == "--worker":
        write(Path(sys.argv[2]), sys.argv[3], sys.argv[4])
        raise SystemExit("Cut not reached")
    print("Python", sys.version.split()[0], "SQLite", sqlite3.sqlite_version)
    interruptions()
    controls()
    service()
    started()
