# SPDX-License-Identifier: Apache-2.0
"""R003 r1. Run only inside a disposable isolated guest, after source review."""
from __future__ import annotations

from collections import namedtuple
from collections.abc import Sequence
from contextlib import closing, contextmanager
from dataclasses import dataclass
import hashlib
import json
from pathlib import Path
import sqlite3
import sys
import tempfile
import threading
from types import SimpleNamespace
from typing import cast

REV = "4748a0f968a89d49985f1a5fdada93897e687afe"
MANIFEST = [
    ("checkpoint/langgraph/checkpoint/base/__init__.py",
     "dafa1a657785339c49f260b75685f335493d0eb3", ((193, 204), (807, 809),)),
    ("checkpoint-sqlite/langgraph/checkpoint/sqlite/utils.py",
     "ba2cb24ec51f9b9dd755ae768cf5d39fddf168d8", ((120, 137),)),
    ("langgraph/langgraph/pregel/_task_status.py",
     "44b79ce8e420bbe9d8af49abdc5534265fa8bb28", ((71, 129),)),
    ("checkpoint-sqlite/langgraph/checkpoint/sqlite/__init__.py",
     "69c418f55c87b217d1beb02308693e4f6ded7b58", ((134, 309), (400, 496),)),
    ("langgraph/langgraph/pregel/_loop.py",
     "426258c00519c85ecd60a2837492b3f113ba56f0", ((869, 888),)),
]
BUNDLE = "b09202b45133b15567b37586c7b52709d7d43bde86e7fee5a24f2400ac6edcce"
SEP = "\n\n### end selection ###\n"
HERE = Path(__file__).resolve().parent
SOURCE = HERE / "selected.txt"


def extract(root):
    sections = []
    for path, digest, spans in MANIFEST:
        data = (Path(root)/"libs"/path).read_bytes().replace(b"\r\n", b"\n")
        header = f"blob {len(data)}\0".encode()
        if hashlib.sha1(header+data).hexdigest() != digest:
            raise ValueError(f"Check revision and line endings for {path}")
        lines = data.decode().split("\n")
        sections.extend("\n".join(lines[a-1:b]) for a,b in spans)
    data = (SEP.join(sections)+"\n").encode()
    if hashlib.sha256(data).hexdigest() != BUNDLE:
        raise ValueError("unexpected source")
    with SOURCE.open("xb") as file:
        file.write(data)
    print(REV, BUNDLE)


# Only ordinary task outputs. No graph import or upstream object deserialization.
ERROR, ERROR_SOURCE_NODE = "__error__", "__error_source_node__"
INTERRUPT, RESUME = "__interrupt__", "__resume__"
NULL_TASK_ID = "00000000-0000-0000-0000-000000000000"
WRITES_IDX_MAP = {}  # neither ordinary channel has a reserved index
CheckpointMetadata = dict
CheckpointTuple = namedtuple("CheckpointTuple", "config checkpoint metadata parent_config pending_writes")


def get_checkpoint_metadata(config, metadata):
    return metadata


def load_source():
    raw = SOURCE.read_bytes()
    if hashlib.sha256(raw).hexdigest() != BUNDLE:
        raise ValueError("unrecognized selection")
    parts = raw.decode().split(SEP)
    code = "\n\n".join(parts[:4]) + "\nclass Store:\n" + "\n".join(parts[4:6])
    code += "\nclass Loop:\n" + parts[6]
    exec(compile(code, "<selected LangGraph methods>", "exec"), globals())


class Codec:
    def dumps_typed(self, value):
        return "json", json.dumps(value).encode()

    def loads_typed(self, pair):
        assert pair[0] == "json"
        return json.loads(pair[1])


def adapter(conn):
    s = Store()
    s.conn, s.lock, s.serde = conn, threading.Lock(), Codec()
    s.is_setup, s._has_task_path = False, True
    return s


KEY = {"configurable": {"thread_id": "job", "checkpoint_ns": ""}}
SNAP = {"id": "p3", "channel_values": {"at": 3, "action": "old"}}


def write(path, form, command):
    with closing(sqlite3.connect(path)) as conn:
        conn.execute("pragma synchronous=FULL")
        conn.execute("pragma wal_autocheckpoint=0")
        s = adapter(conn)
        config = s.put(KEY, SNAP, {}, {})
        assert conn.execute("pragma journal_mode").fetchone()[0] == "wal"
        results = [("receipt", 4)]
        if form == "full":
            results.append(("decision", command))
        s.put_writes(config, results, "read-4")


def reapply(saved, tid, replay=False):
    loop = Loop()
    loop.is_replaying = replay
    loop._reapplied_task_ids = set()
    loop.checkpoint_pending_writes = saved.pending_writes
    task = SimpleNamespace(writes=[])
    if loop._reapplies_pending_writes:
        loop._reapply_writes_to_succeeded_nodes({tid: task})
    return dict(task.writes)


