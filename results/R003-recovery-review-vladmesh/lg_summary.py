# SPDX-License-Identifier: Apache-2.0
"""Summarise lg_rows.json written by lg_restart.py (standard library only)."""
from collections import defaultdict
import json
import sys

DUE = {1: 2, 2: 3, 3: 5}


def classify(r):
    lines = [tuple(x) for x in r["lines"]]
    issued = r["request"]
    # Per slot label: did a "new" effect at a slot within the window appear, and
    # was any "old" effect emitted after the first "new" (a replayed stale action)?
    first = next((i for i, (_, v) in enumerate(lines) if v == "new"), None)
    timely = first is not None and issued <= lines[first][0] <= DUE[issued]
    stale = first is not None and any(v == "old" for _, v in lines[first:])
    return timely, stale


def main(path):
    rows = json.load(open(path))
    groups = defaultdict(lambda: [0, 0, 0, 0, 0, 0])
    for r in rows:
        timely, stale = classify(r)
        cut = "clean" if r["cut"] is None else f"{r['cut'][0]}:{r['cut'][1]}"
        g = groups[r["durability"], r["omit"], r["request"], r["fail"], cut]
        g[0] += 1
        g[1] += timely and not stale
        g[2] += not timely
        g[3] += timely and stale
        g[4] += r["attempts"] > 2 + (r["fail"] == 1)      # extra physical read beyond the clean run
        g[5] += r["refused"] > 0
        assert r["again_noop"]
    print("durability omit request fail cut | runs, timely+clean, not timely, timely but stale"
          " old effect after the switch, runs with an extra physical read, runs with a refused read")
    for k in sorted(groups, key=str):
        print(*k, "|", *groups[k])
    clean = {(r["durability"], r["omit"], r["request"], r["fail"]): classify(r) == (True, False)
             for r in rows if r["cut"] is None}
    for d in ("sync", "async", "exit"):
        crash = [r for r in rows if r["durability"] == d and r["cut"] is not None]
        base = [r for r in crash if clean[d, r["omit"], r["request"], r["fail"]]]
        bad = [r for r in base if classify(r) != (True, False)]
        print(d, "exits whose clean run is timely", len(base), "crash-induced misses", len(bad),
              "by (omit, request, fail, cut):",
              sorted({(r["omit"], r["request"], r["fail"], f"{r['cut'][0]}:{r['cut'][1]}") for r in bad}))
        c = [classify(r) for r in crash]
        print(d, "abrupt exits", len(crash), "not timely", sum(not t for t, _ in c),
              "stale after switch", sum(t and s for t, s in c),
              "duplicate effects", sum(r["dups"] for r in crash))


if __name__ == "__main__":
    main(sys.argv[1])
