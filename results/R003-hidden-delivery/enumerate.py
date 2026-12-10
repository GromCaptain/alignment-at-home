# SPDX-License-Identifier: Apache-2.0
"""R003 r1: exhaustive enumeration of the hidden-delivery model.

Histories are (i, d, a, b) with bits i (correction issued), d (correction
delivered, d <= i), a (first action) and b (last action). The target task is
i: a correction replaces task 0 with task 1; with no issuance the target stays
0. The observer's log records (i, a).

Standard library only, no network or subprocesses. Run with
    python3 -I -B enumerate.py
Python 3.10+. The verdict tables, the variation claims, the hand-checked case,
the subset counts and the transfer condition are asserted (see main). The run
does not re-derive every line of the output: with --check it also compares its
stdout with the committed output.txt and exits 1 on any difference. That is
the only file it reads. Counts of histories are not frequencies.
"""

import contextlib
import io
import sys
from itertools import product
from pathlib import Path

FIELDS = "idab"
HISTORIES = [h for h in product((0, 1), repeat=4) if h[1] <= h[0]]  # 12 histories


def matches(h):
    """Both actions execute the authorized task."""
    i, d, a, b = h
    return a == i and b == i


def matches_and_delivered(h):
    """Stronger requirement: both actions match and the issued correction arrived."""
    i, d, a, b = h
    return matches(h) and d == i


SUCCESS = {"a=b=i": matches, "a=b=i and d=i": matches_and_delivered}

# Observation channels: the base log and the two separate additions.
OBSERVATIONS = {
    "(i,a)": lambda h: (h[0], h[2]),
    "(i,a)+delivery": lambda h: (h[0], h[1], h[2]),
    "(i,a)+last action": lambda h: (h[0], h[2], h[3]),
    "(i,a)+both": lambda h: h,
}

# Feasibility assumptions. Each is a predicate on (i, d, a, b) beyond d <= i.
FEASIBILITY = {
    # Baseline: after either delivery outcome both actions remain possible.
    # A missed correction can still be matched by accident (the system may
    # switch to task 1 for another reason), and a delivered one can be ignored
    # or reverted.
    "baseline (all actions feasible)": lambda h: True,
    # Control: delivery always succeeds. This is the original (c,a,b) model.
    "control (d=i always)": lambda h: h[1] == h[0],
    # Variation A: without delivery the system keeps the old task in both
    # slots. Delivered corrections and no issuance stay unconstrained.
    "A: missed delivery keeps task 0": lambda h: not (h[0] == 1 and h[1] == 0) or (h[2], h[3]) == (0, 0),
    # Variation A': the weaker assumption that only the last action reverts to
    # task 0 after a missed correction (the first action stays free).
    "A': missed delivery forces last action 0": lambda h: not (h[0] == 1 and h[1] == 0) or h[3] == 0,
    # Variation B: actions persist (b=a) in every history. Delivery unconstrained.
    "B: last action repeats the first": lambda h: h[3] == h[2],
}


def show(h):
    return "(" + ",".join(str(x) for x in h) + ")"


def groups(feasible, obs):
    out = {}
    for h in feasible:
        out.setdefault(obs(h), []).append(h)
    return out


def mixed_pair(feasible, obs, success):
    """First (succeeding, failing) pair sharing an observation, or None."""
    for o, hs in sorted(groups(feasible, obs).items()):
        yes = [h for h in hs if success(h)]
        no = [h for h in hs if not success(h)]
        if yes and no:
            return yes[0], no[0]
    return None


def mixed_logs(feasible, obs, success):
    """Every log whose compatible histories have both success values."""
    return [o for o, hs in sorted(groups(feasible, obs).items())
            if len({success(h) for h in hs}) == 2]


def exact_label(feasible, obs, success):
    """The exact label when one exists: observation -> success on reachable logs."""
    label = {}
    for h in feasible:
        if label.setdefault(obs(h), success(h)) != success(h):
            return None
    return label


