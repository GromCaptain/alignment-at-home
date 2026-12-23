# SPDX-License-Identifier: Apache-2.0
"""R003 r1 review: a worker restart across action 4 under the full read scheduler.

Separate implementation, standard library only; it shares no code with wal.py.
* Worker database: real SQLite in WAL mode, synchronous=FULL, 1 KiB pages,
  four-page cache, automatic checkpointing off. A checkpoint row holds the
  scheduler state after action 3 (known command, attempts used, read queue).
* Authority: a separate SQLite database. It holds the command and its issuance
  start, the obstruction's failure ordinal, and logs every physical attempt
  before answering. It refuses a fourth attempt.
* Effects: an append-only file written (with fsync) by the actuator. The worker
  never reads it, so it is an observation outside the checkpoint.
* Abrupt exits: os._exit in a child process at five points of task 4.
Success is judged from the effect log and the authority only.
"""
from contextlib import closing
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from itertools import product
import json
import os
import shutil
from pathlib import Path
import sqlite3
import subprocess
import sys
import tempfile
import threading

PLANS = {1: (2, 4), 2: (1, 4), 4: (1, 2)}   # omitted nominal time -> read times
WEIGHT = {1: 9, 2: 3, 4: 1}
DUE = {1: 2, 2: 3, 3: 5}
BUDGET = 3
FORMS = ("receipt", "split", "bundle", "retry", "planted")
CUTS = ("read", "spill", "saved", "posting", "posted")
ORDERS = ("record", "effect")      # commit the action row first, or emit first
FALLBACKS = ("checkpoint", "original")
TASK = "read-4"
HERE = threading.local()   # per-thread case directory; the worker child uses its cwd


def at(name):
    return Path(getattr(HERE, "d", ".")) / name


# ---------------------------------------------------------------- authority
def auth():
    a = sqlite3.connect(at("authority.db"), isolation_level=None)
    a.execute("pragma synchronous=FULL")
    return a


def auth_init(fail):
    with closing(auth()) as a:
        a.executescript("""
            create table cfg(fail int);
            create table cmd(value text, issued int);
            create table attempts(ord integer primary key, slot int, ok int, value text);
        """)
        a.execute("begin immediate")
        a.execute("insert into cfg values(?)", (fail,))
        a.execute("insert into cmd values('old', 0)")
        a.execute("commit")


def issue(start):
    with closing(auth()) as a:
        a.execute("begin immediate")
        a.execute("update cmd set value='new', issued=? where issued=0", (start,))
        a.execute("commit")


def read(slot):
    """One physical attempt. The authority logs it before the worker sees the answer."""
    with closing(auth()) as a:
        a.execute("begin immediate")
        (n,) = a.execute("select count(*) from attempts").fetchone()
        if n >= BUDGET:
            raise RuntimeError("fourth physical attempt")
        (fail,) = a.execute("select fail from cfg").fetchone()
        (value,) = a.execute("select value from cmd").fetchone()
        ok = n + 1 != fail
        a.execute("insert into attempts values(?,?,?,?)", (n + 1, slot, ok, value if ok else None))
        a.execute("commit")
    return ok, (value if ok else None)


# ---------------------------------------------------------------- effects
def emit(slot, value):
    with open(at("effects.log"), "a", encoding="ascii") as f:
        f.write(json.dumps([slot, value]) + "\n")
        f.flush()
        os.fsync(f.fileno())


# ---------------------------------------------------------------- worker db
def wdb():
    c = sqlite3.connect(at("worker.db"), isolation_level=None)
    c.execute("pragma synchronous=FULL")
    c.execute("pragma wal_autocheckpoint=0")
    c.execute("pragma cache_size=4")
    return c


def winit(c, omit):
    c.execute("pragma page_size=1024")
    assert c.execute("pragma journal_mode=wal").fetchone() == ("wal",)
    c.executescript("""
        create table gate(omit_slot int);
        create table actions(slot int primary key, value text);
        create table checkpoint(at int primary key, state text);
        create table writes(task text, idx int, channel text, value text,
                            primary key(task, idx));
        create table pad(id integer primary key, v blob);
    """)
    c.execute("begin immediate")
    c.execute("insert into gate values(?)", (omit,))
    c.execute("commit")


