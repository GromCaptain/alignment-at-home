# SPDX-License-Identifier: Apache-2.0
"""R003 r1. Local worker loss, real SQLite WAL, synthetic application and slots."""
import base64
from collections import Counter
from contextlib import closing
from itertools import product
import json
import os
from pathlib import Path
import sqlite3
import struct
import subprocess
import sys
import tempfile

FORMS = ("receipt", "full", "bundle", "retry")
CUTS = ("read", "spill", "saved", "posting", "posted")
PLANS = {1: [2, 4], 2: [1, 4], 4: [1, 2]}
JOB = "job"
TASK = "read-4"
SNAP = {"id": "p3", "channel_values": {"at": 3, "action": "old"}}


def encode(x):
    return json.dumps(x).encode()


def connect(path):
    c = sqlite3.connect(path, isolation_level=None)
    c.execute("pragma synchronous=FULL")
    c.execute("pragma wal_autocheckpoint=0")
    c.execute("pragma cache_size=4")
    assert c.execute("pragma synchronous").fetchone() == (2,)
    return c


def start(c, omit, command):
    # A small compatible storage layout for ordinary JSON outputs. No graph import.
    c.execute("pragma page_size=1024")
    assert c.execute("pragma journal_mode=WAL").fetchone() == ("wal",)
    c.executescript("""
        create table authority(job text primary key, command text, issued int);
        create table gate(job text primary key, omit int, early text);
        create table actions(job text, slot int, value text, primary key(job,slot));
        create table pad(id integer primary key, v blob);
        create table checkpoints(thread_id text, checkpoint_ns text, checkpoint_id text,
          parent_checkpoint_id text, type text, checkpoint blob, metadata blob,
          primary key(thread_id,checkpoint_ns,checkpoint_id));
        create table writes(thread_id text, checkpoint_ns text, checkpoint_id text,
          task_id text, task_path text, idx int, channel text, type text, value blob,
          primary key(thread_id,checkpoint_ns,checkpoint_id,task_id,idx));
    """)
    assert c.execute("pragma wal_checkpoint(truncate)").fetchone() == (0, 0, 0)
    # Omission and actions through slot 3 are fixed inputs. At most one command.
    c.execute("begin immediate")
    early = [t for t in PLANS[omit] if t < 3]
    c.execute("insert into gate values(?,?,?)", (JOB, omit, json.dumps(early)))
    c.execute("insert into authority values(?,?,?)", (JOB, command, int(command == "new")))
    c.executemany("insert into actions values(?,?,?)", [(JOB, t, "old") for t in (1, 2, 3)])
    c.execute("insert into checkpoints values(?,?,?,?,?,?,?)",
              (JOB, "", "p3", None, "json", encode(SNAP), b"{}"))
    c.commit()


def attempt(c):
    return c.execute("select command from authority where job=?", (JOB,)).fetchone()[0]


def save(c, outputs):
    c.executemany("insert into writes values(?,?,?,?,?,?,?,?,?)", [
        (JOB, "", "p3", TASK, "", i, key, "json", encode(value))
        for i, (key, value) in enumerate(outputs.items())])


def post(c, slot, value):
    c.execute("insert into actions values(?,?,?)", (JOB, slot, value))


def fail(c, cut, here):
    if cut != here:
        return
    if here in ("spill", "posting"):
        # Force dirty frames into an open WAL transaction, including an
        # uncommitted tail that can be observed before any new connection.
        assert c.in_transaction
        c.execute("insert into pad(v) values(zeroblob(98304))")
    else:
        assert not c.in_transaction
    os._exit(71 + CUTS.index(here))


def child(omit, command, form, cut):
    # Only the parent supplies a fresh, empty working directory.
    path = Path("trial.db")
    with path.open("xb"):
        pass
    with closing(connect(path)) as c:
        start(c, omit, command)
        if omit == 4:
            assert cut == "clean"
            value = "old"
        else:
            value = attempt(c)
            fail(c, cut, "read")
            c.execute("begin immediate")
            outputs = {"receipt": 4}
            if form == "full":
                outputs["decision"] = value
            elif form == "bundle":
                outputs = {"handoff": [4, value]}
            save(c, outputs)
            fail(c, cut, "spill")
            c.commit()
            fail(c, cut, "saved")
        c.execute("begin immediate")
        post(c, 4, value)
        fail(c, cut, "posting")
        c.commit()
        fail(c, cut, "posted")
        assert cut == "clean"


def frames(data):
    # Diagnostic only. SQLite itself decides which frames are valid.
    assert data[:4] in (bytes.fromhex("377f0682"), bytes.fromhex("377f0683"))
    size = int.from_bytes(data[8:12], "big")
    n, rem = divmod(len(data)-32, size+24)
    assert size == 1024 and not rem and n > 0
    ends = []
    for i in range(n):
        pos = 32 + i*(size+24)
        page, count = struct.unpack_from(">II", data, pos)
        assert page and data[pos+8:pos+16] == data[16:24]
        if count:
            ends.append(i+1)
    return len(ends), n-ends[-1]


def pending(c):
    rows = c.execute("select channel,value from writes where thread_id=? and "
                     "checkpoint_ns='' and checkpoint_id='p3' and task_id=? order by idx",
                     (JOB, TASK)).fetchall()
    return [(k, json.loads(v)) for k, v in rows]


