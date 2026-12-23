# SPDX-License-Identifier: Apache-2.0
"""Independent four-turn lost-reply test for R011 r1 (does not import replay.py).

Run: python3 -I -S -B four_turns.py [--quick]
Stdlib only. Creates SQLite files in fresh temporary directories and launches
sequential child interpreters (os._exit and SIGKILL, POSIX). Assertions must be enabled.
"""

from contextlib import closing, contextmanager
import hashlib
import os
from pathlib import Path
import random
import signal
import sqlite3
import subprocess
import sys
from tempfile import TemporaryDirectory
import time

EXIT = 73
HORIZON = 12          # turns 1..12, B on odd turns, A on even turns
REQUEST_TURN = 1      # the human asks to cancel before the V attempt on turn 1


# ---------------------------------------------------------------- storage

def connect(path, mode, nolock=False, new=False):
    q = "?mode=ro&nolock=1" if nolock else ("?mode=rwc" if new else "?mode=rw")
    db = sqlite3.connect(Path(path).as_uri() + q, uri=True, timeout=0,
                         isolation_level=None)
    if not nolock:
        jm = db.execute(f"PRAGMA journal_mode={'WAL' if mode == 'wal' else 'DELETE'}").fetchone()[0]
        assert jm == ("wal" if mode == "wal" else "delete"), jm
        db.execute("PRAGMA synchronous=FULL")
        if mode == "wal":
            db.execute("PRAGMA wal_autocheckpoint=0")
    return db


def create(root, bmode):
    with closing(connect(root / "A", "delete", new=True)) as db:
        db.execute("CREATE TABLE a (kind TEXT PRIMARY KEY, turn INT, lease INT)")
    with closing(connect(root / "B", bmode, new=True)) as db:
        db.execute("CREATE TABLE b (key TEXT PRIMARY KEY, kind TEXT, turn INT)")


def rows(root, side, mode="delete"):
    with closing(connect(root / side, mode)) as db:
        t = "a" if side == "A" else "b"
        return [tuple(r) for r in db.execute(f"SELECT kind, turn FROM {t} ORDER BY rowid")]


def kinds(rs):
    return "".join(k for k, _ in rs)


@contextmanager
def unavailable(root, side, mode):
    """Model an unavailable store the way the reviewed fixture does: an exclusive lock."""
    with closing(connect(root / side, mode)) as blocker:
        blocker.execute("BEGIN EXCLUSIVE")
        try:
            yield
        finally:
            blocker.execute("ROLLBACK")


# ---------------------------------------------------------------- handlers

class Busy(Exception):
    pass


def handle(root, bmode, op, turn, cut=None, cid="k1", strict=False,
           lease=None, clock_skew=0, fence_live=False, nocheck=False):
    """One message, one transaction. Returns a reply string. cut => os._exit in a child."""
    def stop(point):
        if cut == point:
            os._exit(EXIT)

    side = "A" if op in ("R", "C", "LEASE") else "B"
    try:
        db = connect(root / side, "delete" if side == "A" else bmode)
        db.execute("BEGIN IMMEDIATE")
    except sqlite3.OperationalError as e:
        if "locked" in str(e) or "busy" in str(e):
            raise Busy(side)
        raise
    with closing(db):
        stop("before")
        reply = "noop"
        if op == "R":
            if not db.execute("SELECT 1 FROM a").fetchone():
                db.execute("INSERT INTO a VALUES ('R', ?, ?)", (turn, lease))
                reply = "reserved"
        elif op == "LEASE":  # regenerate P with a fresh lease, only while held
            have = kinds(db.execute("SELECT kind, turn FROM a ORDER BY rowid"))
            if have == "R":
                db.execute("UPDATE a SET lease=? WHERE kind='R'", (lease,))
                reply = "leased"
            else:
                reply = "released"
        elif op == "C":
            if not db.execute("SELECT 1 FROM a WHERE kind='C'").fetchone():
                db.execute("INSERT INTO a VALUES ('C', ?, NULL)", (turn,))
                stop("inserted")
            reply = "released"
        elif op == "V":
            if strict:
                try:
                    db.execute("INSERT INTO b VALUES (?, 'V', ?)", ("V:" + cid, turn))
                except sqlite3.IntegrityError:
                    db.execute("ROLLBACK")
                    return "error:duplicate"
            else:
                db.execute("INSERT OR IGNORE INTO b VALUES (?, 'V', ?)", ("V:" + cid, turn))
            stop("inserted")
            reply = "present"
        elif op == "P":
            withdrawn = db.execute("SELECT 1 FROM b WHERE kind='V'").fetchone()
            allowed = nocheck or not withdrawn
            if lease is not None:
                allowed = allowed and (turn + clock_skew) <= lease
            if fence_live:
                # Requires reading A's state at publication (the live rule).
                try:
                    with closing(connect(root / "A", "delete")) as a:
                        a.execute("BEGIN")
                        held = kinds(a.execute("SELECT kind, turn FROM a ORDER BY rowid")) == "R"
                        a.execute("COMMIT")
                except sqlite3.OperationalError:
                    db.execute("ROLLBACK")
                    raise Busy("A")
                allowed = allowed and held
            if db.execute("SELECT 1 FROM b WHERE key='P'").fetchone():
                reply = "duplicate"
            elif allowed:
                db.execute("INSERT INTO b VALUES ('P', 'P', ?)", (turn,))
                stop("inserted")
                reply = "published"
            else:
                reply = "refused-lease" if (lease is not None and not withdrawn and not nocheck) else "refused"
        else:
            raise ValueError(op)
        db.execute("COMMIT")
        stop("after")
        return reply


