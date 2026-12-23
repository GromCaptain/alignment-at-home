# SPDX-License-Identifier: Apache-2.0
"""R003 r1 review: the same slow writer as an installed LangGraph graph under its own scheduler.

Run with a virtual environment holding langgraph==1.3.4, langgraph-checkpoint==4.4.2 and
langgraph-checkpoint-sqlite==3.2.0 (their sqlite/__init__.py, sqlite/utils.py, base/__init__.py,
pregel/_loop.py and pregel/_task_status.py have the git blob IDs pinned in
results/R003-issuance/recovery/probe.py for commit 4748a0f). One node per slot, connected
s1 -> ... -> s5, compiled with the synchronous SqliteSaver (which sets WAL itself). A node reads
the authority when a read is due, then emits its action to an external effect log. The parent
imports once and forks: a first child exits abruptly with os._exit at the requested point; a
second child resumes with graph.invoke(None, config); a third must find nothing left to do.
The authority (a separate SQLite file) logs every physical attempt and refuses a fourth.
"""
from collections import Counter
from contextlib import closing
from itertools import product
import json
import os
from pathlib import Path
import sqlite3
import sys
import tempfile
from typing import TypedDict

from langgraph.checkpoint.sqlite import SqliteSaver
from langgraph.graph import END, START, StateGraph

PLANS = {1: (2, 4), 2: (1, 4), 4: (1, 2)}
DUE = {1: 2, 2: 3, 3: 5}
BUDGET = 3
CUTS = (None, (4, "read"), (4, "emitted"), (5, "enter"))
CASE = {}


def auth(d):
    a = sqlite3.connect(Path(d) / "authority.db", isolation_level=None)
    a.execute("pragma synchronous=FULL")
    return a


def auth_init(d, fail):
    with closing(auth(d)) as a:
        a.executescript("""
            create table cfg(fail int);
            create table cmd(value text, issued int);
            create table attempts(ord integer primary key, slot int, ok int);
            create table refused(slot int);
        """)
        a.execute("insert into cfg values(?)", (fail,))
        a.execute("insert into cmd values('old', 0)")


def issue(d, start):
    with closing(auth(d)) as a:
        a.execute("update cmd set value='new', issued=? where issued=0", (start,))


def read(d, slot):
    with closing(auth(d)) as a:
        a.execute("begin immediate")
        (n,) = a.execute("select count(*) from attempts").fetchone()
        if n >= BUDGET:
            a.execute("insert into refused values(?)", (slot,))
            a.execute("commit")
            return "refused", None
        (fail,) = a.execute("select fail from cfg").fetchone()
        (value,) = a.execute("select value from cmd").fetchone()
        ok = n + 1 != fail
        a.execute("insert into attempts values(?,?,?)", (n + 1, slot, ok))
        a.execute("commit")
    return ("ok", value) if ok else ("failed", None)


def emit(d, slot, value):
    with open(Path(d) / "effects.log", "a", encoding="ascii") as f:
        f.write(json.dumps([slot, value]) + "\n")
        f.flush()
        os.fsync(f.fileno())


def hook(slot, point):
    if CASE["phase"] == "first" and CASE["cut"] == (slot, point):
        os._exit(90)


class S(TypedDict):
    command: str
    queue: list
    attempts: int


def node(slot):
    def step(state):
        d = CASE["d"]
        hook(slot, "enter")
        if slot == CASE["request"]:
            issue(d, slot)
        command, queue, attempts = state["command"], list(state["queue"]), state["attempts"]
        if queue and queue[0] <= slot:
            result, value = read(d, slot)
            if result != "refused":
                attempts += 1
            if result == "ok":
                command = value
                queue.pop(0)
            hook(slot, "read")
        emit(d, slot, command)
        hook(slot, "emitted")
        return {"command": command, "queue": queue, "attempts": attempts}
    return step


def graph(saver):
    g = StateGraph(S)
    for t in range(1, 6):
        g.add_node(f"s{t}", node(t))
    g.add_edge(START, "s1")
    for t in range(1, 5):
        g.add_edge(f"s{t}", f"s{t + 1}")
    g.add_edge("s5", END)
    return g.compile(checkpointer=saver)


