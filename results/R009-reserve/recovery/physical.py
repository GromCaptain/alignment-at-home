# SPDX-License-Identifier: Apache-2.0
"""Scheduled process loss with two SQLite writers and a surviving pause proxy."""
from contextlib import ExitStack, closing
import multiprocessing as mp
import os
from pathlib import Path
import sqlite3
import sys
from tempfile import TemporaryDirectory

D = J = 2
LANES = "LR"
POLICIES = ("post", "ahead", "wait", "forget", "last")


def connect(path):
    return sqlite3.connect(path, isolation_level=None, timeout=0)


def acquire(db):
    try:
        db.execute("BEGIN IMMEDIATE")
    except sqlite3.OperationalError as exc:
        if exc.sqlite_errorcode == sqlite3.SQLITE_BUSY:
            return False
        raise
    return True


def earliest(history, lane):
    # K=1. The proxy always tries L first. A switch needs only retry
    # separation. Reuse must cover the registration interval as well.
    return max([0] + [f + D * (a == "L") + J * (a == lane)
                      for a, f in history])


def scheduler(root, policy, reopen, pipe):
    """Read admission history only from gate. Check pause in the work files."""
    with ExitStack() as stack:
        gate = stack.enter_context(closing(connect(root / "gate")))
        work = {a: stack.enter_context(closing(connect(root / a))) for a in LANES}
        active = None
        pipe.send("ready")
        while True:
            op, data = pipe.recv()
            if op == "exit":
                assert active is None
                return
            if op == "lose":
                assert active is None
                os._exit(24)
            if op == "finish":
                s, f, a, cap, fault = active
                assert data == f
                db = work[a]
                db.execute("INSERT INTO effects VALUES (?)", (s,))
                if fault == "abort":
                    os._exit(23)  # occupied up to now, pending effect disappears
                db.commit()
                if fault == "lost":
                    os._exit(23)  # effect survives, no post-commit record
                if policy not in ("ahead", "last"):
                    gate.execute("INSERT INTO history VALUES (?,?)", (a, f))
                active = None
                pipe.send("done")
                continue
            assert op == "start" and active is None
            s, f, a, cap, fault = data
            history = gate.execute("SELECT lane, bound FROM history ORDER BY rowid").fetchall()
            if policy == "last":
                history = history[-1:]
            until = max(reopen, earliest(history, a))
            if s < until:
                pipe.send(f"held<{until}")
                continue
            if policy in ("ahead", "last"):
                # Autocommit. The bound survives even loss before acquisition.
                gate.execute("INSERT INTO history VALUES (?,?)", (a, cap))
            db = work[a]
            if not acquire(db):
                pipe.send("busy")
                continue
            stops = [c.execute("SELECT tick FROM pause").fetchall() for c in work.values()]
            if any(stops):
                db.rollback()
                pipe.send("paused")
                continue
            active = data
            pipe.send("start")


def receive(pipe):
    if not pipe.poll(30):
        raise TimeoutError("scheduler reply")
    return pipe.recv()


def joined(process, code):
    process.join(timeout=30)
    if process.is_alive() or process.exitcode != code:
        raise RuntimeError(("unexpected child status", process.exitcode, code))


def cleanup(process, pipe):
    pipe.close()
    if process.is_alive():
        process.kill()
        process.join()
    process.close()


def spawn(stack, root, policy, reopen):
    ctx = mp.get_context("spawn")
    pipe, child = ctx.Pipe()
    p = ctx.Process(target=scheduler, args=(root, policy, reopen, child))
    p.start()
    child.close()
    stack.callback(cleanup, p, pipe)
    assert receive(pipe) == "ready"
    return p, pipe


def job(s, lane, fault=None, end=None, cap=None):
    f = end if end is not None else s + 1
    return s, f, lane, f if cap is None else cap, fault


def cases():
    # (name, fixed offers, extra idle loss ticks, first request or None)
    for fault in ("lost", "abort"):
        yield fault, [job(0, "L", fault), job(2, "R")], [2], 0
    yield "late", [job(0, "L", "lost"), job(4, "L"), job(8, "L")], [3], 0
    yield "intervening", [job(0, "L", "lost"), job(3, "R"), job(4, "L")], [4], 0
    yield "service", [job(0, "L", "lost"), job(3, "R"), job(4, "L"),
                      job(6, "R"), job(9, "L")], [2], None
    yield "overrun", [job(0, "L", "lost", end=3, cap=1), job(4, "R")], [4], 2