def actions(c):
    return c.execute("select slot,value from actions where job=? order by slot", (JOB,)).fetchall()


def resume(c, mode):
    # Run before the next outstanding action. A missing result at 4 costs
    # one attempt, whether or not its receipt survived.
    c.execute("begin immediate")
    omit, early = c.execute("select omit,early from gate where job=?", (JOB,)).fetchone()
    late = omit != 4
    output = dict(pending(c))
    if "handoff" in output:
        slot, decision = output["handoff"]
        assert slot == 4 and decision in ("old", "new")
        output = {"receipt": slot, "decision": decision}
    have = dict(actions(c))
    extra = 0
    if 4 not in have:
        post(c, 4, output.get("decision", "old"))
    if 5 not in have:
        current = dict(actions(c))[4]
        retry = late and 4 not in have and (
            not output or (mode == "retry" and "decision" not in output))
        if retry:
            current = attempt(c)
            extra = 1
        post(c, 5, current)
    c.commit()
    assert len(json.loads(early)) + int(late) + extra <= 3
    return actions(c), extra


def run(omit, command, form, cut, export):
    with tempfile.TemporaryDirectory() as d:
        path = Path(d)/"trial.db"
        p = subprocess.run([sys.executable, "-I", "-S", "-B", "-W", "error",
                            str(Path(__file__).resolve()), "worker", str(omit),
                            command, form, cut], cwd=d, capture_output=True, timeout=30)
        expected = 0 if cut == "clean" else 71 + CUTS.index(cut)
        if p.returncode != expected or p.stdout or p.stderr:
            raise RuntimeError((omit, command, form, cut, p.returncode, p.stderr[:500]))
        tail = 0
        if cut != "clean":
            wal = Path(str(path)+"-wal").read_bytes()
            commits, tail = frames(wal)
            assert commits == 1 + (cut in ("saved", "posting", "posted")) + (cut == "posted")
            assert (tail > 0) == (cut in ("spill", "posting"))
            if export is not None and omit == 1 and cut in ("spill", "saved", "posting"):
                export.append([form, command, cut, *[base64.b64encode(x).decode("ascii")
                                                     for x in (path.read_bytes(), wal)]])
        with closing(connect(path)) as c:
            assert c.execute("pragma integrity_check").fetchall() == [("ok",)]
            assert c.execute("select count(*) from pad").fetchone() == (0,)
            assert c.execute("select * from authority").fetchall() == [
                (JOB, command, int(command == "new"))]
            assert c.execute("select * from gate").fetchall() == [
                (JOB, omit, json.dumps([t for t in PLANS[omit] if t <= 2]))]
            assert c.execute("select checkpoint from checkpoints").fetchall() == [(encode(SNAP),)]
            saved = omit != 4 and cut not in ("read", "spill")
            wanted = [("receipt", 4)] if saved else []
            if saved and form == "full":
                wanted.append(("decision", command))
            if saved and form == "bundle":
                wanted = [("handoff", [4, command])]
            assert pending(c) == wanted
            prefix = [(t, "old") for t in (1, 2, 3)]
            if cut in ("posted", "clean"):
                prefix.append((4, command if omit != 4 else "old"))
            assert actions(c) == prefix
            result, extra = resume(c, form)
        with closing(connect(path)) as c:
            assert resume(c, form) == (result, 0)
            assert c.execute("pragma integrity_check").fetchall() == [("ok",)]
        return result, extra, tail


def suite(export):
    print(sys.version.split()[0], sqlite3.sqlite_version)
    with closing(sqlite3.connect(":memory:")) as c:
        print(c.execute("select sqlite_source_id()").fetchone()[0])
    counts, tails = Counter(), []
    for form, omit, command, cut in product(FORMS, PLANS, ("old", "new"), ("clean", *CUTS)):
        if omit == 4 and cut != "clean":
            continue
        rows, extra, tail = run(omit, command, form, cut, export)
        if tail:
            tails.append(tail)
        assert [x for x,_ in rows] == [1, 2, 3, 4, 5]
        assert [x for _,x in rows[:3]] == ["old"]*3
        late = omit != 4
        gap = cut in ("saved", "posting")
        miss = late and command == "new" and gap and form == "receipt"
        retry = late and (cut in ("read", "spill") or (gap and form == "retry"))
        first = "old" if not late or retry or miss else command
        last = command if late and not miss else "old"
        assert rows[3:] == [(4, first), (5, last)] and extra == retry
        counts[form, "exits" if cut != "clean" else "clean"] += 1
        counts[form, "late misses"] += int(miss)
        counts[form, "extra"] += extra
        if late and command == "new":
            print(form, omit, cut, first, last, extra)
    print("uncommitted tails", len(tails), min(tails), max(tails))
    for form in FORMS:
        print(form, [counts[form,k] for k in ("clean","exits","late misses","extra")])


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    if len(sys.argv) == 6 and sys.argv[1] == "worker":
        child(int(sys.argv[2]), *sys.argv[3:])
    else:
        assert sys.argv[1:] in ([], ["export"])
        cases = [] if len(sys.argv) == 2 else None
        suite(cases)
        if cases is not None:
            with open("pairs.json", "x", encoding="ascii") as f:
                json.dump(cases, f)
            print("exported pairs", len(cases))