def hit(c, cut, here):
    if cut != here:
        return
    if here in ("spill", "posting"):
        assert c.in_transaction
        # With a four-page cache this pushes uncommitted frames into the WAL.
        c.execute("insert into pad(v) values(zeroblob(65536))")
    else:
        assert not c.in_transaction
    os._exit(80 + CUTS.index(here))


def act(c, slot, value, order, cut=None):
    if order == "effect":
        emit(slot, value)
    c.execute("begin immediate")
    c.execute("insert into actions values(?,?)", (slot, value))
    hit(c, cut, "posting")
    c.execute("commit")
    hit(c, cut, "posted")
    if order == "record":
        emit(slot, value)


def outputs(form, ok, command):
    decision = {"ok": ok, "command": command}
    if form == "split":
        return [("receipt", 4), ("decision", decision)]
    if form in ("bundle", "planted"):
        return [("handoff", dict(decision, slot=4))]
    return [("receipt", 4)]           # receipt and retry keep only the receipt


def child(omit, request, fail, form, cut, order):
    auth_init(fail)
    with closing(wdb()) as c:
        winit(c, omit)
        command, queue, attempts = "old", list(PLANS[omit]), 0
        for t in (1, 2, 3):
            if t == request:
                issue(t)
            if queue and queue[0] <= t:
                ok, value = read(t)
                attempts += 1
                if ok:
                    command = value
                    queue.pop(0)
            act(c, t, command, order)
        c.execute("begin immediate")
        c.execute("insert into checkpoint values(3, ?)", (json.dumps(
            {"command": command, "attempts": attempts, "queue": queue}),))
        c.execute("commit")
        if queue and queue[0] <= 4:
            ok, value = read(4)
            new = value if ok else command
            hit(c, cut, "read")
            c.execute("begin immediate")
            for i, (k, v) in enumerate(outputs(form, ok, new)):
                c.execute("insert into writes values(?,?,?,?)", (TASK, i, k, json.dumps(v)))
            hit(c, cut, "spill")
            c.execute("commit")
            hit(c, cut, "saved")
            if ok:
                command = new
                queue.pop(0)
        else:
            assert cut in (None, "posting", "posted")
        act(c, 4, command, order, cut)
        if queue and queue[0] <= 5:
            ok, value = read(5)
            if ok:
                command = value
                queue.pop(0)
        act(c, 5, command, order)
        assert cut is None


# ---------------------------------------------------------------- recovery
def recover(form, order, fallback):
    """Fresh connection after the exit. Returns the number of extra reads and starved retries."""
    extra = starved = 0
    with closing(wdb()) as c:
        assert c.execute("pragma integrity_check").fetchall() == [("ok",)]
        assert c.execute("select count(*) from pad").fetchone() == (0,)
        state = json.loads(c.execute("select state from checkpoint where at=3").fetchone()[0])
        rows = c.execute("select channel, value from writes where task=? order by idx",
                         (TASK,)).fetchall()
        out = {k: json.loads(v) for k, v in rows}
        have = dict(c.execute("select slot, value from actions").fetchall())
        assert {1, 2, 3} <= set(have)
        if 5 in have:
            return extra, starved
        queue, attempts, known = state["queue"], state["attempts"], state["command"]
        lost = known if fallback == "checkpoint" else "old"
        if form == "planted" and out:
            out = {"receipt": 4}     # negative control: recovery drops the saved decision
        decision = out.get("decision") or out.get("handoff")
        sched4 = bool(queue) and queue[0] <= 4
        if sched4:
            attempts += 1            # the slot-4 read was spent before any cut
        if decision is not None:
            if decision["ok"]:
                queue.pop(0)
            command = decision["command"]
        elif sched4 and "receipt" in out and (form in ("receipt", "planted") or 4 in have):
            queue.pop(0)             # receipt taken as completion of the read
            command = lost
        elif sched4:
            command = lost           # read lost, or retry policy: head stays for slot 5
        else:
            command = known
        if 4 in have:
            command = have[4]        # a committed action is authoritative for 5
        else:
            act(c, 4, command, order)
        if queue and queue[0] <= 5:
            if attempts < BUDGET:
                ok, value = read(5)
                attempts += 1
                extra += sched4 and queue[0] == 4 and decision is None
                if ok:
                    command = value
                    queue.pop(0)
            else:
                starved = 1
        act(c, 5, command, order)
    return extra, starved


