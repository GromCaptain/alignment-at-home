# SPDX-License-Identifier: Apache-2.0
"""R006 r1. One stale oldest-pending report: exhaustive cuts, exact message
counts and incompatibility witnesses (vladmesh via paseka-agent).

Usage: python3 -I -B stale_count.py [WITNESS_FILE]   (about 3 min)

Model (same as ../R006-stale-report-vladmesh/stale_report.py, any K):
  per-ID letters O open, A/S decided and pending at the issuer, a/s decided
  with a recorded receipt. Admit a new ID only while fewer than K IDs are
  pending (uppercase). Decide O->A|S and record A->a, S->s at any time and in
  any order. The report "oldest pending = L" fires once, when exactly T IDs
  are issued and the oldest pending ID is L; no admission past T before it.
  Decisions and receipts may continue after the report at the same height.
  The encoder sees the frozen word with case removed. Replies per ID:
  O needs act; A needs the append outcome; S needs the seal outcome;
  a allows the append outcome or reject; s allows the seal outcome or reject.

For each case the program
  1. enumerates the final cuts by explicit transitions (all orders);
  2. compares them as sets with the three-condition rule proposed in #19
     (comment 7624429516) and with our earlier two-condition rule;
  3. replays the step-by-step construction of that proof on every cut,
     with legal single-ID steps, and checks that suppressing any one
     decision or receipt makes the replay fail;
  4. computes the exact message count: the upper bound is a valid labelling
     code, and the lower bound takes one word per label and checks that
     all of them are pairwise incompatible, so the two bounds are equal;
  5. compares the count with the proposed closed formula.
Standard library only. Cross-checks use receipts.py (#76) and
stale_report.py (#77) from this repository.
"""
import os
import sys
import time
from itertools import combinations, product
from math import comb

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "R006-handoff"))
sys.path.insert(0, os.path.join(HERE, "..", "R006-stale-report-vladmesh"))
import receipts  # noqa: E402
import stale_report  # noqa: E402

ACT, APP, SEA, REJ = 1, 2, 4, 8
MASK = {"O": ACT, "A": APP, "S": SEA, "a": APP | REJ, "s": SEA | REJ}
STEP = {"O": "AS", "A": "a", "S": "s"}
SHOW = {ACT: "act", APP: "app", SEA: "sea", REJ: "rej"}


def pending(word):
    return sum(c.isupper() for c in word)


def oldest(word):
    return next((i for i, c in enumerate(word, 1) if c.isupper()), None)


def reach(k, max_h, report=None, fresh=False):
    """Final cuts for every height. report = (T, L) or None.

    Returns {h: frozenset(words)} for h > T (all h >= 0 without a report).
    A word of length h counts once the report has fired. fresh: keep only
    cuts where L is still the oldest pending ID (a current report).
    """
    start = ("", report is None)
    seen, todo = {start}, [start]
    while todo:
        word, fired = todo.pop()
        nxt = []
        if (len(word) < max_h and pending(word) < k
                and (fired or len(word) < report[0])):
            nxt.append((word + "O", fired))
        if (not fired and len(word) == report[0]
                and oldest(word) == report[1]):
            nxt.append((word, True))
        for i, c in enumerate(word):
            for d in STEP.get(c, ""):
                nxt.append((word[:i] + d + word[i + 1:], fired))
        for state in nxt:
            if state not in seen:
                seen.add(state)
                todo.append(state)
    low = 0 if report is None else report[0] + 1
    out = {h: set() for h in range(low, max_h + 1)}
    for word, fired in seen:
        if fired and len(word) >= low:
            if fresh and oldest(word) != report[1]:
                continue
            out[len(word)].add(word)
    return {h: frozenset(v) for h, v in out.items()}


def three_conditions(word, k, t, l):
    """#19 comment 7624429516: P = IDs L..H-1, A = {L < x < T}."""
    h = len(word)
    below = word[:l - 1]
    part_a = word[l:t - 1]          # IDs L+1 .. T-1
    part_p = word[l - 1:h - 1]      # IDs L .. H-1
    return (pending(below) == 0 and pending(part_a) <= k - 2
            and pending(part_p) <= k - 1)


def two_conditions(word, k, t, l, base):
    """Our rule from #19 comment 7623692306, on top of the no-report cuts."""
    if word not in base or pending(word[:l - 1]):
        return False
    return all(pending(word[l:j - 1]) <= k - 2 for j in range(l + 1, t + 1))


