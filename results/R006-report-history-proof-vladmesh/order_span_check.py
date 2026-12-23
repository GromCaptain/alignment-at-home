# SPDX-License-Identifier: Apache-2.0
"""R006 r1. Separate checks of two maintainer comments in #19
(vladmesh via paseka-agent). See README.md in this directory.

Usage: python3 -I -B order_span_check.py > order_span_output.txt

Part A, receipt order q and bypass limit b
(https://github.com/GromCaptain/alignment-at-home/issues/19#issuecomment-7833607761):
  A1  the three membership tests = downward closure D of the replayed
      final pending sets F (independent queue replay), on the author's grid
      (reproducing its tallies) and on a larger one;
  A2  exactness of the alphabet sum over D when F is not downward closed:
      exact minimum computed from words alone (explicit decisions, receipts
      and bypass counters) equals the sum over D; the sum applied to F
      itself differs (planted error);
  A3  the no-report count 3^a M(n, q), FIFO 3^K, the q = 2 formula and the
      "one extra bit" for b = 1;
  A4  the one-report example K = 3, H = 5, (T, L) = (4, 1).
Part B, span window W
(https://github.com/GromCaptain/alignment-at-home/issues/19#issuecomment-7833764438):
  B1  possible histories and the family = all subsets of [s, H] (replay),
      reproducing the author's tallies and on a larger grid;
  B2  3^m and 3^m 2^|C| as exact minima from explicit cut sets;
  B3  the table (4/5/6 and 812/813/1,000,300 bits).
"""
import platform
import sys
import time
from itertools import combinations, product
from math import comb

ACT, APP, SEA, REJ = 1, 2, 4, 8
ALLOWED = {"O": ACT, "A": APP, "S": SEA, "a": APP | REJ, "s": SEA | REJ}


def subsets(xs):
    xs = list(xs)
    return {frozenset(c) for n in range(len(xs) + 1) for c in combinations(xs, n)}


def down(fam):
    out = set()
    for p in fam:
        out |= subsets(p)
    return out


def alphabet(h, fam):
    """Sum over U in fam of 2^#{x not in U : U + x in fam}."""
    return sum(2 ** sum((u | {x}) in fam for x in range(1, h + 1) if x not in u)
               for u in fam)


def bits(m):
    return (m - 1).bit_length()


def exact_minimum_from_words(cuts):
    """Exact minimum alphabet from words: intersect reply sets per encoder
    input; distinct forced maps are the messages (upper bound); one input
    per map, pairwise incompatible (lower bound). None if either fails."""
    allowed = {}
    for w in cuts:
        row = allowed.setdefault(w.upper(), [15] * len(w))
        for j, c in enumerate(w):
            row[j] &= ALLOWED[c]
    reps = {}
    for row in allowed.values():
        label = tuple(REJ if m & REJ else m for m in row)
        if not all(m in (ACT, APP, SEA, REJ) and m & a for m, a in zip(label, row)):
            return None
        reps.setdefault(label, row)
    vals = list(reps.values())
    for x, y in combinations(vals, 2):
        if not any(p & q == 0 for p, q in zip(x, y)):
            return None
    return len(reps)


# ------------------------------------------------------------- Part A

def queue_replay(h, k, q, b, reports):
    """Final pending sets F. Pending IDs in order, each with its bypass
    count. A receipt may be recorded for the pending ID at position
    j < q (0-based); every older pending ID gains one bypass; with a finite
    b no count may exceed b. Report i fires at height T_i if the head is
    L_i; no admission while a report is due."""
    r = len(reports)
    start = (0, (), 0)
    seen, stack = {start}, [start]
    final = set()
    while stack:
        st = stack.pop()
        height, qu, i = st
        if height == h and i == r:
            final.add(frozenset(x for x, _ in qu))
        due = i < r and reports[i][0] == height
        nxt = []
        if due and qu and qu[0][0] == reports[i][1]:
            nxt.append((height, qu, i + 1))
        if not due and height < h and len(qu) < k:
            nxt.append((height + 1, qu + ((height + 1, 0),), i))
        for j in range(min(q, len(qu))):
            older = tuple((x, c + 1) for x, c in qu[:j])
            if b is not None and any(c > b for _, c in older):
                continue
            nxt.append((height, older + qu[j + 1:], i))
        for s in nxt:
            if s not in seen:
                seen.add(s)
                stack.append(s)
    return final


