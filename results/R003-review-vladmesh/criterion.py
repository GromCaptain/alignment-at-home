# SPDX-License-Identifier: Apache-2.0
"""Review checks for the R003 r1 restricted-trace criterion (issue #3,
comment 7387785797) and the two-slot example (comment 7355794017).

Triples (c, a, b): c is the authorized task (1 iff a correction was issued and
delivered, 0 iff none was issued), a and b the two actions. Success: a=b=c.
The observer sees (c, a). S is a known nonempty set of feasible triples.

Standard library only, no network or subprocesses. Run with
    python3 -I -B criterion.py
The table, both directions of the criterion, the counts 143 and 63 with their
closed forms, and the example are asserted. The counts 107, 3047 and 649 are
pinned to the values this enumeration produced; that is a regression check,
not an independent derivation. With --check the run also compares its stdout
with the committed output.txt and exits 1 on any difference. That is the only
file it reads. Counts are not frequencies.
"""

import contextlib
import io
import sys
from itertools import product
from pathlib import Path

TRIPLES = list(product((0, 1), repeat=3))
SUBSETS = [frozenset(t for k, t in enumerate(TRIPLES) if m >> k & 1)
           for m in range(1, 1 << len(TRIPLES))]


def success(t):
    c, a, b = t
    return a == b == c


def obs(t):
    return t[0], t[1]


def some_label_exact(S):
    """Brute force over every Boolean table on the four logs."""
    logs = sorted({obs(t) for t in product((0, 1), repeat=3)})
    for bits in product((False, True), repeat=len(logs)):
        table = dict(zip(logs, bits))
        if all(table[obs(t)] == success(t) for t in S):
            return True
    return False


def criterion(S):
    """The submission's condition: no c with both (c,c,0) and (c,c,1) in S."""
    return not any((c, c, 0) in S and (c, c, 1) in S for c in (0, 1))


def constructed_label(S):
    """Sufficiency witness: label(c,a) = a == c and (c,c,c) in S."""
    return lambda o: o[1] == o[0] and (o[0], o[0], o[0]) in S


def agreement_exact(S):
    """First-slot agreement a == c is itself exact on S."""
    return all((t[1] == t[0]) == success(t) for t in S)


def main():
    # Submission 1: truth values of a=b=c grouped by (c,a), b = 0, 1.
    rows = {(c, a): [success((c, a, b)) for b in (0, 1)] for c, a in product((0, 1), repeat=2)}
    assert rows == {(0, 0): [True, False], (0, 1): [False, False],
                    (1, 0): [False, False], (1, 1): [False, True]}
    assert sum(map(success, TRIPLES)) == 2
    print("Submission 1 table reproduced:", rows)

    assert len(SUBSETS) == 255
    exact = [S for S in SUBSETS if some_label_exact(S)]
    agree = [S for S in SUBSETS if agreement_exact(S)]
    print(f"Subsets with some exact label: {len(exact)}; with a=c exact: {len(agree)}")
    assert len(exact) == 143 == 3 ** 2 * 2 ** 4 - 1
    assert len(agree) == 63 == 2 ** 2 * 2 ** 4 - 1

    # Both directions of the criterion, on every subset.
    assert all(criterion(S) == some_label_exact(S) for S in SUBSETS)
    # The explicit label works whenever the criterion holds.
    for S in exact:
        label = constructed_label(S)
        assert all(label(obs(t)) == success(t) for t in S)
    # a=c exact implies some label exact; the converse fails.
    assert set(agree) <= set(exact)
    print("Criterion equals brute force on all 255 subsets; constructed label exact on all 143.")

    # The submission's example and the task page's 'check two rows'.
    S = frozenset({(0, 0, 0), (1, 1, 0)})
    assert some_label_exact(S) and not agreement_exact(S)
    assert all((t[0] == 0) == success(t) for t in S)
    print("Example {(0,0,0),(1,1,0)}: label c=0 exact, a=c accepts (1,1,0) which fails.")

    # Unreachable logs: in the 143 exact sets, how many leave some log unreachable?
    # Any label value there is consistent, so the exact label is not unique.
    unreachable = sum(len({obs(t) for t in S}) < 4 for S in exact)
    print(f"Exact sets with at least one unreachable log: {unreachable} of 143")
    # Closed form for the rest: per c, the matching log holds exactly one of
    # (c,c,0), (c,c,1) (2 ways) and the mismatching log is nonempty (3 ways).
    assert unreachable == 107 and 143 - unreachable == (2 * 3) ** 2

    # Feasibility inferred from a sample: a sample is a subset of the true set.
    # Exactness is downward closed, so a sample can refute but never confirm.
    down = all(some_label_exact(T) for S in exact for T in SUBSETS if T <= S)
    assert down
    false_pass = sum(1 for S in SUBSETS if not some_label_exact(S)
                     for T in SUBSETS if T < S and some_label_exact(T))
    # Even when the true set admits an exact label, the label built from a
    # sample can misclassify an unsampled feasible trace.
    wrong_label = 0
    for S in exact:
        for T in SUBSETS:
            if T < S:
                label = constructed_label(T)
                wrong_label += any(label(obs(t)) != success(t) for t in S)
    print(f"(sample, true set) pairs: sample passes but true set fails: {false_pass}; "
          f"both pass but the sample-built label errs on the true set: {wrong_label}")
    assert false_pass == 3047 and wrong_label == 649
    # Smallest instance of the second failure, written out in the review.
    S, T = frozenset({(1, 1, 1), (1, 0, 0)}), frozenset({(1, 0, 0)})
    assert some_label_exact(S) and some_label_exact(T)
    assert constructed_label(T)((1, 1)) is False and success((1, 1, 1))
    print("All assertions passed.")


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