def trial(form, command):
    with tempfile.TemporaryDirectory() as d:
        path = Path(d)/"store.db"
        write(path, form, command)
        with closing(sqlite3.connect(path)) as conn:
            s = adapter(conn)
            saved = s.get_tuple(KEY)
            assert saved.checkpoint == SNAP
            assert s.get_tuple(saved.config).pending_writes == saved.pending_writes
            assert conn.execute("pragma integrity_check").fetchall() == [("ok",)]
            assert not reapply(saved, "other")
            assert not reapply(saved, "read-4", True)
            out = reapply(saved, "read-4")
            expected = {"receipt": 4}
            if form == "full":
                expected["decision"] = command
            assert out == expected
            assert len(saved.pending_writes) == len(expected)
            return out


def read_pairs():
    import base64
    from itertools import product
    rows = json.loads((HERE/"pairs.json").read_text(encoding="ascii"))
    want = set(product(("full", "receipt", "bundle", "retry"), ("old", "new"),
                       ("spill", "saved", "posting")))
    for form, command, cut, db, wal in rows:
        want.remove((form, command, cut))
        with tempfile.TemporaryDirectory() as d:
            path = Path(d)/"store.db"
            original = base64.b64decode(db, validate=True)
            # Negative control on a separate copy. Start is only in the WAL.
            incomplete = Path(d)/"incomplete.db"
            incomplete.write_bytes(original)
            with closing(sqlite3.connect(incomplete)) as conn:
                assert conn.execute("pragma integrity_check").fetchall() == [("ok",)]
                assert adapter(conn).get_tuple(KEY) is None
                assert conn.execute("select count(*) from gate").fetchone() == (0,)
            path.write_bytes(original)
            Path(str(path)+"-wal").write_bytes(base64.b64decode(wal, validate=True))
            with closing(sqlite3.connect(path)) as conn:
                # The first reader has no previous WAL index.
                saved = adapter(conn).get_tuple(KEY)
                assert saved.checkpoint == SNAP
                assert conn.execute("pragma integrity_check").fetchall() == [("ok",)]
                assert conn.execute("select count(*) from pad").fetchone() == (0,)
                assert conn.execute("select count(*) from actions").fetchone() == (3,)
                assert not reapply(saved, "other")
                assert not reapply(saved, "read-4", True)
                out = reapply(saved, "read-4")
                expected = {} if cut == "spill" else {"receipt": 4}
                if form == "full" and expected:
                    expected["decision"] = command
                if form == "bundle" and expected:
                    expected = {"handoff": [4, command]}
                assert out == expected and len(saved.pending_writes) == len(expected)
                print(form, command, cut, out)
    assert not want
    print("pairs and DB-only negative controls", len(rows))


def statement_errors():
    # A local size cap makes the command row fail in SQLite, after encoding.
    # This is a separate failure model from the process exits in wal.py.
    big = {"action": "new", "context": "x"*8192}
    for layout in ("two", "one"):
        for limited in (False, True):
            with tempfile.TemporaryDirectory() as d:
                path = Path(d)/"store.db"
                with closing(sqlite3.connect(path)) as conn:
                    s = adapter(conn)
                    config = s.put(KEY, SNAP, {}, {})
                    if limited:
                        conn.setlimit(sqlite3.SQLITE_LIMIT_LENGTH, 4096)
                        assert conn.getlimit(sqlite3.SQLITE_LIMIT_LENGTH) == 4096
                    outputs = ([("receipt", 4), ("decision", big)] if layout == "two"
                               else [("handoff", [4, big])])
                    try:
                        s.put_writes(config, outputs, "read-4")
                    except sqlite3.DataError as exc:
                        assert limited
                        print("injected", layout, type(exc).__name__)
                    else:
                        assert not limited
                    assert not conn.in_transaction
                with closing(sqlite3.connect(path)) as conn:
                    saved = adapter(conn).get_tuple(KEY)
                    assert saved.checkpoint == SNAP
                    out = reapply(saved, "read-4")
                    expected = dict(outputs)
                    if limited:
                        expected = {"receipt": 4} if layout == "two" else {}
                    print(layout, "limited", limited, "reapplied", list(out))
                    assert out == expected
                    assert conn.execute("pragma integrity_check").fetchall() == [("ok",)]


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    if len(sys.argv) == 3 and sys.argv[1] == "extract":
        extract(sys.argv[2])
    else:
        load_source()
        if sys.argv[1:] == ["pairs"]:
            print(sys.version.split()[0], sqlite3.sqlite_version, REV, BUNDLE)
            read_pairs()
        elif sys.argv[1:] == ["errors"]:
            print(sys.version.split()[0], sqlite3.sqlite_version, REV, BUNDLE)
            statement_errors()
        else:
            assert sys.argv[1:] == ["clean"]
            print(sys.version.split()[0], sqlite3.sqlite_version, REV, BUNDLE)
            for form in ("receipt", "full"):
                for command in ("old", "new"):
                    print(form, "clean", command, trial(form, command))