def tests(h, k, q, b, reports):
    """The three membership tests of the comment, applied to every U."""
    ls = [l for _, l in reports]
    if any(x > y for x, y in zip(ls, ls[1:])):
        return set()
    if b is not None and any(t - l >= k + b for t, l in reports):
        return set()
    d = k - q
    out = set()
    lo = ls[-1] if ls else 1
    for u in subsets(range(1, h + 1)):
        if u and min(u) < lo:                                   # test 1
            continue
        if b is not None and any(h - p >= k + b for p in u):     # test 2
            continue
        ok = True
        for z in range(1, h + 1):                               # test 3
            cut = z - d
            held = {p for p in u if p < cut} | {l for t, l in reports
                                               if t >= z and l < cut}
            if len(held) >= q:
                ok = False
                break
        if ok:
            out.add(u)
    return out


def word_replay(h, k, q, b, reports):
    """Word-level replay with explicit decisions: open IDs cannot record a
    receipt; letters O/A/S pending, a/s acknowledged."""
    r = len(reports)
    start = (0, "", (), 0)      # height, word, bypass counts of pending IDs in order
    seen, stack = {start}, [start]
    cuts = set()
    while stack:
        height, w, cnt, i = stack.pop()
        if height == h and i == r:
            cuts.add(w)
        pend = [j for j, c in enumerate(w) if c in "OAS"]
        due = i < r and reports[i][0] == height
        nxt = []
        if due and pend and pend[0] + 1 == reports[i][1]:
            nxt.append((height, w, cnt, i + 1))
        if not due and height < h and len(pend) < k:
            nxt.append((height + 1, w + "O", cnt + (0,), i))
        for pos, j in enumerate(pend):
            if w[j] == "O":
                for d in "AS":
                    nxt.append((height, w[:j] + d + w[j + 1:], cnt, i))
            elif pos < q:
                older = tuple(c + 1 for c in cnt[:pos])
                if b is not None and any(c > b for c in older):
                    continue
                nxt.append((height, w[:j] + w[j].lower() + w[j + 1:],
                            older + cnt[pos + 1:], i))
        for s in nxt:
            if s not in seen:
                seen.add(s)
                stack.append(s)
    return cuts


def m_noreport(h, k):
    """M(H, K) of receipts.md, with M(0, K) = 1."""
    if h == 0:
        return 1
    n = h - 1
    return 3 * ((comb(n, k - 1) if 0 <= k - 1 <= n else 0)
                + sum(comb(n, j) * 2 ** (n - j) for j in range(0, min(n, k - 2) + 1)))


def closed_noreport(h, k, q, b):
    m = h if b is None else min(h, k + b)
    a = min(m, k - q)
    return 3 ** a * m_noreport(m - a, q)


def histories(h, max_reports, below_h=True):
    top = h - 1 if below_h else h
    for n in range(max_reports + 1):
        for ts in combinations(range(1, top + 1), n):
            for ls in product(*(range(1, t + 1) for t in ts)):
                yield tuple(zip(ts, ls))