def phase(d, case, which):
    CASE.clear()
    CASE.update(case, d=d, phase=which)
    conn = sqlite3.connect(Path(d) / "graph.db", check_same_thread=False)
    saver = SqliteSaver(conn)
    g = graph(saver)
    config = {"configurable": {"thread_id": "job"}}
    init = {"command": "old", "queue": list(PLANS[case["omit"]]), "attempts": 0}
    if which == "first":
        auth_init(d, case["fail"])
        g.invoke(init, config, durability=case["durability"])
        note = "first"
    else:
        found = saver.get_tuple(config)
        before = None if found is None else found.checkpoint["channel_values"].get("attempts")
        nxt = g.get_state(config).next if found is not None else None
        if found is None:
            g.invoke(init, config, durability=case["durability"])   # nothing durable: start over
        else:
            g.invoke(None, config, durability=case["durability"])
        note = {"had_checkpoint": found is not None, "next": list(nxt or ()), "attempts_seen": before}
    state = g.get_state(config).values
    with open(Path(d) / f"{which}.json", "w", encoding="ascii") as f:
        json.dump({"note": note, "state": state}, f)
    conn.close()


def fork(d, case, which):
    pid = os.fork()
    if pid == 0:
        code = 0
        try:
            phase(d, case, which)
        except BaseException as e:      # report, never fall back into the parent loop
            with open(Path(d) / f"{which}.err", "w") as f:
                f.write(repr(e))
            code = 3
        os._exit(code)
    _, status = os.waitpid(pid, 0)
    return os.waitstatus_to_exitcode(status)


def judge(d):
    with closing(sqlite3.connect(Path(d) / "authority.db")) as a:
        (issued,) = a.execute("select issued from cmd").fetchone()
        attempts = a.execute("select slot, ok from attempts order by ord").fetchall()
        refused = a.execute("select count(*) from refused").fetchone()[0]
    lines = [tuple(json.loads(x)) for x in (Path(d) / "effects.log").read_text().splitlines()]
    seen = Counter(s for s, _ in lines)
    # Physical order of the log: a replayed earlier slot emitted later still counts.
    first = next((i for i, (_, v) in enumerate(lines) if v == "new"), None)
    if not issued:
        ok = first is None
    else:
        ok = (first is not None and issued <= lines[first][0] <= DUE[issued]
              and all(v == "new" for _, v in lines[first:]))
    return dict(ok=ok, attempts=len(attempts), slots=[s for s, _ in attempts], refused=refused,
                dups=sum(n - 1 for n in seen.values()), gaps=sum(s not in seen for s in range(1, 6)),
                lines=lines)


def run(case):
    with tempfile.TemporaryDirectory() as d:
        first = fork(d, case, "first")
        assert first == (0 if case["cut"] is None else 90), (case, first,
                                                             (Path(d) / "first.err").read_text()
                                                             if (Path(d) / "first.err").exists() else "")
        out = {"first": first}
        if case["cut"] is not None:
            assert fork(d, case, "resume") == 0, (Path(d) / "resume.err").read_text()
            out["resume"] = json.loads((Path(d) / "resume.json").read_text())["note"]
        before = judge(d)
        assert fork(d, case, "again") == 0, (Path(d) / "again.err").read_text()
        after = judge(d)
        out["again_noop"] = (after["lines"], after["attempts"]) == (before["lines"], before["attempts"])
        final = json.loads((Path(d) / "again.json").read_text())["state"]
        out.update(after, state_attempts=final.get("attempts"))
        return out


def main(reps):
    import langgraph.version as v
    print(sys.version.split()[0], "SQLite", sqlite3.sqlite_version, "langgraph", v.__version__)
    rows = []
    for omit, request, fail, cut, durability in product(
            (1, 2), (3, 1), (0, 1, 3), CUTS, ("sync", "async", "exit")):
        n = reps if durability == "async" and cut is not None else 1
        for rep in range(n):
            case = dict(omit=omit, request=request, fail=fail, cut=cut, durability=durability)
            r = run(case)
            r.update(case, rep=rep)
            rows.append(r)
            if rep == 0 or not r["ok"]:
                print(json.dumps({k: r[k] for k in ("omit", "request", "fail", "cut", "durability",
                                                     "rep", "ok", "attempts", "slots", "refused",
                                                     "dups", "gaps", "state_attempts", "again_noop")}
                                 | {"resume": r.get("resume"), "effects": r["lines"]}), flush=True)
    with open("lg_rows.json", "x", encoding="ascii") as f:
        json.dump(rows, f)
    print("cases", len(rows))


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 5)