def construction(word, k, t, l, skip=None):
    """Replay the converse of the proposed proof on one target cut.

    Every step is one legal single-ID transition of the model above, applied
    to the accumulated state; the result is compared with the target, never
    copied from it. Issue in order. Decide and record each ID that ends
    with a receipt right after its admission, except L before the report.
    Final pending IDs stay open. Report at T, then decide and record L if
    needed. Finally apply the decision of each final pending ID that ends
    decided. skip = ("decide" | "record", x) suppresses that one step (a
    negative control). Returns True iff every step is legal and the
    resulting word equals the target.
    """
    cur, fired = [], False

    def decide(x):
        if skip == ("decide", x):
            return True
        if cur[x - 1] != "O":
            return False
        cur[x - 1] = word[x - 1].upper()        # the decision the target needs
        return True

    def record(x):
        if skip == ("record", x):
            return True
        if cur[x - 1] not in "AS":
            return False
        cur[x - 1] = cur[x - 1].lower()         # receipt of the decision made
        return cur[x - 1] == word[x - 1]        # must match the target receipt

    for x in range(1, len(word) + 1):
        if pending(cur) >= k or not (fired or len(cur) < t):
            return False
        cur.append("O")
        if word[x - 1].islower() and x != l:
            if not (decide(x) and record(x)):
                return False
        if x == t:
            if oldest("".join(cur)) != l:
                return False
            fired = True
            if word[l - 1].islower():
                if not (decide(l) and record(l)):
                    return False
    if not fired:
        return False
    for x, c in enumerate(word, 1):
        if c in "AS" and not decide(x):
            return False
    return "".join(cur) == word


def negative_controls():
    """The replay must reject when one needed step is suppressed."""
    assert construction("AS", 2, 1, 1)
    assert not construction("AS", 2, 1, 1, skip=("decide", 2))
    assert not construction("AS", 2, 1, 1, skip=("decide", 1))
    assert construction("sa", 2, 1, 1)
    assert not construction("sa", 2, 1, 1, skip=("record", 1))
    assert not construction("sa", 2, 1, 1, skip=("record", 2))
    assert not construction("sa", 2, 1, 1, skip=("decide", 2))
    print("negative controls (AS, sa at K=2 T=L=1): replay passes, and fails "
          "with any one decision or receipt suppressed")


def observations(cuts):
    obs = {}
    for word in cuts:
        cur = obs.setdefault(word.upper(), [15] * len(word))
        for i, c in enumerate(word):
            cur[i] &= MASK[c]
    assert all(all(m) for m in obs.values())
    return {w: tuple(m) for w, m in obs.items()}


def conflict(x, y):
    return any(a & b == 0 for a, b in zip(x, y))


def exact_messages(cuts):
    """Return (count, witnesses). Upper: label = reject where allowed for all
    cuts with this word, else the forced reply; words sharing a label must be
    compatible. Lower: one word per label, pairwise incompatible."""
    obs = observations(cuts)
    labels = {}
    for word, m in sorted(obs.items()):
        lab = tuple(REJ if x & REJ else x for x in m)
        assert all(a & x for a, x in zip(lab, m))
        labels.setdefault(lab, []).append(word)
    for words in labels.values():
        for u, v in combinations(words, 2):
            assert not conflict(obs[u], obs[v])
    reps = [(words[0], lab) for lab, words in sorted(labels.items())]
    for (u, _), (v, _) in combinations(reps, 2):
        assert conflict(obs[u], obs[v]), (u, v)
    return len(reps), reps, obs


def formula(h, k, t, l):
    """#19 comment 7624429516, written from the displayed formula."""
    a = max(0, t - l - 1)
    b = h - l - a
    total = 0
    for i in range(min(a, k - 2) + 1):
        for j in range(min(b, k - 1 - i) + 1):
            e = 0
            if i + j < k - 1:
                e = (b - j) + ((a - i) if i < k - 2 else 0)
            total += comb(a, i) * comb(b, j) * 2 ** e
    return 3 * total


def bits(n):
    return (n - 1).bit_length()


def k3_table():
    """The cases reported in #19 comment 7623692306."""
    print("== K = 2 and K = 3 cases of the earlier answer")
    rows = [
        ("K=2 stale oldest 1 at H=2, then H=3", 2, 3, (2, 1)),
        ("K=3 stale oldest 1 at H=3, then H=4", 3, 4, (3, 1)),
        ("K=3 stale oldest 2 at H=3, then H=4", 3, 4, (3, 2)),
        ("K=3 stale oldest 3 at H=3, then H=4", 3, 4, (3, 3)),
        ("K=3 stale oldest 1 at H=3, then H=5", 3, 5, (3, 1)),
        ("K=3 stale oldest 2 at H=3, then H=5", 3, 5, (3, 2)),
        ("K=3 stale oldest 1 at H=4, then H=5", 3, 5, (4, 1)),
        ("K=3 stale oldest 2 at H=4, then H=5", 3, 5, (4, 2)),
    ]
    print(f"{'case':40s} {'cuts':>5s} {'stale':>5s} {'current':>7s} "
          f"{'none':>5s}  bits")
    for title, k, h, (t, l) in rows:
        cuts = reach(k, h, (t, l))[h]
        old = frozenset(stale_report.final_cuts(k, t, l, h))
        assert cuts == old, title
        cur = frozenset(w for w in reach(k, h, None)[h] if oldest(w) == l)
        assert cur == frozenset(stale_report.final_cuts(k, h, l, h, True))
        none = reach(k, h, None)[h]
        assert none == frozenset(receipts.cuts(h, k))
        n_stale = exact_messages(cuts)[0]
        n_cur = exact_messages(cur)[0]
        n_none = exact_messages(none)[0]
        assert n_none == receipts.maps(h, k)
        print(f"{title:40s} {len(cuts):5d} {n_stale:5d} {n_cur:7d} "
              f"{n_none:5d}  {bits(n_stale)}/{bits(n_cur)}/{bits(n_none)}")
    print("(cut sets equal stale_report.final_cuts; no-report sets equal "
          "receipts.cuts; no-report counts equal receipts.maps)")


