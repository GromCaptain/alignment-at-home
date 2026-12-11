# SPDX-License-Identifier: Apache-2.0
"""Read replay.py --rows on stdin. Check separations without grouping by log."""
import json
import sys
from itertools import combinations, product


def success(row):
    calls, actions, _, _ = row["base"]
    issued = any(call[0] == "H" for call in calls)
    reached = row["source"] == "H"
    assert row["history"] == [int(issued), int(reached), *actions]
    return (reached and actions == [1, 1]) if issued else actions == [0, 0]


def check(rows, expected):
    good = [r for r in rows if success(r)]
    bad = [r for r in rows if not success(r)]
    fields = "GCEPR"
    differences = [
        {k for k in fields if x["fields"][k] != y["fields"][k]}
        for x, y in product(good, bad) if x["base"] == y["base"]
    ]
    # A sufficient set must hit every difference. Keep inclusion-minimal sets.
    minimal = []
    for n in range(len(fields) + 1):
        for subset in combinations(fields, n):
            if any(set(prev) <= set(subset) for prev in minimal):
                continue
            if all(diff.intersection(subset) for diff in differences):
                minimal.append("".join(subset))
    result = len(rows), len(good), len(differences), minimal
    assert result == expected, result
    print(result)


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Assertions required. Omit -O.")
    data = [json.loads(line) for line in sys.stdin]
    assert len({(tuple(r["case"]), r["clear"]) for r in data}) == len(data) == 960
    clear = [r for r in data if r["clear"]]
    kept = [r for r in data if not r["clear"]]
    check([r for r in clear if "T" not in r["case"][3]], (192, 74, 160, ["E", "R", "CP"]))
    check([r for r in clear if not r["case"][0]], (240, 60, 130, ["R", "GC", "GE"]))
    check(clear, (480, 138, 970, ["R", "GCP", "GEP"]))
    check([r for r in kept if "T" not in r["case"][3]], (192, 74, 0, [""]))
    check(kept, (480, 138, 650, ["R", "GP"]))