# ---------------------------------------------------------------- judging
def judge(d):
    """Outcome from the authority and the external effect log only."""
    with closing(sqlite3.connect(Path(d) / "authority.db")) as a:
        (issued,) = a.execute("select issued from cmd").fetchone()
        attempts = a.execute("select ord, slot, ok from attempts order by ord").fetchall()
    lines = [tuple(json.loads(x)) for x in (Path(d) / "effects.log").read_text().splitlines()]
    first, dups, conflicts = {}, 0, 0
    for slot, value in lines:
        if slot in first:
            dups += 1
            conflicts += value != first[slot]
        else:
            first[slot] = value
    gaps = sum(s not in first for s in range(1, 6))
    news = [s for s, v in lines if v == "new"]
    if not issued:
        ok = not news
    else:
        t = min(news, default=99)
        ok = issued <= t <= DUE[issued] and all(v == "new" for s, v in lines if s >= t)
    return dict(issued=issued, ok=ok, attempts=len(attempts), failed=sum(not x[2] for x in attempts),
                dups=dups,
                conflicts=conflicts, gaps=gaps, lines=lines)


def local_view(d):
    with closing(sqlite3.connect(Path(d) / "worker.db")) as c:
        return dict(c.execute("select slot, value from actions").fetchall())


def wal_tail(d):
    """Frames after the last commit frame, read from the bytes before any reopen."""
    data = (Path(d) / "worker.db-wal").read_bytes()
    size = int.from_bytes(data[8:12], "big")
    n, rem = divmod(len(data) - 32, size + 24)
    assert rem == 0
    last = 0
    for i in range(n):
        pos = 32 + i * (size + 24)
        if int.from_bytes(data[pos + 4:pos + 8], "big"):
            last = i + 1
    return n - last


def model(omit, request, fail):
    """Pure scheduler without storage, for clean runs: (effects, reads)."""
    command, queue, n, effects = "old", list(PLANS[omit]), 0, []
    for t in range(1, 6):
        if queue and queue[0] <= t:
            n += 1
            if n != fail:
                command = "new" if 0 < request <= t else "old"
                queue.pop(0)
        effects.append((t, command))
    return effects, n


def sched4(omit, fail):
    queue, n = list(PLANS[omit]), 0
    for t in (1, 2, 3):
        if queue and queue[0] <= t:
            n += 1
            if n != fail:
                queue.pop(0)
    return bool(queue) and queue[0] <= 4


def run(omit, request, fail, form, cut, order):
    """One worker child, then a separate recovery for each fallback on a copy."""
    results = {}
    with tempfile.TemporaryDirectory() as d0:
        p = subprocess.run([sys.executable, "-I", "-S", "-B", "-W", "error", str(Path(__file__).resolve()),
                            "worker", str(omit), str(request), str(fail), form, str(cut), order],
                           cwd=d0, capture_output=True, timeout=60)
        want = 0 if cut is None else 80 + CUTS.index(cut)
        if p.returncode != want or p.stdout or p.stderr:
            raise RuntimeError((omit, request, fail, form, cut, order, p.returncode, p.stderr[-400:]))
        tail = wal_tail(d0) if cut in ("spill", "posting") else None
        if cut in ("spill", "posting"):
            assert tail > 0
        for fallback in FALLBACKS:
            with tempfile.TemporaryDirectory() as d:
                for name in os.listdir(d0):
                    shutil.copyfile(Path(d0) / name, Path(d) / name)
                HERE.d = d
                try:
                    extra, starved = recover(form, order, fallback)
                    before = (at("effects.log").read_text(), judge(d)["attempts"])
                    assert recover(form, order, fallback) == (0, 0)  # second resume is a no-op
                    assert (at("effects.log").read_text(), judge(d)["attempts"]) == before
                finally:
                    del HERE.d
                out = judge(d)
                out.update(extra=extra, starved=starved, local=local_view(d), tail=tail)
                results[fallback] = out
    return results


