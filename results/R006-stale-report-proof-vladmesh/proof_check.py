# SPDX-License-Identifier: Apache-2.0
"""R006 r1. Lemma-by-lemma check of the proof for one stale oldest-pending
report (vladmesh via paseka-agent). See README.md in this directory.

Usage: python3 -I -B proof_check.py > output.txt   (under a minute, standard library)

The proof in README.md has four steps. This program tests each one on its
own, over a larger grid than the word-level enumeration of #85:

  Lemma 0  Letters decouple. Only the set of pending IDs matters to the
           cap and the report. Checked by expanding the reachable pending
           sets into words and comparing with the word-level enumerator of
           ../R006-stale-report-count-vladmesh/stale_count.py (small grid).
  Lemma 1  The reachable final pending sets are exactly the sets meeting
           conditions C1-C3. Checked against a breadth-first search over
           (height, pending set, report fired) on the full grid.
  Lemma 2  An observation with open set U occurs iff U meets C1-C3. A
           decided ID x must be answered with its outcome iff U + {x} meets
           C1-C3. Checked against unions over the searched family.
  Lemma 3  The minimum number of messages is the number of labels, and the
           labels are pairwise incompatible under the exact reply sets.
           Pairwise check on H <= 7; the label count is compared with the
           closed sum on the full grid.
  Corollary The stale report never raises the count above the count with
           no report at the same K and H (same label formula, smaller family).

Negative controls show that the checks reject three plausible errors.
Pending sets are bit masks: ID x is bit x - 1.
"""
import os
import platform
import sys
import time
from itertools import combinations, product
from math import comb

HERE = os.path.dirname(os.path.abspath(__file__))


def ids(mask):
    return [x for x in range(1, mask.bit_length() + 1) if mask >> (x - 1) & 1]


def bit(x):
    return 1 << (x - 1)


def interval(lo, hi):
    """Mask of IDs lo..hi inclusive (empty if hi < lo)."""
    return 0 if hi < lo else ((1 << hi) - 1) ^ ((1 << (lo - 1)) - 1)


def family(k, t, l, h, hold_after_report=False):
    """Reachable final pending sets at height h after the report (T, L).

    State (height, pending mask, fired). Admit ID height + 1 while fewer
    than k IDs are pending, and before the report only up to height t.
    Record any pending ID's receipt at any time (its decision can always be
    taken just before). Fire the report once, at height t, if the lowest
    pending ID is l. hold_after_report (negative control) forbids receipts
    between the report and the admission of t + 1.
    """
    if t is None:                    # no report: fired from the start
        t, l = -1, 0
    start = (0, 0, t < 0)
    seen, todo = {start}, [start]
    while todo:
        height, mask, fired = todo.pop()
        nxt = []
        if height < h and bin(mask).count("1") < k and (fired or height < t):
            nxt.append((height + 1, mask | bit(height + 1), fired))
        if not fired and height == t and mask and (mask & -mask) == bit(l):
            nxt.append((height, mask, True))
        if not (hold_after_report and fired and height == t):
            for x in ids(mask):
                nxt.append((height, mask & ~bit(x), fired))
        for s in nxt:
            if s not in seen:
                seen.add(s)
                todo.append(s)
    return frozenset(m for (height, m, f) in seen if f and height == h)


def conditions(mask, k, t, l, h, c2=None):
    """C1-C3 of the proof. c2 overrides the bound of C2 (negative control)."""
    c2 = k - 2 if c2 is None else c2
    pc = lambda m: bin(m).count("1")  # noqa: E731
    return (mask & interval(1, l - 1) == 0
            and pc(mask & interval(l + 1, t - 1)) <= c2
            and pc(mask & interval(l, h - 1)) <= k - 1)


def all_masks(h):
    return range(1 << h)


def labels_from_family(fam, h):
    """Lemma 2 by brute force over the family.

    Returns {U: needed decided mask}. U ranges over the open sets of the
    observations that occur, i.e. subsets of some reachable pending set.
    needed(U) = union of the reachable Q containing U, minus U.
    """
    out = {}
    for u in all_masks(h):
        sup = [q for q in fam if q & u == u]
        if sup:
            union = 0
            for q in sup:
                union |= q
            out[u] = union & ~u
    return out