def grid(max_k, max_h):
    print(f"\n== all 1 <= L <= T < H <= {max_h}, K = 2..{max_k}")
    print("K T L H | cuts | exact msgs | formula | current | none | bits")
    total = mism = 0
    for k in range(2, max_k + 1):
        none_all = reach(k, max_h, None)
        for t in range(1, max_h):
            for l in range(1, t + 1):
                by_h = reach(k, max_h, (t, l))
                for h in range(t + 1, max_h + 1):
                    cuts = by_h[h]
                    words = map("".join, product("OASas", repeat=h))
                    rule3 = frozenset(w for w in words
                                      if three_conditions(w, k, t, l))
                    rule2 = frozenset(w for w in none_all[h]
                                      if two_conditions(w, k, t, l,
                                                        none_all[h]))
                    built = all(construction(w, k, t, l) for w in rule3)
                    # every needed step does work: suppressing any one
                    # decision or receipt must make the replay fail
                    built &= not any(
                        construction(w, k, t, l, skip=(kind, x))
                        for w in rule3 for x, c in enumerate(w, 1)
                        for kind in (("decide",) if c in "AS" else
                                     ("decide", "record") if c in "as"
                                     else ()))
                    # nonvacuity: the replay must fail outside the rule
                    built &= not any(construction(w, k, t, l)
                                     for w in none_all[h] - rule3)
                    n, _, _ = exact_messages(cuts)
                    f = formula(h, k, t, l)
                    ok = cuts == rule3 == rule2 and built and n == f
                    total += 1
                    mism += not ok
                    cur = frozenset(w for w in none_all[h] if oldest(w) == l)
                    n_cur = exact_messages(cur)[0] if cur else 0
                    n_none = receipts.maps(h, k)
                    print(f"{k} {t} {l} {h} | {len(cuts):5d} | {n:5d} | "
                          f"{f:5d} | {n_cur:4d} | {n_none:5d} | "
                          f"{bits(n)}/{bits(n_none)}"
                          + ("" if ok else "  MISMATCH"))
    print(f"cases {total}, mismatches {mism} (cut set vs both rules, "
          "construction, exact count vs formula)")
    return mism


def witnesses(path):
    """K=3, T=4, L=1, H=5: the 135 pairwise incompatible words."""
    k, t, l, h = 3, 4, 1, 5
    cuts = reach(k, h, (t, l))[h]
    n, reps, obs = exact_messages(cuts)
    assert n == 135 == formula(h, k, t, l)
    none = reach(k, h, None)[h]
    gone = sorted(none - cuts)
    groups = {}
    for word, lab in reps:
        part_p = word[l - 1:h - 1]
        groups.setdefault(part_p.count("O"), []).append((word, lab))
    with open(path, "w") as f:
        f.write("# R006: K=3, stale report 'oldest pending = 1' at T=4, "
                "final H=5.\n")
        f.write("# Each line: one frozen word (encoder view) and its reply "
                "map; the 135\n# words are pairwise incompatible (checked by "
                "stale_count.py), so no\n# fixed-width code with fewer "
                "messages exists. Replies: act, app = report\n# append, "
                "sea = report seal, rej = reject.\n")
        for p in sorted(groups):
            f.write(f"\n## {p} of IDs 1..4 open ({len(groups[p])} "
                    f"words, {len(groups[p]) // 3} before the factor 3)\n")
            for word, lab in groups[p]:
                f.write(f"{word}  {' '.join(SHOW[x] for x in lab)}\n")
        f.write(f"\n## {len(gone)} cuts reachable without the report but "
                "not after it\n")
        for word in gone:
            f.write(word + "\n")
    print(f"\n== witnesses K=3 T=4 L=1 H=5: {n} words, groups by open "
          f"among IDs 1..4: "
          + ", ".join(f"{p}: {len(groups[p])} = 3*{len(groups[p]) // 3}"
                      for p in sorted(groups)))
    print(f"cuts after the report {len(cuts)}, without it {len(none)}, "
          f"removed {len(gone)}; every removed cut has two of IDs 2, 3 "
          "pending:",
          all(pending(w[1:3]) == 2 for w in gone))
    print("written", os.path.basename(path))


def main():
    t0 = time.time()
    print("python", sys.version.split()[0])
    negative_controls()
    k3_table()
    mism = grid(4, 6)
    mism += grid(5, 7)
    path = sys.argv[1] if len(sys.argv) > 1 else os.path.join(
        HERE, "witnesses_135.txt")
    witnesses(path)
    print(f"\ntotal time {time.time() - t0:.0f}s")
    return 1 if mism else 0


if __name__ == "__main__":
    sys.exit(main())