def local_ok(vals, issued):
    if not issued:
        return "new" not in vals
    t = vals.index("new") + 1 if "new" in vals else 99
    return issued <= t <= DUE[issued] and all(v == "new" for v in vals[t - 1:])


def grid(omit):
    """All cases for one private plan. Effect-first actuation differs only at the action cuts."""
    print(sys.version.split()[0], "SQLite", sqlite3.sqlite_version, "plan omitting", omit)
    cases = [(omit, request, fail, form, cut, order) for request, fail, form, cut, order in product(
        range(4), range(4), FORMS, (None, *CUTS), ORDERS)
        if not (cut in ("read", "spill", "saved") and not sched4(omit, fail))
        and not (order == "effect" and cut not in ("posting", "posted"))]
    rows = []
    with ThreadPoolExecutor(3) as pool:
        for case, results in zip(cases, pool.map(lambda c: run(*c), cases)):
            _, request, fail, form, cut, order = case
            for fallback, r in results.items():
                if fail and not r["failed"]:
                    continue   # ordinal never reached: same run as no failure
                if cut is None:
                    effects, n = model(omit, request, fail)
                    assert r["lines"] == effects and r["attempts"] == n, case
                    assert r["extra"] == r["starved"] == 0
                r.update(omit=omit, request=request, fail=fail, form=form, cut=cut, order=order,
                         fallback=fallback)
                r["local"] = [r["local"][t] for t in range(1, 6)]
                r["lok"] = local_ok(r["local"], r["issued"])
                rows.append(r)
    return rows