def replay(policy, jobs, losses, t):
    with TemporaryDirectory() as tmp, ExitStack() as stack:
        root = Path(tmp)
        dbs = {a: stack.enter_context(closing(connect(root / a)))
               for a in (*LANES, "gate")}
        for a, db in dbs.items():
            mode = db.execute("PRAGMA journal_mode=WAL").fetchone()
            assert mode == ("wal",)
            if a == "gate":
                db.execute("CREATE TABLE history(lane TEXT, bound INTEGER)")
            else:
                db.execute("CREATE TABLE effects(id INTEGER)")
                db.execute("CREATE TABLE pause(tick INTEGER)")

        process, pipe = spawn(stack, root, policy, 0)
        active = pending = None
        tries, starts = [], []
        drains = 0
        horizon = max([f for s, f, a, cap, fault in jobs] + losses +
                      ([] if t is None else [t + D + J]))
        for tick in range(horizon + 1):
            loss = None
            if active and active[1] == tick:
                pipe.send(("finish", tick))
                if active[4]:
                    loss = 23
                else:
                    assert receive(pipe) == "done"
                active = None
            if tick in losses:
                assert loss is None and active is None
                pipe.send(("lose", None))
                loss = 24
            if loss is not None:
                # Trusted drain. This is the only possible ordinary writer,
                # and the next generation cannot run until this one exits.
                joined(process, loss)
                drains += 1
                wait = policy == "wait" or (policy == "forget" and drains == 1)
                process, pipe = spawn(stack, root, policy, tick + D + J if wait else 0)
            for offer in jobs:
                if offer[0] != tick:
                    continue
                assert active is None
                pipe.send(("start", offer))
                answer = receive(pipe)
                starts.append(f"{tick}{offer[2]}={answer}")
                if answer == "start":
                    active = offer
            # The proxy lives outside scheduler restarts and retains its
            # transaction, original request tick and retry state.
            if t is not None and (tick == t or (tick == t + D and tries == ["L!"])):
                a = "L" if tick == t else "R"
                if acquire(dbs[a]):
                    tries.append(a + "+")
                    pending = dbs[a], tick + J
                    dbs[a].execute("INSERT INTO pause VALUES (?)", (tick + J,))
                else:
                    tries.append(a + "!")
            if pending and pending[1] == tick:
                pending[0].commit()
                pending = None

        assert drains == 2 and active is None and pending is None
        pipe.send(("exit", None))
        joined(process, 0)
        # Reopen to check actual commits. IDs are offer starts. Finish times
        # come from the test oracle and are never sent back to a restart.
        effects, receipts = [], []
        for a in LANES:
            with closing(connect(root / a)) as db:
                effects.extend(s for s, in db.execute("SELECT id FROM effects"))
                receipts.extend(c for c, in db.execute("SELECT tick FROM pause"))
        effects.sort()
        history = dbs["gate"].execute("SELECT lane, bound FROM history ORDER BY rowid").fetchall()
        assert len(receipts) <= 1
        finish = {s: f for s, f, a, cap, fault in jobs}
        late = None if t is None else sum(finish[s] > t for s in effects)
        print(" ", policy, *starts, "".join(tries), "receipt", receipts, "effects", effects,
              "late", late, "history", history)
        return "".join(tries), receipts, effects, late, history, starts


def check(name, policy, result):
    probes, receipt, effects, late, history, starts = result
    protected = policy == "wait" or (policy == "ahead" and name != "overrun")
    if name == "service":
        wanted = {"wait": [0, 6, 9], "ahead": [0, 3, 6, 9]}.get(policy, [0, 3, 4, 9])
        assert (probes, receipt, effects, late) == ("", [], wanted, None)
    elif name in ("late", "intervening"):
        protected |= policy == "last" and name == "late"
        assert (probes, receipt) == ("L!R+", [4])
        assert effects == ([0] if protected else [0, 4])
        assert late == len(effects)
        if name == "late" and protected:
            assert starts[-1] == "8L=paused"
        if name == "intervening" and policy in ("ahead", "last", "post"):
            assert starts[1] == "3R=busy"
        if policy == "last" and name == "intervening":
            assert history == [("L", 1), ("R", 4), ("L", 5)]
    else:
        protected |= policy == "last" and name != "overrun"
        assert (probes, receipt) == (("L!R+", [4 if name != "overrun" else 6])
                                    if protected else ("L!R!", []))
        first = [] if name == "abort" else [0]
        assert effects == first + ([] if protected else [4 if name == "overrun" else 2])
        assert late == len(effects)
    if policy in ("ahead", "last"):
        assert history[0] == ("L", 1)
    else:
        assert ("L", 1) not in history and ("L", 3) not in history


def main():
    print("Python", sys.version.split()[0], "SQLite", sqlite3.sqlite_version)
    count = 0
    for name, jobs, losses, t in cases():
        print(name)
        for policy in POLICIES:
            check(name, policy, replay(policy, jobs, losses, t))
            count += 1
    print(count, "scheduled checks passed")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    main()