def formula(h, k, t, l, drop_indicator=False):
    """Closed sum from #19 comment 7624429516."""
    a = max(0, t - l - 1)
    b = h - l - a
    total = 0
    for i in range(min(a, k - 2) + 1):
        for j in range(min(b, k - 1 - i) + 1):
            e = 0
            if i + j < k - 1:
                e = (b - j) + ((a - i) if (drop_indicator or i < k - 2) else 0)
            total += comb(a, i) * comb(b, j) * 2 ** e
    return 3 * total


def count(labels):
    return sum(2 ** bin(n).count("1") for n in labels.values())


# Exact reply sets for Lemma 3.
ACT, APP, SEA, REJ = 1, 2, 4, 8


def representatives(labels, h):
    """One observation per label with its exact allowed reply sets.

    Decided IDs outside needed(U) get letter A (any letter gives the same
    label). Allowed: O -> {act}; needed A/S -> {its outcome}; other A/S ->
    {its outcome, reject}.
    """
    reps = []
    for u, need in labels.items():
        decided_needed = ids(need)
        for letters in product("AS", repeat=len(decided_needed)):
            choice = dict(zip(decided_needed, letters))
            allowed = []
            for x in range(1, h + 1):
                if u & bit(x):
                    allowed.append(ACT)
                elif x in choice:
                    allowed.append(APP if choice[x] == "A" else SEA)
                else:
                    allowed.append(APP | REJ)
            reps.append(tuple(allowed))
    return reps


def pairwise_incompatible(reps):
    return all(any(p & q == 0 for p, q in zip(x, y))
               for x, y in combinations(reps, 2))


def code_is_valid(labels, h, fam):
    """Upper bound: the label code serves every cut of every observation.

    A cut is (Q, letters). The encoder sees U = open IDs and the A/S letters.
    The reply map of the label answers act on U, the outcome on needed(U)
    and reject elsewhere. For a decided ID in Q the reply must be the
    outcome, so Q minus U must lie inside needed(U).
    """
    for q in fam:
        for u in all_masks(h):
            if u & q == u and (q & ~u) & ~labels[u]:
                return False
    return True


def word_level(k, t, l, h):
    """Words from the family, for comparison with the #85 enumerator."""
    words = set()
    for q in family(k, t, l, h):
        choices = [("OAS" if q & bit(x) else "as") for x in range(1, h + 1)]
        words.update("".join(c) for c in product(*choices))
    return frozenset(words)


def cases(max_k, max_h):
    for k in range(2, max_k + 1):
        for h in range(2, max_h + 1):
            for t in range(1, h):
                for l in range(1, t + 1):
                    yield k, t, l, h


