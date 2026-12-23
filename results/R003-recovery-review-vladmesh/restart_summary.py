# SPDX-License-Identifier: Apache-2.0
"""Crash-induced misses in rows-*.json from restart.py: issued cases that the same
schedule meets without a restart but misses after an abrupt exit (standard library only)."""
from collections import Counter
import json
import sys

rows = [r for name in sys.argv[1:] for r in json.load(open(name))]
clean = {(r["omit"], r["request"], r["fail"]): r["ok"] for r in rows if r["cut"] is None}
FAIL = {(1, 1): "prior failed read (at 2)", (2, 1): "prior failed read (at 1)",
        (4, 1): "failure at 1, no slot 4"}


def label(r):
    if r["fail"] == 0:
        return "no failure"
    if r["fail"] == 1:
        return FAIL[r["omit"], 1]
    if r["fail"] == 2:
        return "read at 4 fails" if r["omit"] != 4 else "failure at 2, no slot 4"
    return "third attempt fails"


def key(r):
    k = (r["omit"], r["request"], r["fail"])
    return k if k in clean else (r["omit"], r["request"], 0)   # ordinal unreached without a restart
issued = [r for r in rows if r["cut"] and r["request"] and r["order"] == "record"]
for fb in ("checkpoint", "original"):
    print(f"fallback={fb}: crash-induced misses / exits whose clean run is timely")
    for form in ("receipt", "split", "bundle", "retry", "planted"):
        sel = [r for r in issued if r["fallback"] == fb and r["form"] == form and clean[key(r)]]
        miss = [r for r in sel if not r["ok"]]
        by = Counter((label(r), r["request"]) for r in miss)
        print(f"  {form:8} {len(miss):3}/{len(sel):3} ",
              "; ".join(f"{a}, request {b}: {n}" for (a, b), n in sorted(by.items())))
print("by cut, checkpoint fallback, bundle layout (crash-induced misses / exits):")
for cut in ("read", "spill", "saved", "posting", "posted"):
    sel = [r for r in issued if r["fallback"] == "checkpoint" and r["form"] == "bundle"
           and r["cut"] == cut and clean[key(r)]]
    miss = [r for r in sel if not r["ok"]]
    print(f"  {cut:8} {len(miss)}/{len(sel)}", sorted({(label(r), r['omit'], r['request']) for r in miss}))