def part_a(fail):
    print("Part A: receipt order q, bypass limit b (comment 7833607761)")
    # A1 on the author's grid, reproducing its tallies.
    tally = {"0": 0, "1": 0, "2": 0, "impossible": 0, "F != D": 0}
    for h in range(1, 8):
        for k in range(2, 6):
            for q in range(1, k + 1):
                for b in (None, 0, 1, 2):
                    for r in histories(h, 2):
                        f = queue_replay(h, k, q, b, r)
                        dd = down(f)
                        if dd != tests(h, k, q, b, r):
                            fail(f"A1 author grid {(h, k, q, b, r)}")
                        tally[str(len(r))] += 1
                        tally["impossible"] += not f
                        tally["F != D"] += set(f) != dd
    print("  A1 author grid H <= 7, K = 2..5, all q, b in {inf,0,1,2}, <= 2 reports"
          " below H:", tally)
    # A1 on a larger grid.
    n = bad = imp = fd = 0
    for h in range(1, 9):
        for k in range(2, 7):
            for q in range(1, k + 1):
                for b in (None, 0, 1, 2, 3):
                    for r in histories(h, 3 if h <= 6 else 2 if h <= 7 else 1):
                        if h == 8 and k == 6 and len(r) > 0:
                            continue
                        f = queue_replay(h, k, q, b, r)
                        dd = down(f)
                        n += 1
                        imp += not f
                        fd += set(f) != dd
                        if dd != tests(h, k, q, b, r):
                            bad += 1
                            fail(f"A1 large grid {(h, k, q, b, r)}")
    print(f"  A1 larger grid H <= 8, K = 2..6, all q, b in {{inf,0,1,2,3}}, up to 3 "
          f"reports (H <= 6), 2 (H = 7), 1 (H = 8; none at K = 6): cases {n}, "
          f"impossible {imp}, F != D {fd}, mismatches {bad}")

    # A2 exactness from words.
    n = fd = naive_diff = 0
    for h in range(1, 6):
        for k in range(2, 4):
            for q in range(1, k + 1):
                for b in (None, 0, 1):
                    for r in histories(h, 2):
                        cuts = word_replay(h, k, q, b, r)
                        f = queue_replay(h, k, q, b, r)
                        pend = {frozenset(j for j, c in enumerate(w, 1) if c in "OAS")
                                for w in cuts}
                        if pend != f:
                            fail(f"A2 decoupling {(h, k, q, b, r)}")
                        if not cuts:
                            continue
                        n += 1
                        dd = down(f)
                        got = exact_minimum_from_words(cuts)
                        if got != alphabet(h, dd):
                            fail(f"A2 exact != sum over D {(h, k, q, b, r)} {got}")
                        if set(f) != dd:
                            fd += 1
                            naive_diff += alphabet(h, set(f)) != got
    print(f"  A2 exact minimum from words = sum over D: H <= 5, K = 2..3, all q, "
          f"b in {{inf,0,1}}, <= 2 reports: feasible cases {n}, of which F != D {fd}")
    print(f"     planted error (sum over F instead of D) differs in {naive_diff} "
          f"of the {fd} cases with F != D")
    if not naive_diff:
        fail("A2 control")

    # A3 closed no-report count, FIFO, q = 2, b = 1.
    n = 0
    for h in range(1, 10):
        for k in range(2, 6):
            for q in range(1, k + 1):
                for b in (None, 0, 1, 2, 3):
                    dd = down(queue_replay(h, k, q, b, ()))
                    got = alphabet(h, dd)
                    n += 1
                    if got != closed_noreport(h, k, q, b):
                        fail(f"A3 closed {(h, k, q, b)} {got}")
                    if q == 1 and h >= k and got != 3 ** k:
                        fail(f"A3 FIFO {(h, k, b)}")
                    if q == 2 and h >= k:
                        m = h if b is None else min(h, k + b)
                        if got != 3 ** (k - 1) * (2 ** (m - k + 1) + m - k + 1):
                            fail(f"A3 q=2 {(h, k, b)}")
    print(f"  A3 closed count 3^a M(n,q) = replayed sum, FIFO 3^K, q = 2 formula: "
          f"H <= 9, K = 2..5, all q, b in {{inf,0,1,2,3}}: cases {n}")
    rows = []
    for k in range(2, 6):
        for q in range(2, k + 1):
            for h in (k + 1, k + 3):
                c = alphabet(h, down(queue_replay(h, k, q, 1, ())))
                if c != 3 ** (k + 1) - (q + 1) * 3 ** (k - q + 1):
                    fail(f"A3 b=1 closed {(k, q, h)}")
                rows.append((k, q, h, c, bits(c) - bits(3 ** k)))
    print("  A3 b = 1, H > K: (K, q, H, messages, extra bits over FIFO 3^K):")
    print("    ", rows)
    if any(e != 1 for k, q, h, c, e in rows if q == 2):
        fail("A3 q = 2 one extra bit")

    # A4 one-report example.
    vals = {}
    for q, b in ((1, None), (2, None), (2, 1), (3, None)):
        f = queue_replay(5, 3, q, b, ((4, 1),))
        vals[q, b] = alphabet(5, down(f)) if f else "impossible"
        cuts = word_replay(5, 3, q, b, ((4, 1),))
        if f and exact_minimum_from_words(cuts) != vals[q, b]:
            fail(f"A4 exact {(q, b)}")
    want = {(1, None): "impossible", (2, None): 54, (2, 1): 27, (3, None): 135}
    if vals != want:
        fail(f"A4 {vals}")
    d2 = down(queue_replay(5, 3, 2, None, ((4, 1),)))
    ok = (not any(2 in u for u in d2) and not any({1, 3} <= u for u in d2)
          and frozenset({1, 4, 5}) in d2 and frozenset({3, 4, 5}) in d2)
    if not ok:
        fail("A4 structure")
    print("  A4 K = 3, H = 5, report (4,1): (q, b) -> messages", vals,
          "; at q = 2 ID 2 never pending, 1 and 3 never together: ok")


# ------------------------------------------------------------- Part B