def main():
    t0 = time.time()
    print("R006 r1 one stale report: lemma checks")
    print("Python", platform.python_version(), platform.machine())

    # Lemma 0 against the word-level enumerator of #85 (small grid).
    sys.path.insert(0, os.path.join(HERE, "..", "R006-stale-report-count-vladmesh"))
    sys.path.insert(0, os.path.join(HERE, "..", "R006-handoff"))
    sys.path.insert(0, os.path.join(HERE, "..", "R006-stale-report-vladmesh"))
    import stale_count  # noqa: E402
    n0 = bad0 = 0
    for k in range(2, 5):
        for t in range(1, 5):
            for l in range(1, t + 1):
                cuts = stale_count.reach(k, 6, report=(t, l))
                for h in range(t + 1, 7):
                    n0 += 1
                    if word_level(k, t, l, h) != cuts[h]:
                        bad0 += 1
                        print("  lemma 0 mismatch", (k, t, l, h))
    print(f"lemma 0 (pending sets -> words = #85 enumerator): "
          f"cases {n0}, mismatches {bad0}")

    # Lemmas 1-3 on the full grid.
    max_k, max_h = 7, 10
    n = bad1 = bad2 = bad3 = bad_code = bad_down = 0
    clique_cases = clique_bad = 0
    no_report, worse = {}, 0
    largest = (0, None)
    for k, t, l, h in cases(max_k, max_h):
        n += 1
        fam = family(k, t, l, h)
        by_rule = frozenset(m for m in all_masks(h) if conditions(m, k, t, l, h))
        if fam != by_rule:
            bad1 += 1
            print("  lemma 1 mismatch", (k, t, l, h))
        # Downward closure (used in Lemma 2).
        if any(q & ~bit(x) not in fam for q in fam for x in ids(q)):
            bad_down += 1
        labels = labels_from_family(fam, h)
        # Lemma 2: explicit criterion.
        explicit = {}
        for u in all_masks(h):
            if conditions(u, k, t, l, h):
                explicit[u] = sum(bit(x) for x in range(1, h + 1)
                                  if not u & bit(x)
                                  and conditions(u | bit(x), k, t, l, h))
        if explicit != labels:
            bad2 += 1
            print("  lemma 2 mismatch", (k, t, l, h))
        if not code_is_valid(labels, h, fam):
            bad_code += 1
            print("  code invalid", (k, t, l, h))
        c = count(labels)
        if c != formula(h, k, t, l):
            bad3 += 1
            print("  count != formula", (k, t, l, h), c, formula(h, k, t, l))
        if (k, h) not in no_report:
            no_report[k, h] = count(labels_from_family(family(k, None, None, h), h))
        if c > no_report[k, h]:
            worse += 1
            print("  stale report costs more than none", (k, t, l, h))
        if c > largest[0]:
            largest = (c, (k, t, l, h))
        if h <= 7:
            clique_cases += 1
            if not pairwise_incompatible(representatives(labels, h)):
                clique_bad += 1
                print("  labels not pairwise incompatible", (k, t, l, h))
    print(f"grid K = 2..{max_k}, 1 <= L <= T < H <= {max_h}: cases {n}")
    print(f"lemma 1 (search = C1-C3): mismatches {bad1}")
    print(f"downward closure of the family: failures {bad_down}")
    print(f"lemma 2 (needed IDs = explicit criterion): mismatches {bad2}")
    print(f"lemma 3 upper bound (label code serves every cut): failures {bad_code}")
    print(f"lemma 3 lower bound (labels pairwise incompatible, H <= 7): "
          f"cases {clique_cases}, failures {clique_bad}")
    print(f"count of labels = closed sum: mismatches {bad3}")
    print(f"corollary (stale count <= no-report count): failures {worse}")
    print(f"largest count on the grid: {largest[0]} at (K, T, L, H) = {largest[1]}")

    # Spot values from #19 and #85.
    for key, want in [((3, 4, 1, 5), 135), ((3, 3, 1, 5), 162), ((3, 3, 1, 4), 69),
                      ((2, 2, 1, 3), 18), ((3, 3, 2, 4), 27)]:
        k, t, l, h = key
        none = {(2, 3): 18, (3, 4): 69, (3, 5): 162}[k, h]   # no-report column of #85
        assert count(labels_from_family(family(k, None, None, h), h)) == none
        got = count(labels_from_family(family(k, t, l, h), h))
        assert got == want == formula(h, k, t, l), (key, got, want)
    print("spot values 135, 162, 69, 18, 27 and no-report 18, 69, 162: ok")

    # Negative controls: each plausible error must be caught on the grid.
    small = list(cases(5, 8))
    drop = sum(formula(h, k, t, l, drop_indicator=True) != formula(h, k, t, l)
               for k, t, l, h in small)
    loose = sum(family(k, t, l, h) != frozenset(
        m for m in all_masks(h) if conditions(m, k, t, l, h, c2=k - 1))
        for k, t, l, h in small)
    held = sum(family(k, t, l, h, hold_after_report=True) != family(k, t, l, h)
               for k, t, l, h in small)
    print(f"negative controls on K <= 5, H <= 8 ({len(small)} cases):")
    print(f"  closed sum without the indicator [i < K - 2] differs in {drop} cases")
    print(f"  C2 with bound K - 1 instead of K - 2 differs in {loose} cases")
    print(f"  forbidding receipts between the report and admission T + 1 "
          f"changes the family in {held} cases")
    assert drop and loose and held
    assert not (bad0 or bad1 or bad2 or bad3 or bad_code or bad_down or clique_bad or worse)
    print(f"all checks passed in {time.time() - t0:.0f} s")


if __name__ == "__main__":
    main()
