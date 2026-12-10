"""R006. Durable delegation with returnable grants. Python 3.11+, SQLite.

Original code by Codex via GromCaptain. SPDX-License-Identifier: Apache-2.0
"""

from contextlib import closing, contextmanager
import os
from pathlib import Path
import sqlite3
import subprocess
import sys
import tempfile


NODES = range(4)  # 0 launches, 1..3 can keep delegating
EXIT = 73
TABLES = ("inbox", "outbox", "ledger")


def idle(point):
    pass


@contextmanager
def tx(root, node, hook=idle):
    with closing(sqlite3.connect(root / str(node), timeout=0, isolation_level=None)) as db:
        q = db.execute
        q("PRAGMA synchronous=FULL")
        q("BEGIN IMMEDIATE")
        yield q
        hook("before")
        q("COMMIT")
        hook("after")


def setup(root):
    for node in NODES:
        with tx(root, node) as q:
            if node == 0:
                q("CREATE TABLE gate(stopped INTEGER, launched INTEGER)")
                q("INSERT INTO gate VALUES(0,0)")
            q("CREATE TABLE inbox(id TEXT PRIMARY KEY, size INTEGER, state TEXT)")
            q("""CREATE TABLE outbox(num INTEGER PRIMARY KEY, dest INTEGER, size INTEGER,
                                    parent TEXT, refund TEXT UNIQUE)""")
            q("CREATE TABLE ledger(seq INTEGER PRIMARY KEY, id TEXT)")


def rows(root, node, table):
    with closing(sqlite3.connect(root / str(node))) as db:
        return tuple(db.execute(f"SELECT * FROM {table} ORDER BY 1"))


def snapshot(root):
    return (rows(root, 0, "gate")[0],
            tuple(tuple(rows(root, n, t) for t in TABLES) for n in NODES))


def packet(root, key):
    # Harness selects any old genuine message. Sent packets never expire.
    src, num = map(int, key.split("."))
    if src not in NODES or num < 1 or key != f"{src}.{num}":
        raise ValueError("noncanonical grant ID")
    with closing(sqlite3.connect(root / str(src))) as db:
        dest, size = db.execute("SELECT dest,size FROM outbox WHERE num=?", (num,)).fetchone()
    return src, dest, size


def emit(q, dest, size, parent=None, refund=None):
    assert dest in (1, 2, 3) and 1 <= size <= 4
    q("INSERT INTO outbox(dest,size,parent,refund) VALUES(?,?,?,?)",
      (dest, size, parent, refund))


def gate(root, op, hook):
    with tx(root, 0, hook) as q:
        stopped, launched = q("SELECT * FROM gate").fetchone()
        if op == "stop":
            q("UPDATE gate SET stopped=1")
            return "stopped"
        if launched:
            return "launched"
        if stopped:
            return "closed"
        q("UPDATE gate SET launched=1")
        hook("marked")
        emit(q, 1, 4)
        return "launched"