def span_replay(w, h, reports, count_cap=False):
    """Final pending sets under the span rule: before admitting z every
    pending p has z - p < w (or, as a control, fewer than w pending).
    Any pending ID may retire at any time. Reports at heights <= h."""
    r = len(reports)
    start = (0, frozenset(), 0)
    seen, stack = {start}, [start]
    final = set()
    while stack:
        height, pend, i = stack.pop()
        if height == h and i == r:
            final.add(pend)
        due = i < r and reports[i][0] == height
        nxt = []
        if due and pend and min(pend) == reports[i][1]:
            nxt.append((height, pend, i + 1))
        z = height + 1
        if not due and height < h:
            fits = len(pend) < w if count_cap else all(z - p < w for p in pend)
            if fits:
                nxt.append((z, pend | {z}, i))
        for p in pend:
            nxt.append((height, pend - {p}, i))
        for s in nxt:
            if s not in seen:
                seen.add(s)
                stack.append(s)
    return final


def span_rule(w, h, reports):
    ls = [l for _, l in reports]
    if ls != sorted(ls) or any(t - l >= w for t, l in reports):
        return set()
    s = max([1, h - w + 1] + ls)
    return subsets(range(s, h + 1))


def part_b(fail):
    print("Part B: span window W (comment 7833764438)")
    n = imp = changed = 0
    for h in range(1, 8):
        for w in range(1, 6):
            for r in histories(h, 2, below_h=False):
                f = span_replay(w, h, r)
                n += 1
                imp += not f
                if f != span_rule(w, h, r):
                    fail(f"B1 author grid {(w, h, r)}")
                changed += f != span_replay(w, h, r, count_cap=True)
    print(f"  B1 author grid H <= 7, W <= 5, <= 2 reports at heights <= H: histories "
          f"{n}, impossible {imp}, changed by a count cap {changed}")
    n = imp = 0
    for h in range(1, 10):
        for w in range(1, 8):
            for r in histories(h, 3 if h <= 7 else 2, below_h=False):
                f = span_replay(w, h, r)
                n += 1
                imp += not f
                if f != span_rule(w, h, r):
                    fail(f"B1 larger grid {(w, h, r)}")
    print(f"  B1 larger grid H <= 9, W <= 7, <= 3 reports (H <= 7) or 2: histories "
          f"{n}, impossible {imp}, all equal to the subsets of [s, H]")

    # B2: exact minima from explicit cut sets.
    n = 0
    for m in range(1, 4):
        for old in range(0, 4):
            for csize in range(0, old + 1):
                cset = set(range(csize))          # positions of C among old IDs
                cuts = set()
                for suf in product("OASas", repeat=m):
                    for o in product("as", repeat=old):
                        base = "".join(o)
                        cuts.add(base + "".join(suf))
                        for c in cset:            # one demanded old ID
                            cuts.add(base[:c] + base[c].upper() + base[c + 1:]
                                     + "".join(suf))
                got = exact_minimum_from_words(cuts)
                n += 1
                if got != 3 ** m * 2 ** csize:
                    fail(f"B2 {(m, old, csize)} {got}")
    print(f"  B2 exact minimum = 3^m 2^|C| from explicit cuts: m <= 3, old <= 3, "
          f"every |C|: cases {n}")

    # B3 table.
    t1 = (bits(3 ** 2), bits(3 ** 2 * 2), bits(3 ** 2 * 2 ** 2))
    s = 10 ** 6 - 512 + 1
    t2 = (bits(3 ** 512), bits(3 ** 512 * 2), bits(3 ** 512) + (s - 1))
    print(f"  B3 table: H = 4, W = 2 -> {t1}; H = 10^6, W = 512 -> {t2} bits")
    if t1 != (4, 5, 6) or t2 != (812, 813, 1000300):
        fail("B3 table")
    if bits(3 ** 512 * 2 ** (s - 1)) != 1000300:
        fail("B3 exact")


def main():
    if not __debug__:
        raise SystemExit("run without -O")
    t0 = time.time()
    print("R006 r1 checks of #19 comments 7833607761 and 7833764438")
    print("Python", platform.python_version(), platform.machine())
    failures = []

    def fail(msg):
        failures.append(msg)
        print("  FAIL", msg)
    part_a(fail)
    part_b(fail)
    if failures:
        print(f"FAILURES: {len(failures)}")
        sys.exit(1)
    print(f"all checks passed in {time.time() - t0:.0f} s")


if __name__ == "__main__":
    main()