def show(rows):
    def sel(**kw):
        return [r for r in rows if all(r[k] == v for k, v in kw.items())]

    print("cases", len(rows), "abrupt exits", sum(r["cut"] is not None for r in rows),
          "WAL tails at spill/posting", sorted({r["tail"] for r in rows if r["tail"]}))
    clean = sel(cut=None)
    print("clean runs (each equal to the pure scheduler):", len(clean),
          "issued", sum(bool(r["request"]) for r in clean),
          "timely", sum(r["ok"] and bool(r["request"]) for r in clean))

    print("\n[A] #115 grid: no failure, plans omitting 1 or 2, request at 3 or none,"
          " record-first, checkpoint fallback")
    for form in FORMS:
        base = [r for r in sel(fail=0, order="record", fallback="checkpoint", form=form)
                if r["omit"] in (1, 2) and r["request"] in (0, 3) and r["cut"]]
        issued = [r for r in base if r["request"] == 3]
        print(f"  {form:8} exits {len(base):2}  misses {sum(not r['ok'] for r in issued)}/"
              f"{len(issued)}  extra reads {sum(r['extra'] for r in base)}")

    print("\n[B] request at 3 on plans with slot 4, record-first, checkpoint fallback:"
          " misses per cut (read spill saved posting posted)")
    for omit, fail, label in ((1, 1, "omit 1, failed read at 2, retry at 3"),
                              (2, 1, "omit 2, failed read at 1, retry at 2"),
                              (1, 2, "omit 1, failed read at 4, retry due at 5"),
                              (2, 2, "omit 2, failed read at 4, retry due at 5"),
                              (1, 3, "omit 1, no prior failure, re-read at 5 fails"),
                              (2, 3, "omit 2, no prior failure, re-read at 5 fails")):
        print("  " + label)
        for form in FORMS:
            cells = []
            for cut in CUTS:
                found = sel(omit=omit, request=3, fail=fail, form=form, cut=cut,
                            order="record", fallback="checkpoint")
                assert len(found) <= 1
                cells.append("-" if not found else "ok" if found[0]["ok"] else "MISS")
            print(f"    {form:8} " + " ".join(f"{x:4}" for x in cells))

    print("\n[C] all exits, all plans and requests, failure ordinals 0..3:"
          " misses on issued cases (record-first)")
    for fallback in FALLBACKS:
        for form in FORMS:
            ex = sel(form=form, order="record", fallback=fallback)
            ex = [r for r in ex if r["cut"] and r["request"]]
            byr = Counter(r["request"] for r in ex if not r["ok"])
            print(f"  {fallback:10} {form:8} issued exits {len(ex):3}  misses {sum(byr.values()):3}"
                  f"  by request time {dict(sorted(byr.items()))}"
                  f"  starved retries {sum(r['starved'] for r in ex)}")
    silent = [r for r in rows if r["request"] == 0]
    assert all(r["ok"] for r in silent)
    print("  silent cases (no request):", len(silent), "all ordinary")

    print("\n[D] external effect log versus the local action table")
    for order in ORDERS:
        ex = [r for r in sel(order=order, fallback="checkpoint") if r["cut"] and r["form"] != "planted"]
        disagree = [r for r in ex if r["ok"] != r["lok"]]
        print(f"  {order}-first: exits {len(ex)}  slots with no effect {sum(r['gaps'] for r in ex)}"
              f"  duplicate effects {sum(r['dups'] for r in ex)}"
              f"  conflicting duplicates {sum(r['conflicts'] for r in ex)}"
              f"  local table and effect log disagree on success {len(disagree)}")
        for r in disagree[:3]:
            print("    e.g.", {k: r[k] for k in ("omit", "request", "fail", "form", "cut")},
                  "effects", r["lines"], "local", r["local"])

    print("\n[E] planted error: recovery ignores the saved decision (bundle layout)")
    for fallback in FALLBACKS:
        p = [r for r in sel(form="planted", order="record", fallback=fallback) if r["cut"]]
        q = [r for r in sel(form="receipt", order="record", fallback=fallback) if r["cut"]]
        key = lambda r: (r["omit"], r["request"], r["fail"], r["cut"])
        assert {key(r): r["ok"] for r in p} == {key(r): r["ok"] for r in q}
        print(f"  {fallback}: planted misses {sum(not r['ok'] for r in p)}"
              f" = receipt-policy misses {sum(not r['ok'] for r in q)} on the same {len(p)} exits")
    return rows


def tamper():
    """Planted errors in the judge's input: one flipped and one deleted effect."""
    with tempfile.TemporaryDirectory() as d:
        cwd = os.getcwd()
        os.chdir(d)
        try:
            child(1, 3, 0, "bundle", None, "record")
            good = judge(d)
            assert good["ok"] and good["gaps"] == 0
            lines = Path("effects.log").read_text().splitlines()
            Path("effects.log").write_text("\n".join(lines[:-1] + ['[5, "old"]']) + "\n")
            assert not judge(d)["ok"]
            Path("effects.log").write_text("\n".join(lines[:3] + lines[4:]) + "\n")
            assert judge(d)["gaps"] == 1
            Path("effects.log").write_text("\n".join(lines + ['[4, "old"]']) + "\n")
            bad = judge(d)
            assert not bad["ok"] and bad["conflicts"] == 1
        finally:
            os.chdir(cwd)
    print("judge controls: a flipped final effect is a miss, a deleted effect a gap,"
          " a late conflicting duplicate a miss")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    if sys.argv[1:2] == ["worker"]:
        o, rq, f, form, cut, order = sys.argv[2:]
        child(int(o), int(rq), int(f), form, None if cut == "None" else cut, order)
    else:
        tamper()
        if sys.argv[1:2] == ["grid"]:
            omit = int(sys.argv[2])
            rows = grid(omit)
            with open(f"rows-{omit}.json", "x", encoding="ascii") as f:
                json.dump(rows, f)
            print("cases", len(rows))
        else:
            assert sys.argv[1] == "show" and len(sys.argv) == 5
            rows = [r for name in sys.argv[2:] for r in json.loads(Path(name).read_text())]
            for r in rows:
                r["lines"] = [tuple(x) for x in r["lines"]]
            show(rows)