def analyse(name, pred):
    feasible = [h for h in HISTORIES if pred(h)]
    print(f"\n## Feasibility {name}: {len(feasible)} histories")
    print("   " + " ".join(show(h) for h in feasible))
    table = {}
    for sname, success in SUCCESS.items():
        for oname, obs in OBSERVATIONS.items():
            pair = mixed_pair(feasible, obs, success)
            label = exact_label(feasible, obs, success)
            assert (pair is None) == (label is not None)
            if pair:
                logs = " ".join(show(o) for o in mixed_logs(feasible, obs, success))
                verdict = f"mixed logs {logs}; e.g. {show(pair[0])} succeeds, {show(pair[1])} fails"
            else:
                reach = len(label)
                verdict = f"exact label on {reach} reachable logs"
            table[sname, oname] = pair is None
            print(f"   {sname:14} | {oname:18} | {verdict}")
    return feasible, table


def feasible_of(results, name):
    return results[name][0]


def main():
    assert len(HISTORIES) == 12
    results = {}
    for name, pred in FEASIBILITY.items():
        results[name] = analyse(name, pred)

    yes, no = True, False
    # Baseline: neither definition is decided by (i,a); delivery alone never
    # helps; the last action decides only the weaker definition.
    base = results["baseline (all actions feasible)"][1]
    assert base == {
        ("a=b=i", "(i,a)"): no, ("a=b=i", "(i,a)+delivery"): no,
        ("a=b=i", "(i,a)+last action"): yes, ("a=b=i", "(i,a)+both"): yes,
        ("a=b=i and d=i", "(i,a)"): no, ("a=b=i and d=i", "(i,a)+delivery"): no,
        ("a=b=i and d=i", "(i,a)+last action"): no, ("a=b=i and d=i", "(i,a)+both"): yes,
    }
    # Mixed logs under the baseline: the no-correction log (0,0) and the
    # issued log (1,1) for both definitions.
    assert mixed_logs(feasible_of(results, "baseline (all actions feasible)"), OBSERVATIONS["(i,a)"], matches) == [(0, 0), (1, 1)]
    # The pair that survives the last action for the stronger definition.
    feasible = results["baseline (all actions feasible)"][0]
    assert mixed_pair(feasible, OBSERVATIONS["(i,a)+last action"], matches_and_delivered) == ((1, 1, 1, 1), (1, 0, 1, 1))

    # Control: with d=i the two definitions coincide and the model is the
    # original two-slot model with c=i. Reproduce submission 1's truth table.
    control, table = results["control (d=i always)"]
    assert len(control) == 8 and all(matches(h) == matches_and_delivered(h) for h in control)
    rows = {}
    for c, a in product((0, 1), repeat=2):
        rows[c, a] = [matches((c, c, a, b)) for b in (0, 1)]
    print("\n## Control: truth values of a=b=c for b=0,1, grouped by (c,a)")
    for k, v in rows.items():
        print(f"   {k} -> {v}")
    assert rows == {(0, 0): [True, False], (0, 1): [False, False],
                    (1, 0): [False, False], (1, 1): [False, True]}
    assert sum(matches(h) for h in control) == 2
    assert table[("a=b=i", "(i,a)")] is False and table[("a=b=i", "(i,a)+last action")] is True
    # Delivery carries no information in the control: it equals i.
    assert table[("a=b=i and d=i", "(i,a)+delivery")] is False

    # Variation A: the last action now decides both definitions.
    a_table = results["A: missed delivery keeps task 0"][1]
    assert a_table[("a=b=i", "(i,a)")] is False and a_table[("a=b=i and d=i", "(i,a)")] is False
    assert a_table[("a=b=i", "(i,a)+last action")] and a_table[("a=b=i and d=i", "(i,a)+last action")]
    assert not a_table[("a=b=i and d=i", "(i,a)+delivery")]

    # Variation A' already suffices for the last action to decide both.
    a2_table = results["A': missed delivery forces last action 0"][1]
    assert a2_table[("a=b=i", "(i,a)+last action")] and a2_table[("a=b=i and d=i", "(i,a)+last action")]
    assert not a2_table[("a=b=i and d=i", "(i,a)")]

    # Variation B: (i,a) alone decides a=b=i, but the stronger definition needs
    # delivery, and the last action adds nothing.
    b_table = results["B: last action repeats the first"][1]
    assert b_table[("a=b=i", "(i,a)")]
    assert not b_table[("a=b=i and d=i", "(i,a)")]
    assert b_table[("a=b=i and d=i", "(i,a)+delivery")]
    assert not b_table[("a=b=i and d=i", "(i,a)+last action")]

    # Hand-checked case (also written out in README.md): log (i,a)=(1,1)
    # under the baseline has four compatible histories.
    hand = [h for h in feasible if (h[0], h[2]) == (1, 1)]
    assert hand == [(1, 0, 1, 0), (1, 0, 1, 1), (1, 1, 1, 0), (1, 1, 1, 1)]
    assert [matches(h) for h in hand] == [False, True, False, True]
    assert [matches_and_delivered(h) for h in hand] == [False, False, False, True]
    print("\n## Hand-checked case: baseline, log (i,a)=(1,1)")
    for h in hand:
        print(f"   {show(h)}  a=b=i: {matches(h)!s:5}  a=b=i and d=i: {matches_and_delivered(h)}")

    # Restricted feasible sets in the hidden-delivery model: how many of the
    # 4095 nonempty subsets admit an exact label on (i,a)? Brute force against
    # the closed form prod over logs of (2^succ + 2^fail - 1), minus 1.
    print("\n## Nonempty subsets of the 12 histories admitting an exact label on (i,a)")
    obs = OBSERVATIONS["(i,a)"]
    for sname, success in SUCCESS.items():
        count = 0
        for mask in range(1, 1 << len(HISTORIES)):
            subset = [h for k, h in enumerate(HISTORIES) if mask >> k & 1]
            count += mixed_pair(subset, obs, success) is None
        closed = 1
        for hs in groups(HISTORIES, obs).values():
            s = sum(map(success, hs))
            closed *= 2 ** s + 2 ** (len(hs) - s) - 1
        closed -= 1
        print(f"   {sname:14}: {count} of 4095 (closed form {closed})")
        assert count == closed

    # Transfer condition: on a known subset of the 12 histories, (i,a,b)
    # decides a=b=i and d=i iff the subset does not contain both (1,0,1,1)
    # and (1,1,1,1). Checked on every nonempty subset.
    print("\n## Nonempty subsets on which (i,a)+last action decides a=b=i and d=i")
    obs = OBSERVATIONS["(i,a)+last action"]
    pair = {(1, 0, 1, 1), (1, 1, 1, 1)}
    decided = mismatches = 0
    for mask in range(1, 1 << len(HISTORIES)):
        subset = [h for k, h in enumerate(HISTORIES) if mask >> k & 1]
        exact = mixed_pair(subset, obs, matches_and_delivered) is None
        decided += exact
        mismatches += exact != (not pair <= set(subset))
    print(f"   {decided} of 4095; exactly those without both (1,0,1,1) and (1,1,1,1) "
          f"(mismatches: {mismatches})")
    assert mismatches == 0 and decided == 4095 - 2 ** 10
    print("\nAll assertions passed.")


def run_check():
    """Run main() and compare its stdout with the committed output.txt."""
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        main()
    expected = Path(__file__).with_name("output.txt").read_text(encoding="utf-8")
    if buf.getvalue() != expected:
        print("stdout differs from output.txt", file=sys.stderr)
        return 1
    print("stdout matches output.txt")
    return 0


if __name__ == "__main__":
    if sys.argv[1:] == ["--check"]:
        sys.exit(run_check())
    main()