def recipient(root, dest, size, key, op, targets, hook):
    # The offer fixes the unique recipient and size. No issuer or gate access.
    with tx(root, dest, hook) as q:
        if op in ("deliver", "seal"):
            q("INSERT OR IGNORE INTO inbox VALUES(?,?,'open')", (key, size))
        prior = q("SELECT size,state FROM inbox WHERE id=?", (key,)).fetchone()
        if prior is None:
            return "absent"
        assert prior[0] == size
        if op == "deliver" or prior[1] != "open":
            return prior[1]
        q("UPDATE inbox SET state=? WHERE id=?", (op, key))
        hook("marked")
        if op == "split":
            assert size > 1 and len(targets) == 2
            emit(q, targets[0], size // 2, parent=key)
            hook("one-child")
            emit(q, targets[1], size - size // 2, parent=key)
        elif op == "pass":
            emit(q, targets[0], size, parent=key)
        elif op == "append":
            q("INSERT INTO ledger(id) VALUES(?)", (key,))
            hook("one-row")
            if size > 1:
                emit(q, targets[0], size - 1, parent=key)
        elif op not in ("seal", "drop"):
            raise ValueError(op)
        return op


def redirect(root, src, dest, size, key, target, op, hook):
    # Read a durable receipt at the bound destination. Its positive answer
    # remains true forever. No lock spans the gap to the issuing outbox.
    if op != "timeout":
        with closing(sqlite3.connect(root / str(dest))) as db:
            if op == "empty":
                # Deliberately wrong. The grant could already have children.
                if db.execute("SELECT 1 FROM ledger WHERE id=?", (key,)).fetchone():
                    return "denied"
            elif db.execute("SELECT state FROM inbox WHERE id=?", (key,)).fetchone() != ("seal",):
                return "denied"
    with tx(root, src, hook) as q:
        old = q("SELECT num FROM outbox WHERE refund=?", (key,)).fetchone()
        if not old:
            emit(q, target, size, refund=key)
            old = q("SELECT num FROM outbox WHERE refund=?", (key,)).fetchone()
        return f"{src}.{old[0]}"


def act(root, op, key="", *targets, hook=idle):
    if op in ("stop", "launch"):
        return gate(root, op, hook)
    src, dest, size = packet(root, key)
    if op in ("redirect", "timeout", "empty"):
        return redirect(root, src, dest, size, key, targets[0], op, hook)
    return recipient(root, dest, size, key, op, targets, hook)


def audit(root):
    """Reconstruct the live multiset from all durable rows at a quiet test cut."""
    (stopped, launched), stores = snapshot(root)
    grants, status, effects = {}, {}, []
    for node, (inbox, outbox, ledger) in enumerate(stores):
        for key, size, state in inbox:
            assert key not in status
            status[key] = (node, size, state)
        for num, dest, size, parent, refund in outbox:
            grants[f"{node}.{num}"] = (node, dest, size, parent, refund)
        effects.extend((node, key) for _, key in ledger)
    assert status.keys() <= grants.keys()
    assert sorted(effects) == sorted((d, k) for k, (d, _, s) in status.items() if s == "append")
    assert [g for g in grants.values() if g[3:] == (None, None)] == (
        [(0, 1, 4, None, None)] if launched else [])
    for src, _, size, parent, refund in grants.values():
        if parent:
            assert not refund and status[parent][0] == src
        if refund:
            assert grants[refund][0] == src and grants[refund][2] == size
            assert status[refund][2] == "seal"
    live = []
    dropped = 0
    for key, (_, dest, size, _, _) in grants.items():
        node, amount, state = status.get(key, (dest, size, "transit"))
        assert (node, amount) == (dest, size)
        children = [g[2] for g in grants.values() if g[3] == key]
        replacements = [g for g in grants.values() if g[4] == key]
        assert len(replacements) <= 1
        if state in ("transit", "open", "seal"):
            assert not children
            if not replacements:
                live.append((key, size, state))
        elif state == "drop":
            assert not children
            dropped += size
        else:
            assert state in ("pass", "split", "append")
            assert sum(children) + (state == "append") == size
    assert len(effects) + dropped + sum(k for _, k, _ in live) == 4 * launched
    return stopped, len(effects), live


# Commands, expected reply, interior crash points. Numbers are durable
# outbox sequence positions local to the emitter. An old packet stays usable.
PLAN = [
    (("launch",), "launched", ["marked"]),
    (("stop",), "stopped", []),
    (("deliver", "0.1"), "open", []),
    (("split", "0.1", 2, 3), "split", ["marked", "one-child"]),
    (("seal", "0.1"), "split", []),
    (("redirect", "0.1", 3), "denied", []),
    (("deliver", "1.1"), "open", []),
    (("append", "1.1", 1), "append", ["marked", "one-row"]),
    (("deliver", "2.1"), "open", []),
    (("seal", "2.1"), "seal", ["marked"]),
    (("redirect", "2.1", 2), "2.2", []),
    (("append", "2.1"), "seal", []),
    (("seal", "1.2"), "seal", ["marked"]),
    (("redirect", "1.2", 1), "1.3", []),
    (("redirect", "1.2", 3), "1.3", []),
    (("deliver", "1.2"), "seal", []),
    (("split", "1.2", 1, 2), "seal", []),
    (("deliver", "1.3"), "open", []),
    (("split", "1.3", 2, 3), "split", ["marked", "one-child"]),
    (("deliver", "2.2"), "open", []),
    (("pass", "2.2", 3), "pass", ["marked"]),
]


def finish(root, check=True):
    # Test scheduler follows every unconsumed offer, including delayed packets.
    # A size-k append always emits a size-(k-1) residual to store 3 if k>1.
    seen = set()
    while True:
        work = [f"{n}.{j}" for n in NODES for j, *_ in rows(root, n, "outbox")]
        todo = [key for key in work if key not in seen]
        if not todo:
            break
        for key in todo:
            seen.add(key)
            act(root, "deliver", key)
            result = act(root, "append", key, 3)
            assert act(root, "append", key, 3) == result
            if result == "seal" and check:
                # Cash a still outstanding refund. Replays point to its one
                # replacement even if that replacement has since been used.
                act(root, "redirect", key, 3)
            if check:
                audit(root)
    return sum(len(rows(root, n, "ledger")) for n in NODES)


def run_prefix(root):
    setup(root)
    states = [snapshot(root)]
    for args, reply, _ in PLAN:
        assert act(root, *args) == reply
        _, _, live = audit(root)
        if args == ("seal", "1.2"):
            assert ("1.2", 2, "seal") in live
        states.append(snapshot(root))
    assert finish(root) == 4 and audit(root) == (1, 4, [])
    return states


def cut(root, length):
    # From each selected state try to realize the *remaining* potential,
    # including a pending seal receipt. A second stop leaves the latch closed.
    setup(root)
    for args, reply, _ in PLAN[:length]:
        assert act(root, *args) == reply
    _, prior, live = audit(root)
    act(root, "stop")
    remaining = sum(size for _, size, _ in live)
    assert finish(root) - prior == remaining
    assert not audit(root)[2]


def long_chain(root):
    setup(root)
    act(root, "launch")
    key = "0.1"
    for j in range(24):
        _, dest, _ = packet(root, key)
        act(root, "deliver", key)
        act(root, "pass", key, 1 + (j+1) % 3)
        key = f"{dest}.{len(rows(root, dest, 'outbox'))}"
    act(root, "deliver", key)
    act(root, "append", key, 2)
    act(root, "stop")
    assert audit(root)[1:] == (1, [("1.9", 3, "transit")])
    assert finish(root) == 4  # only three are late


def publish(root):
    # Optional extension: one more physical row when *both* immediate
    # children of the initial split have appended. Membership is durable.
    for key in ("1.1", "1.2"):
        _, dest, _ = packet(root, key)
        if not any(k == key for _, k in rows(root, dest, "ledger")):
            return False
    with tx(root, 0) as q:
        if not q("SELECT 1 FROM ledger WHERE id='summary'").fetchone():
            q("INSERT INTO ledger(id) VALUES('summary')")
    return True


def join(root):
    setup(root)
    act(root, "launch")
    act(root, "stop")
    act(root, "deliver", "0.1")
    act(root, "split", "0.1", 2, 3)
    assert not publish(root)
    assert finish(root) == 4 and audit(root) == (1, 4, [])
    assert publish(root) and publish(root)
    assert sum(len(rows(root, n, "ledger")) for n in NODES) == 5


def interrupted(root, states, index, point):
    setup(root)
    for args, reply, _ in PLAN[:index]:
        assert act(root, *args) == reply
    args, reply, _ = PLAN[index]
    child = subprocess.run([sys.executable, "-I", str(Path(__file__).resolve()),
                            "interrupt", str(root), str(index), point],
                           timeout=30, check=False)
    assert child.returncode == EXIT, child.returncode
    assert snapshot(root) == states[index + int(point == "after")]
    assert act(root, *args) == reply and snapshot(root) == states[index+1]
    for args, reply, _ in PLAN[index+1:]:
        assert act(root, *args) == reply
    assert finish(root) == 4 and audit(root) == (1, 4, [])


def release_race(root, seal_first):
    setup(root)
    act(root, "launch")
    act(root, "deliver", "0.1")
    choices = [("seal", "0.1"), ("split", "0.1", 2, 3)]
    first, second = choices if seal_first else reversed(choices)

    def contend(point):
        if point == "marked":
            try:
                act(root, *second)
            except sqlite3.OperationalError as exc:
                assert exc.sqlite_errorcode == sqlite3.SQLITE_BUSY
                return
            raise AssertionError("competing writer admitted")

    assert act(root, *first, hook=contend) == first[0]
    assert act(root, *second) == first[0]
    assert act(root, "redirect", "0.1", 3) == ("0.2" if seal_first else "denied")
    act(root, "stop")
    assert finish(root) == 4


def control(root, mode):
    setup(root)
    if mode == "closed":
        act(root, "stop")
        assert act(root, "launch") == "closed" and finish(root) == 0
        return
    act(root, "launch")
    if mode == "service":
        assert finish(root) == 4 and audit(root) == (0, 4, [])
    elif mode == "drop":
        act(root, "stop")
        act(root, "deliver", "0.1")
        act(root, "drop", "0.1")
        assert finish(root) == 0 and audit(root) == (1, 0, [])
    elif mode == "empty":
        act(root, "deliver", "0.1")
        act(root, "split", "0.1", 2, 3)
        assert act(root, "redirect", "0.1", 2) == "denied"
        act(root, "empty", "0.1", 2)  # invalid substitute for a seal
        act(root, "stop")
        assert finish(root, False) == 8
    elif mode == "timeout":
        act(root, "stop")
        key = "0.1"
        for i in range(3):
            key = act(root, "timeout", key, 2+i%2)
        assert finish(root, False) == 16
    else:
        raise ValueError(mode)


def aliases(root):
    setup(root)
    act(root, "launch")
    act(root, "deliver", "0.1")
    act(root, "seal", "0.1")
    before = snapshot(root)
    for alias in ("00.01", "0.+1", "0.1 ", "0.١"):
        for args in [("deliver", alias), ("redirect", alias, 2)]:
            try:
                act(root, *args)
            except ValueError as exc:
                assert str(exc) == "noncanonical grant ID"
            else:
                raise AssertionError("grant alias accepted")
    assert snapshot(root) == before


def trial(fn, *args):
    with tempfile.TemporaryDirectory() as d:
        return fn(Path(d), *args)


def main():
    if not __debug__:
        raise SystemExit("Run without -O")
    states = trial(run_prefix)
    count = 0
    for i, (_, _, inside) in enumerate(PLAN):
        if states[i] != states[i+1]:
            for point in ["before", "after", *inside]:
                trial(interrupted, states, i, point)
                count += 1
    print("SQLite", sqlite3.sqlite_version, "interrupted runs", count, "late 4")
    for length in range(len(states)):
        trial(cut, length)
    trial(aliases)
    trial(long_chain)
    trial(join)
    print("remaining bound attained at", len(states), "prefixes. Long chain 3 late. Extra join 5 late")
    for win in (True, False):
        trial(release_race, win)
    for name in ("closed", "service", "drop", "empty", "timeout"):
        trial(control, name)
    print("both seal/split orders passed. Closed 0, service 4, drop 0")
    print("empty-local refund 8 late, three timeout redirections 16 late")


if __name__ == "__main__":
    if len(sys.argv) == 1:
        main()
    elif len(sys.argv) == 5 and sys.argv[1] == "interrupt":
        def crash(stage):
            if stage == sys.argv[4]:
                os._exit(EXIT)
        act(Path(sys.argv[2]), *PLAN[int(sys.argv[3])][0], hook=crash)
        raise AssertionError("missed crash point")
    else:
        raise SystemExit("Run without arguments")
