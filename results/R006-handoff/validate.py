"""R006 r1. Can an issuer snapshot be reused at freeze? See validate.md.
Codex via GromCaptain. SPDX-License-Identifier: Apache-2.0
"""
from collections import Counter, deque
from dataclasses import replace
from pathlib import Path
import runpy
import sqlite3
import tempfile
from types import SimpleNamespace


def load(name):
    return SimpleNamespace(**runpy.run_path(str(Path(__file__).with_name(name))))


m = load("model.py")
db = load("handoff.py")


def explore(k, n=3):
    """Expand all schedules. Probe each installation before enforcing the guard."""
    todo = deque([m.State()])
    seen = set(todo)
    counts = Counter()
    while todo:
        s = todo.popleft()
        assert not list(m.violations(s, k))
        for action, t in m.steps(s, "early", k, n):
            counts["edges"] += 1
            if action == "install":
                high = len(s.snap)
                # Uppercase markers are decisions made by the departing store.
                last = max(s.local.rfind("A"), s.local.rfind("S")) + 1
                accept = high >= last
                # Check the proposed destination against true histories even
                # when the implementation would discard the snapshot.
                faults = set(m.violations(t, k))
                assert accept == (not faults), (s, t, faults)
                if accept:
                    counts["install"] += 1
                    counts["newer_ids"] += len(s.issuer) > high
                else:
                    assert faults & {"pending mismatch", "retirement mismatch"}
                    counts["discard"] += 1
                    counts["missed_by_append_only"] += s.local.rfind("A") < high
                    # Stay frozen. A new snapshot is now possible, and so are
                    # issue, registration and receipts before the next attempt.
                    t = replace(s, snap=None)
                    assert any(a == "snapshot" for a, _ in m.steps(t, "early", k, n))
            if t not in seen:
                todo.append(t)
                seen.add(t)
    print("K", k, "states", len(seen), *(f"{name}={counts[name]}" for name in
          ("edges", "install", "newer_ids", "discard", "missed_by_append_only")))


def checked_pack(root, source, cut):
    """Input is a genuine, unmodified (H, P) taken during this generation."""
    with db.tx(root / str(source)) as q:
        phase, floor = q("SELECT phase, high FROM control").fetchone()
        if phase != "frozen":
            return None
        # All rows above floor are local decisions. Keep seals in this query.
        top, = q("SELECT coalesce(max(id), 0) FROM exceptions").fetchone()
        if cut[0] < max(floor, top):
            return None
    # The source is permanently frozen, so two separate reads suffice.
    return db.pack(root, source, cut)


def seal_case(root, guard):
    old, new = root / "0", root / "1"
    stale = db.snapshot(root)
    assert db.issue(root, 1) == 1
    db.receipt(root, 1, db.apply(old, 1, "seal"))
    assert db.issue(root, 1) == 2
    assert checked_pack(root, 0, stale) is None
    db.freeze(old, lambda: db.busy(lambda: checked_pack(root, 0, stale)))
    db.stop(root)
    assert db.ledger(root) == []
    if guard:
        assert checked_pack(root, 0, stale) is None
        packet = checked_pack(root, 0, db.snapshot(root))
        assert packet == (1, 2, [(2, "open")])
    else:
        packet = db.pack(root, 0, stale)  # deliberately ignore the seal
    assert db.install(root, packet)
    assert db.apply(new, 1, "append") == ("reject" if guard else "append")
    assert db.apply(new, 2, "append") == "append"
    assert db.ledger(root) == ([2] if guard else [1, 2])
    return db.ledger(root)


def service(root):
    old, new, last = (root / str(i) for i in range(3))
    assert db.issue(root, 1) == 1
    early = db.snapshot(root)
    assert checked_pack(root, 0, early) is None
    db.receipt(root, 1, db.apply(old, 1, "append"))
    assert db.issue(root, 1) == 2
    db.freeze(old, lambda: db.busy(lambda: checked_pack(root, 0, early)))
    packet = checked_pack(root, 0, early)
    assert packet == (1, 1, [(1, "append")])
    assert db.install(root, packet)
    assert db.apply(new, 1, "append") == "append"
    cut = db.snapshot(root)
    assert db.apply(new, 2, "seal") == "seal"
    db.freeze(new)
    assert db.install(root, checked_pack(root, 1, cut))
    assert db.apply(last, 2, "append") == "seal"
    db.receipt(root, 2, "seal")
    assert db.issue(root, 1) == 3
    db.receipt(root, 3, db.apply(last, 3, "append"))
    assert db.ledger(root) == [1, 3] and db.snapshot(root) == (3, [])
    return db.ledger(root)


def trial(test, *args):
    with tempfile.TemporaryDirectory() as d:
        root = Path(d)
        db.setup(root)
        return test(root, *args)


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O")
    for cap in (0, 1, 2):
        explore(cap)
    print("SQLite", sqlite3.sqlite_version)
    print("late IDs without check", trial(seal_case, False))
    print("late IDs after refresh", trial(seal_case, True))
    print("no-stop IDs", trial(service))
