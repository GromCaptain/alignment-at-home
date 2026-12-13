# SPDX-License-Identifier: Apache-2.0
"""Derive the matrix from precedence constraints and check replay.py's text table."""

from itertools import permutations
import sys


def orders(policy):
    yield "RP"
    # A cancellation has one joint step or two ordered steps.
    cancel = {"joint": "J", "first": "VC"}.get(policy, "CV")
    release = "J" if policy == "joint" else "C"
    for delivery in ("R", "RP"):
        for perm in permutations(delivery + cancel):
            seq = "".join(perm)
            if len(cancel) == 2 and seq.index(cancel[0]) > seq.index(cancel[1]):
                continue
            held = seq.index("R") < seq.index(release)
            if held == ("P" in seq) and (not held or seq.index("R") < seq.index("P")):
                yield seq


def prediction(policy, seq):
    # Compute admission deadlines by position, without simulating SQLite.
    def pos(op):
        return seq.index(op) if op in seq else len(seq)

    release = min(pos("C"), pos("J"))
    withdraw = min(pos("V"), pos("J"))
    deadline = {"retry": len(seq), "live": release}.get(policy, withdraw)
    held = pos("R") < release
    printed = pos("P") < deadline
    a = "R" * held + "C" * (release < len(seq))
    b = "V" * (withdraw < len(seq))
    if printed:
        b = "P" + b if pos("P") < withdraw else b + "P"
    writes = seq if held else seq.replace("R", "-")
    if not printed:
        writes = writes.replace("P", "-")
    exits = 2 * len(seq) + len(a) + len(b)
    return writes, a, b, exits


def main():
    policies = ("retry", "mark", "live", "first", "joint")
    observed = {}
    for line in sys.stdin:
        if line.split() == "policy deliveries writes A B exits".split():
            break
    for line in sys.stdin:
        if "uninterrupted," in line:
            break
        policy, seq, writes, a, b, count = line.split()
        assert (policy, seq) not in observed
        observed[policy, seq] = (writes, a, b, int(count))
    expected = {(p, seq): prediction(p, seq) for p in policies for seq in orders(p)}
    if expected != observed:
        raise SystemExit(f"missing {expected.items() - observed.items()}, "
                         f"extra {observed.items() - expected.items()}")
    print(len(expected), "orders,", sum(x[-1] for x in expected.values()), "exit points")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Assertions required")
    main()
