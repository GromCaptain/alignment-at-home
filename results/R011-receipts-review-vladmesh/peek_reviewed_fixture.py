# SPDX-License-Identifier: Apache-2.0
"""Run the reviewed four-turn sequence with the reviewed fixture's own handlers and lock model,
adding one read-only nolock look at B during turn 2. Usage: python3 -I -S -B peek_reviewed_fixture.py <path to replay.py>"""
import runpy, sqlite3, sys
from contextlib import closing
m = runpy.run_path(sys.argv[1], run_name="reviewed")
fresh, apply, busy, interrupt, read, observe = (m[k] for k in ("fresh", "apply", "busy", "interrupt", "read", "observe"))
for cut in ("before", "V", "after"):
    with fresh() as root:
        apply(root, "first", "R")
        with busy(root, "A"):                       # turn 1: only B
            interrupt(root, "first", "V", cut)
        with busy(root, "B"):                       # turn 2: only A
            a = read(root, "A")
            try:
                read(root, "B"); normal = "readable"
            except sqlite3.OperationalError as e:
                normal = str(e)
            with closing(sqlite3.connect((root / "B").as_uri() + "?mode=ro&nolock=1", uri=True)) as db:
                peek = "".join(r[0] for r in db.execute("SELECT kind FROM events ORDER BY rowid"))
            release = "V" in peek                   # peek rule: release iff a committed V is visible
            if release:
                apply(root, "first", "C")
        with busy(root, "A"):                       # turn 3: only B, old P first
            apply(root, "first", "P")
            visible = read(root, "B")
            apply(root, "first", "V")
        with busy(root, "B"):                       # turn 4: only A
            apply(root, "first", "C")
        A, B = observe(root)
        late = release and "P" in visible
        print(f"cut={cut:6} turn2: A={a} B normal read: {normal!r}; nolock peek B={peek!r} -> release={int(release)}; "
              f"final A={A} B={B} late={int(late)}")