def child_kill(root, bmode, op, turn, cut, **kw):
    args = [sys.executable, "-I", "-S", "-B", str(Path(__file__)), "--child",
            str(root), bmode, op, str(turn), cut, kw.get("cid", "k1")]
    p = subprocess.run(args, timeout=20, stdin=subprocess.DEVNULL,
                       capture_output=True)
    assert p.returncode == EXIT, (op, cut, p.returncode, p.stderr)
    return p.returncode, p.stdout, p.stderr


def wal_frames(path):
    data = Path(str(path) + "-wal").read_bytes() if Path(str(path) + "-wal").exists() else b""
    if len(data) < 32:
        return data, 0, []
    page = int.from_bytes(data[8:12], "big")
    size = 24 + page
    out = []
    for i in range((len(data) - 32) // size):
        h = data[32 + i * size: 32 + i * size + 24]
        out.append(int.from_bytes(h[4:8], "big"))  # nonzero => commit frame
    return data, size, out


def tear_last_commit(root):
    """Emulate process loss while writing the commit frame: keep half of it, drop -shm."""
    data, size, frames = wal_frames(root / "B")
    assert frames and frames[-1] != 0, frames
    keep = len(data) - size // 2
    with open(str(root / "B") + "-wal", "r+b") as f:
        f.truncate(keep)
    shm = Path(str(root / "B") + "-shm")
    if shm.exists():
        shm.unlink()
    return len(frames)


# ---------------------------------------------------------------- the four-turn run

def run(cut="before", rule="wait", cancel=True, bmode="delete", mech="base",
        lossy_retries=0, lease=None, clock_skew=0, nocheck=False, late_copy=False,
        amnesia=False, courier_loses_retry=False, p_arrival=3):
    """Turns alternate B, A, B, A, ... up to HORIZON. Returns a result dict."""
    strict = mech in ("strict", "strict-as-evidence")
    fence_live = mech == "fence-live"
    with TemporaryDirectory() as name:
        root = Path(name)
        create(root, bmode)
        r_lease = lease
        handle(root, bmode, "R", 0, lease=r_lease)       # turn 0: R committed, P queued
        obs = None
        caller = {"cancel": cancel, "evidence": False, "sent": False, "cid": "k1"}
        courier = []                        # the old packet P is in transit until p_arrival
        retries_lost = 0
        cur_lease = r_lease
        for turn in range(1, HORIZON + 1):
            side = "B" if turn % 2 else "A"
            other = "A" if side == "B" else "B"
            with unavailable(root, other, "delete" if other == "A" else bmode):
                if side == "B":
                    if turn == p_arrival:
                        courier.insert(0, "P")  # old packet, durable (regenerable from R)
                    if turn == 1 and caller["cancel"]:
                        caller["sent"] = True
                        if cut == "none":
                            reply = handle(root, bmode, "V", turn, cid=caller["cid"], strict=strict)
                            caller["evidence"] = reply == "present"
                        elif cut.startswith("wal-"):
                            assert bmode == "wal"
                            child_kill(root, bmode, "V", turn, "after", cid=caller["cid"])
                            if cut == "wal-torn":
                                tear_last_commit(root)
                        else:
                            child_kill(root, bmode, "V", turn, cut, cid=caller["cid"])
                        if amnesia:
                            caller["cancel"] = False  # caller restarted, request not durable
                        continue
                    queue = list(courier)       # messages queued before this turn
                    if mech == "priority":
                        queue.sort(key=lambda m: m != "V")   # B processes queued V first
                    if caller["cancel"] and not caller["evidence"] and "V" not in queue:
                        queue.append("V")       # the caller's own retry arrives after the old P
                    if late_copy and turn == 5:
                        queue.append("P")       # a delayed duplicate copy of the old packet
                    for m in queue:
                        if m == "P":
                            try:
                                rep = handle(root, bmode, "P", turn, lease=cur_lease,
                                             clock_skew=clock_skew, fence_live=fence_live,
                                             nocheck=nocheck)
                            except Busy:
                                continue        # P stays queued
                            if "P" in courier:
                                courier.remove("P")
                            if rep == "refused-lease":
                                courier.append("NEED-LEASE")
                        elif m == "V":
                            if "V" in courier:
                                courier.remove("V")
                            cid = caller["cid"] if mech != "fresh" else f"k{turn}"
                            if retries_lost < lossy_retries:
                                retries_lost += 1
                                child_kill(root, bmode, "V", turn, "after", cid=cid)
                                continue
                            rep = handle(root, bmode, "V", turn, cid=cid, strict=strict)
                            if rep == "present":
                                caller["evidence"] = True
                            elif rep == "error:duplicate" and mech == "strict-as-evidence":
                                caller["evidence"] = True
                else:  # A turn
                    if turn == 2:
                        obs = observe_turn2(root, bmode, caller)
                    if "NEED-LEASE" in courier:
                        courier.remove("NEED-LEASE")
                        cur_lease = turn + 2
                        if handle(root, bmode, "LEASE", turn, lease=cur_lease) == "leased":
                            courier.append("P")
                    if not caller["cancel"]:
                        continue
                    release = caller["evidence"]
                    if turn == 2 and not release:
                        if rule == "guess":
                            release = True
                        elif rule == "peek":
                            release = obs["peek_V"]
                        elif rule == "lease":
                            release = cur_lease is not None and cur_lease < 3
                        elif rule == "priority-guess":
                            if not courier_loses_retry:
                                courier.append("V")  # durable retry, delivered first at B
                            release = True
                        elif rule == "fence-live":
                            release = True
                    if release:
                        handle(root, bmode, "C", turn)
        A, B = rows(root, "A"), rows(root, "B", bmode)
        ta = dict((k, t) for k, t in A)
        tb = {}
        for k, t in B:
            tb.setdefault(k, t)
        return {
            "A": kinds(A), "B": kinds(B),
            "C_turn": ta.get("C"), "P_turn": tb.get("P"),
            "late": "P" in tb and "C" in ta and tb["P"] > ta["C"],
            "after_request": cancel and "P" in tb and tb["P"] >= REQUEST_TURN,
            "obs": obs,
        }


def observe_turn2(root, bmode, caller):
    """Everything the deciding writer could read on turn 2 (A available, B locked)."""
    a_bytes = (root / "A").read_bytes()
    try:
        with closing(connect(root / "B", bmode)) as db:
            db.execute("BEGIN IMMEDIATE")
            b_normal = "available"
    except sqlite3.OperationalError as e:
        b_normal = str(e)
    peek = []
    for how in ("ordinary read-only", "nolock read-only"):
        try:
            if how == "nolock read-only":
                db = connect(root / "B", bmode, nolock=True)
            else:
                db = sqlite3.connect((root / "B").as_uri() + "?mode=ro", uri=True, timeout=0)
            with closing(db):
                peek = [r[0] for r in db.execute("SELECT kind FROM b")]
            break
        except sqlite3.OperationalError as e:
            peek = ["error:" + str(e)]
    peek_how = how if not (peek and peek[0].startswith("error:")) else peek[0]
    return {
        "A_sha": hashlib.sha256(a_bytes).hexdigest()[:16],
        "A_rows": kinds(rows(root, "A")),
        "caller": (caller["sent"], caller["evidence"]),
        "B_write": b_normal,
        "peek_V": "V" in peek,
        "peek_how": peek_how,
    }


# ---------------------------------------------------------------- kill sampling

CHILD_COMMIT = r"""
import sqlite3, sys, os, time
path, mode = sys.argv[1], sys.argv[2]
db = sqlite3.connect(path, timeout=0, isolation_level=None)
db.execute("PRAGMA journal_mode=" + ("WAL" if mode == "wal" else "DELETE"))
db.execute("PRAGMA synchronous=FULL")
if mode == "wal":
    db.execute("PRAGMA wal_autocheckpoint=0")
db.execute("BEGIN IMMEDIATE")
db.execute("INSERT INTO b VALUES ('V:k1', 'V', 1)")
sys.stdout.write("go\n"); sys.stdout.flush()
sys.stdin.readline()
db.execute("COMMIT")
sys.stdout.write("done\n"); sys.stdout.flush()
time.sleep(30)
"""


def sample_kills(mode, n, seed):
    """Calibrate the commit-request->done latency on 5 unkilled children, then kill at uniform delays
    in [0, 1.2 x median latency]. Timing is host dependent, so the counts vary per run."""
    rnd = random.Random(seed)
    counts = {}
    scratch = TemporaryDirectory()
    script = Path(scratch.name) / "commit_child.py"
    script.write_text(CHILD_COMMIT)
    max_delay = None
    try:
        lat = []
        for _ in range(5):
            with TemporaryDirectory() as name:
                root = Path(name)
                with closing(connect(root / "B", mode, new=True)) as db:
                    db.execute("CREATE TABLE b (key TEXT PRIMARY KEY, kind TEXT, turn INT)")
                p = subprocess.Popen([sys.executable, "-I", "-S", "-B", str(script), str(root / "B"), mode],
                                     stdout=subprocess.PIPE, stdin=subprocess.PIPE)
                assert p.stdout.readline() == b"go\n"
                t = time.perf_counter()
                p.stdin.write(b"c\n"); p.stdin.flush()
                assert p.stdout.readline() == b"done\n"
                lat.append(time.perf_counter() - t)
                p.kill()
                p.wait()
                p.stdout.close()
                p.stdin.close()
        max_delay = 1.2 * sorted(lat)[2]
        for _ in range(n):
            with TemporaryDirectory() as name:
                root = Path(name)
                with closing(connect(root / "B", mode, new=True)) as db:
                    db.execute("CREATE TABLE b (key TEXT PRIMARY KEY, kind TEXT, turn INT)")
                before = (root / "B").read_bytes()
                p = subprocess.Popen([sys.executable, "-I", "-S", "-B", str(script), str(root / "B"), mode],
                                     stdout=subprocess.PIPE, stdin=subprocess.PIPE)
                assert p.stdout.readline() == b"go\n"
                d = rnd.uniform(0, max_delay)
                p.stdin.write(b"c\n"); p.stdin.flush()
                if d:
                    time.sleep(d)
                p.send_signal(signal.SIGKILL)
                p.wait()
                p.stdout.close()
                p.stdin.close()
                if mode == "delete":
                    j = Path(str(root / "B") + "-journal")
                    hot = j.exists() and j.stat().st_size > 0
                    changed = (root / "B").read_bytes() != before
                    state = f"journal={'hot' if hot else 'gone'},db={'written' if changed else 'old'}"
                else:
                    _, _, frames = wal_frames(root / "B")
                    state = f"wal_frames={len(frames)},commit={'yes' if any(frames) else 'no'}"
                with closing(connect(root / "B", mode)) as db:
                    ok = db.execute("PRAGMA integrity_check").fetchone()[0]
                    v = bool(db.execute("SELECT 1 FROM b WHERE kind='V'").fetchone())
                key = (state, "V" if v else "-", ok)
                counts[key] = counts.get(key, 0) + 1
    finally:
        scratch.cleanup()
    return counts, max_delay


# ---------------------------------------------------------------- report

def fmt(r):
    return (f"A={r['A']:2} B={r['B']:3} C@{r['C_turn']} P@{r['P_turn']} "
            f"lateP={int(r['late'])} P_after_request={int(r['after_request'])}")


def main(quick):
    print("python", sys.version.split()[0], "sqlite", sqlite3.sqlite_version)
    print("\n# 1. What the writer sees on turn 2 (B locked as in the reviewed fixture)")
    seen = {}
    for bmode, cut in [("delete", "before"), ("delete", "inserted"), ("delete", "after"),
                       ("wal", "wal-after"), ("wal", "wal-torn"), ("delete", "none")]:
        r = run(cut=cut, rule="wait", bmode=bmode)
        o = r["obs"]
        key = (o["A_sha"], o["A_rows"], o["caller"], o["B_write"])
        seen.setdefault(key, []).append((bmode, cut, o["peek_V"]))
        print(f"{bmode:6} {cut:9} A={o['A_rows']} sha={o['A_sha']} caller(sent,evidence)={o['caller']} "
              f"B write={o['B_write']!r} peek via {o['peek_how']!r} sees_V={int(o['peek_V'])} | final {fmt(r)}")
    # Control: the run whose reply arrived (cut=none) must give a second, distinct view.
    print("distinct writer views without peeking (5 lost-reply runs + 1 delivered-reply control):", len(seen))
    assert len(seen) == 2
    for k, v in seen.items():
        print("  view", k[0], k[1], k[2], "->", [(m, c, int(p)) for m, c, p in v])

    print("\n# 2. Four turns B,A,B,A (continues alternating to turn 12); first rule; P keeps priority")
    table = []
    cuts = [("delete", "none"), ("delete", "before"), ("delete", "inserted"), ("delete", "after"),
            ("wal", "wal-after"), ("wal", "wal-torn")]
    for bmode, cut in cuts:
        for rule in ("wait", "guess", "peek"):
            r = run(cut=cut, rule=rule, bmode=bmode)
            table.append((cut, rule, r))
            print(f"{cut:9} {rule:6} {fmt(r)}")
    o = run(cancel=False)
    print(f"ordinary  -      {fmt(o)}  P on time={int(o['P_turn'] == 3)}")

    print("\n# 3. Mechanisms (cancel run: cut=before i.e. V absent, and cut=after i.e. V present; then ordinary run)")
    mechs = [
        ("priority V, durable retry", dict(mech="priority", rule="priority-guess")),
        ("priority V, courier loses retry", dict(mech="priority", rule="priority-guess", courier_loses_retry=True)),
        ("lease=2 (expires before turn 3)", dict(rule="lease", lease=2)),
        ("lease=2, B clock 1 turn slow", dict(rule="lease", lease=2, clock_skew=-1)),
        ("lease=3 (covers turn 3)", dict(rule="lease", lease=3)),
        ("fence at A read by B (live)", dict(mech="fence-live", rule="fence-live")),
        ("fresh V id on retry", dict(mech="fresh", rule="wait")),
        ("strict duplicate V, error=failure", dict(mech="strict", rule="wait")),
        ("strict duplicate V, error=evidence", dict(mech="strict-as-evidence", rule="wait")),
        ("caller forgets request", dict(rule="wait", amnesia=True)),
        ("2 retry replies lost", dict(rule="wait", lossy_retries=2)),
        ("every retry reply lost (to turn 12)", dict(rule="wait", lossy_retries=99)),
    ]
    for label, kw in mechs:
        okw = {k: v for k, v in kw.items() if k in ("mech", "lease", "clock_skew")}
        r0 = run(cut="before", **kw)
        r1 = run(cut="after", **kw)
        o = run(cancel=False, **okw)
        print(f"{label:38} | V absent: {fmt(r0)} | V present: {fmt(r1)} | ordinary P@{o['P_turn']} "
              f"on time={int(o['P_turn'] == 3)}")

    print("\n# 4. Negative and positive controls")
    g = run(cut="before", rule="guess")
    assert g["late"], "checker missed the guess"
    print("guess with V absent flagged late:", int(g["late"]))
    for cut in ("before", "after"):
        good = run(cut=cut, rule="wait", p_arrival=5)
        bad = run(cut=cut, rule="wait", p_arrival=5, nocheck=True)
        print(f"old P delayed to turn 5, cut={cut}, correct B:", fmt(good))
        print(f"old P delayed to turn 5, cut={cut}, B ignores V (planted):", fmt(bad))
        assert not good["late"] and bad["late"]
    dup = run(cut="after", rule="wait", late_copy=True)
    print("extra duplicate copy of P at turn 5 after release:", fmt(dup))
    assert not dup["late"]
    pos = run(cut="none", rule="wait")
    assert pos["C_turn"] == 2 and not pos["late"]
    print("reply received on turn 1 => release on turn 2:", fmt(pos))

    t0 = time.time()
    print("\n# 5. Real SIGKILL at random times after INSERT, during/around COMMIT (synchronous=FULL)")
    n = 20 if quick else 300
    for mode in ("delete", "wal"):
        c, dmax = sample_kills(mode, n, seed=11)
        print(f"{mode:6} kill delay uniform in [0, {dmax * 1000:.2f} ms] after the parent tells the child to COMMIT")
        for (state, v, ok), k in sorted(c.items()):
            print(f"{mode:6} {state:32} V={v} integrity={ok} trials={k}")
    print(f"kill sampling took {time.time() - t0:.0f} s")

    # assertions on the four-turn table
    for cut, rule, r in table:
        v_present = cut in ("none", "after", "wal-after")
        assert ("V" in r["B"]) and r["A"] == "RC", (cut, rule, r)
        assert r["late"] == (rule == "guess" and not v_present), (cut, rule, r)
        if rule == "peek":
            assert r["C_turn"] == (2 if v_present else 4), (cut, r)
    print("\nall assertions passed")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("assertions required")
    if sys.argv[1:2] == ["--child"]:
        _, _, root, bmode, op, turn, cut, cid = sys.argv
        handle(Path(root), bmode, op, int(turn), cut=cut, cid=cid)
        raise SystemExit("missed exit")
    main("--quick" in sys.argv)
