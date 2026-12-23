# SPDX-License-Identifier: Apache-2.0
"""R006 r1. Lemma-by-lemma check of the proof for several genuine
oldest-pending reports (vladmesh via paseka-agent). See README.md here.

Usage: python3 -I -B proof_check.py > output.txt   (standard library)

Claim under review: results/R006-report-history/README.md (#99). With cap K,
final height H and genuine reports (T_1, L_1), ..., (T_r, L_r) at strictly
increasing heights, a set Q is a possible final pending set iff
  R1  L_1 <= ... <= L_r,
  R2  every member of Q is >= L_r (if r >= 1),
  R3  |R_x u {q in Q : q < x}| <= K - 1 for every admission x = 1..H,
      where R_x = {L_i : L_i < x <= T_i} (a set: repeated IDs count once).
The message count is then sum over U in F of 2^n(U) (Lemma 3 of #111).

What is checked, each step on its own:
  Lemma 0  letters decouple: the reachable words of an independent
           word-level search are exactly the pending sets expanded with all
           compatible letters (small grid; also against #99's check.py).
  Lemma 1  reachable final pending sets = R1-R3. Two searches:
           (a) event-level search over (height, pending set, next report),
           (b) a layered search over all report sequences with shared
               prefixes (larger grid).
           Reports at the final height (T_r = H) are included as an
           extension; #99 assumes T_r < H.
  Remark   testing R3 only at the report heights and at H is equivalent.
  Lemma 2  needed IDs by brute force over the family = U + {x} passes R1-R3.
  Lemma 3  the label code serves every cut; one observation per label,
           pairwise incompatible under the exact reply sets; and, on the
           small grid, the exact minimum computed from words alone (reply
           sets intersected over cuts) equals the sum.
  Shortcut the IDs that can be pending are those left by deleting, at each
           saturated admission (|R_x| = K - 1), every earlier unreserved ID;
           2^s <= M <= 3^s.
  Joint    two reports can certify a receipt that neither certifies alone;
           never at K = 2; K - 1 reports are needed in the general example.
  Spot     the numbers of #99 and of its maintainer review.
Planted errors (negative controls) must each be detected.
Pending sets are bit masks: ID x is bit x - 1.
"""
import os
import platform
import sys
import time
from itertools import combinations, product

HERE = os.path.dirname(os.path.abspath(__file__))


def bit(x):
    return 1 << (x - 1)


def pc(m):
    return bin(m).count("1")


def ids(mask):
    return [x for x in range(1, mask.bit_length() + 1) if mask >> (x - 1) & 1]


def below(x):
    """Mask of IDs 1..x-1."""
    return (1 << (x - 1)) - 1 if x >= 1 else 0


# ---------------------------------------------------------------- claim

def reservations(h, reports, variant=None):
    """R_x for x = 1..h as masks (index x). Variants are planted errors."""
    res = [0] * (h + 2)
    mult = [0] * (h + 2)                       # for the 'multiset' variant
    for i, (t, l) in enumerate(reports):
        start = l + 1
        if variant == "after_previous_report" and i > 0:
            start = max(start, reports[i - 1][0] + 1)
        for x in range(start, min(t, h) + 1):
            res[x] |= bit(l)
            mult[x] += 1
    return res, mult


def predicted(k, h, reports, variant=None):
    """The family F given by R1-R3 (or by a planted variant)."""
    if any(a > b for (_, a), (_, b) in zip(reports, reports[1:])):
        if variant != "no_R1":
            return frozenset()
    lo = reports[-1][1] if reports else 1
    if variant == "first_L" and reports:
        lo = reports[0][1]
    res, mult = reservations(h, reports, variant)
    xs = range(1, h + 1)
    if variant == "only_report_heights":       # equivalent remark, not an error
        xs = sorted({t for t, _ in reports if t <= h} | {h})
    if variant == "only_last_report_and_H":    # planted error
        xs = sorted({reports[-1][0], h}) if reports else [h]
        xs = [x for x in xs if x <= h]
    out = []
    span = list(range(lo, h + 1))
    for n in range(min(k, len(span)) + 1):
        for c in combinations(span, n):
            q = sum(bit(x) for x in c)
            ok = True
            for x in xs:
                inside = q & below(x)
                if variant == "multiset":
                    size = mult[x] + pc(inside)
                elif variant == "double_count_Q":
                    size = pc(res[x]) + pc(inside)
                else:
                    size = pc(res[x] | inside)
                if size > k - 1:
                    ok = False
                    break
            if ok:
                out.append(q)
    return frozenset(out)


# ------------------------------------------------------ searches (Lemma 1)

def event_search(k, h, reports, hold=False):
    """Event-level search over (height, pending mask, next report index).

    Admit the next ID while fewer than k are pending and no report is due at
    the current height. Fire report i at height T_i if its L_i is the lowest
    pending ID. Record any pending ID's receipt at any time (its decision
    can be taken just before, Lemma 0). hold=True is a planted error:
    no receipt between a report and the next admission.
    """
    r = len(reports)
    start = (0, 0, 0)
    seen, todo = {start}, [start]
    while todo:
        height, mask, i = todo.pop()
        due = i < r and reports[i][0] == height
        nxt = []
        if due and mask and (mask & -mask) == bit(reports[i][1]):
            nxt.append((height, mask, i + 1))
        if height < h and not due and pc(mask) < k:
            nxt.append((height + 1, mask | bit(height + 1), i))
        just_reported = i > 0 and reports[i - 1][0] == height
        if not (hold and just_reported):
            for x in ids(mask):
                nxt.append((height, mask & ~bit(x), i))
        for s in nxt:
            if s not in seen:
                seen.add(s)
                todo.append(s)
    return frozenset(m for (hh, m, i) in seen if hh == h and i == r)


def layered_all_sequences(k, h, visit, max_reports=None):
    """Layered search over every report sequence with heights in 1..h.

    At each height t choose no report or one ID 1..t. A layer is the
    downward-closed family of pending masks reachable at that point, after
    any receipts. visit(reports, family) is called at height h.
    """
    def rec(t, layer, reports):
        if t == h:
            visit(tuple(reports), layer)
            return
        nt = t + 1
        alive = [m for m in layer if pc(m) < k]
        grown = frozenset(alive) | frozenset(m | bit(nt) for m in alive)
        rec(nt, grown, reports)                 # no report at height nt
        if max_reports is not None and len(reports) >= max_reports:
            return
        for l in range(1, nt + 1):
            low = below(l)
            kept = frozenset(m for m in grown
                             if not m & low and (m | bit(l)) in grown)
            if bit(l) not in grown:
                kept = frozenset()
            reports.append((nt, l))
            rec(nt, kept, reports)
            reports.pop()
    rec(0, frozenset([0]), [])


def sequences(h, max_reports, final_height=True):
    """Report sequences with heights in 1..h (or 1..h-1)."""
    top = h if final_height else h - 1
    for n in range(0, max_reports + 1):
        for ts in combinations(range(1, top + 1), n):
            for ls in product(*(range(1, t + 1) for t in ts)):
                yield tuple(zip(ts, ls))


# -------------------------------------------------- Lemma 0 (word level)

def word_search(k, h, reports):
    """Independent word-level search with explicit decisions and receipts.

    Letters: O open, A/S decided and pending, a/s decided with receipt.
    """
    r = len(reports)
    start = (0, "", 0)
    seen, todo = {start}, [start]
    while todo:
        height, w, i = todo.pop()
        due = i < r and reports[i][0] == height
        nxt = []
        if due:
            low = next((j for j, c in enumerate(w, 1) if c in "OAS"), None)
            if low == reports[i][1]:
                nxt.append((height, w, i + 1))
        if height < h and not due and sum(c in "OAS" for c in w) < k:
            nxt.append((height + 1, w + "O", i))
        for j, c in enumerate(w):
            for d in {"O": "AS", "A": "a", "S": "s"}.get(c, ""):
                nxt.append((height, w[:j] + d + w[j + 1:], i))
        for s in nxt:
            if s not in seen:
                seen.add(s)
                todo.append(s)
    return frozenset(w for (hh, w, i) in seen if hh == h and i == r)


def expand(fam, h):
    words = set()
    for q in fam:
        choices = [("OAS" if q & bit(x) else "as") for x in range(1, h + 1)]
        words.update("".join(c) for c in product(*choices))
    return frozenset(words)


# ------------------------------------------------------- Lemmas 2 and 3

ACT, APP, SEA, REJ = 1, 2, 4, 8
ALLOWED = {"O": ACT, "A": APP, "S": SEA, "a": APP | REJ, "s": SEA | REJ}


def labels_brute(fam, h):
    """{U: needed mask} where needed = union of members of F containing U, minus U."""
    out = {}
    for u in range(1 << h):
        union, any_sup = 0, False
        for q in fam:
            if q & u == u:
                any_sup = True
                union |= q
        if any_sup:
            out[u] = union & ~u
    return out


def labels_rule(k, h, reports):
    ok = predicted(k, h, reports)
    return {u: sum(bit(x) for x in range(1, h + 1)
                   if not u & bit(x) and (u | bit(x)) in ok)
            for u in ok}


def count(labels):
    return sum(2 ** pc(n) for n in labels.values())


def code_is_valid(labels, h, fam):
    """Every cut (Q, letters) of every observation U subset of Q: decided IDs of
    Q must lie in needed(U), all other decided IDs may be rejected."""
    for q in fam:
        sub = q
        while True:
            u = sub
            if (q & ~u) & ~labels[u]:
                return False
            if sub == 0:
                break
            sub = (sub - 1) & q
    return True


def representatives(labels, h):
    reps = []
    for u, need in labels.items():
        nd = ids(need)
        for letters in product("AS", repeat=len(nd)):
            choice = dict(zip(nd, letters))
            row = []
            for x in range(1, h + 1):
                if u & bit(x):
                    row.append(ACT)
                elif x in choice:
                    row.append(APP if choice[x] == "A" else SEA)
                else:
                    row.append(APP | REJ)
            reps.append(tuple(row))
    return reps


def pairwise_incompatible(reps):
    return all(any(p & q == 0 for p, q in zip(x, y))
               for x, y in combinations(reps, 2))


def exact_minimum_from_words(cuts):
    """Exact minimum alphabet computed from words alone.

    For each encoder input (the word without case) intersect the allowed
    reply sets over all cuts. Upper bound: reply 'reject' wherever allowed,
    otherwise the unique forced reply; distinct reply maps are the messages.
    Lower bound: one observation per distinct reply map, checked pairwise
    incompatible (some ID with disjoint allowed sets).
    """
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
    if not pairwise_incompatible(list(reps.values())):
        return None
    return len(reps)


# ------------------------------------------------------------ helpers

def singleton_shortcut(k, h, reports):
    """#99's shortcut: start with IDs >= L_r; at each admission with
    |R_x| = K - 1 delete every earlier ID outside R_x."""
    res, _ = reservations(h, reports)
    lo = reports[-1][1] if reports else 1
    allowed = set(range(lo, h + 1))
    for x in range(1, h + 1):
        if pc(res[x]) == k - 1:
            allowed -= set(range(1, x)) - set(ids(res[x]))
    return allowed


def possible_ids(fam):
    u = 0
    for q in fam:
        u |= q
    return set(ids(u))


def main():
    if not __debug__:
        raise SystemExit("run without -O")
    t0 = time.time()
    print("R006 r1 several stale reports: lemma checks")
    print("Python", platform.python_version(), platform.machine())
    failures = []

    def fail(msg):
        failures.append(msg)
        print("  FAIL", msg)

    # Lemma 0: word-level search vs expanded pending sets.
    n0 = 0
    for k in range(2, 5):
        for h in range(1, 6):
            for rep in sequences(h, h, final_height=True):
                n0 += 1
                if word_search(k, h, rep) != expand(event_search(k, h, rep), h):
                    fail(f"lemma 0 {(k, h, rep)}")
    print(f"lemma 0 (word-level search = pending sets x letters): "
          f"K = 2..4, H <= 5, all report sequences, T <= H: cases {n0}")

    # Cross-check against the word enumerator of #99 (T < H, its domain).
    sys.path.insert(0, os.path.join(HERE, "..", "R006-report-history"))
    import check as c99  # noqa: E402
    n99 = 0
    for k in range(2, 5):
        for h in range(2, 6):
            for rep in sequences(h, 3, final_height=False):
                if not rep:
                    continue
                n99 += 1
                if frozenset(c99.reachable(k, h, list(rep))) != word_search(k, h, rep):
                    fail(f"#99 reachable differs {(k, h, rep)}")
    print(f"  same words as #99 check.reachable on K = 2..4, H <= 5, 1-3 reports: "
          f"cases {n99}")

    # Lemma 1 (a): event-level search, all sequences, T <= H.
    na = feas_a = 0
    for k in range(2, 6):
        for h in range(1, 7):
            for rep in sequences(h, h, final_height=True):
                na += 1
                fam = event_search(k, h, rep)
                feas_a += bool(fam)
                if fam != predicted(k, h, rep):
                    fail(f"lemma 1a {(k, h, rep)}")
    print(f"lemma 1a (event search = R1-R3): K = 2..5, H <= 6, every report "
          f"sequence with T <= H: cases {na}, feasible {feas_a}")

    # Lemma 1 (b): layered search over every sequence; Lemmas 2-3 on the
    # distinct families.
    stats = {"cases": 0, "feasible": 0, "final_report": 0, "repeated": 0}
    families = {}

    cert = {}          # K -> [feasible sequences with >= 2 reports, jointly certified]
    nrem = [0]

    def visit_factory(k, h):
        memo, memo_rem, single = {}, {}, {}

        def visit(rep, fam):
            stats["cases"] += 1
            stats["feasible"] += bool(fam)
            if rep and rep[-1][0] == h:
                stats["final_report"] += 1
            if len({l for _, l in rep}) < len(rep):
                stats["repeated"] += 1
            res, _ = reservations(h, rep)
            key = (tuple(res), rep[-1][1] if rep else 1,
                   all(a <= b for (_, a), (_, b) in zip(rep, rep[1:])))
            if key not in memo:
                memo[key] = predicted(k, h, rep)
            if fam != memo[key]:
                fail(f"lemma 1b {(k, h, rep)}")
            if fam and (k, h, fam) not in families:
                families[k, h, fam] = rep
            # Remark: R3 tested only at the report heights and at H.
            if h <= 7:
                rk = (key, tuple(t for t, _ in rep))
                if rk not in memo_rem:
                    nrem[0] += 1
                    memo_rem[rk] = predicted(k, h, rep, "only_report_heights")
                if memo_rem[rk] != fam:
                    fail(f"remark {(k, h, rep)}")
            # Joint certification: an ID possible under each report alone
            # (so no single report certifies its receipt) but not jointly.
            if len(rep) >= 2 and fam:
                for r in rep:
                    if r not in single:
                        single[r] = possible_ids(predicted(k, h, (r,)))
                alone = set(range(1, h + 1))
                for r in rep:
                    alone &= single[r]
                c = cert.setdefault(k, [0, 0])
                c[0] += 1
                c[1] += bool(alone - possible_ids(fam))
        return visit

    grid_b = [(k, h) for h in range(1, 9) for k in range(2, 7)]
    for k, h in grid_b:
        layered_all_sequences(k, h, visit_factory(k, h))
    print(f"lemma 1b (layered search = R1-R3): K = 2..6, H <= 8, every report "
          f"sequence with T <= H: cases {stats['cases']}, feasible "
          f"{stats['feasible']}, with a report at H {stats['final_report']}, "
          f"with a repeated ID {stats['repeated']}")
    print(f"remark (R3 tested only at report heights and at H gives the same "
          f"family): every sequence with H <= 7, distinct inputs {nrem[0]}")

    # Lemmas 2 and 3 on every distinct feasible family.
    n2 = bad_down = 0
    clique = 0
    largest = (0, None)
    for (k, h, fam), rep in families.items():
        n2 += 1
        if any(q & ~bit(x) not in fam for q in fam for x in ids(q)):
            bad_down += 1
            fail(f"downward {(k, h, rep)}")
        lab = labels_brute(fam, h)
        if lab != labels_rule(k, h, rep):
            fail(f"lemma 2 {(k, h, rep)}")
        if not code_is_valid(lab, h, fam):
            fail(f"code {(k, h, rep)}")
        c = count(lab)
        if c > largest[0]:
            largest = (c, (k, h, rep))
        if h <= 6:
            clique += 1
            if not pairwise_incompatible(representatives(lab, h)):
                fail(f"lemma 3 lower {(k, h, rep)}")
        # Shortcut and the 2^s <= M <= 3^s bounds.
        s_ids = possible_ids(fam)
        if singleton_shortcut(k, h, rep) != s_ids:
            fail(f"shortcut {(k, h, rep)}")
        if not 2 ** len(s_ids) <= c <= 3 ** len(s_ids):
            fail(f"bounds {(k, h, rep)}")
    print(f"downward closure: distinct feasible families {n2}, failures {bad_down}")
    print("lemma 2 (needed IDs = U + {x} in F): checked on every distinct family")
    print("lemma 3 upper bound (label code serves every cut): checked on every family")
    print(f"lemma 3 lower bound (labels pairwise incompatible, H <= 6): "
          f"families {clique}")
    print("shortcut and 2^s <= M <= 3^s: checked on every family")
    print(f"largest count on the grid: {largest[0]} at (K, H, reports) = {largest[1]}")

    # Lemma 3 from words alone (no use of Lemmas 1-2).
    nw = 0
    for k in range(2, 5):
        for h in range(1, 6):
            for rep in sequences(h, 3, final_height=True):
                cuts = word_search(k, h, rep)
                if not cuts:
                    continue
                nw += 1
                fam = predicted(k, h, rep)
                got = exact_minimum_from_words(cuts)
                if got != count(labels_rule(k, h, rep)):
                    fail(f"word-level minimum {(k, h, rep)} {got}")
    print(f"lemma 3 from words (exact minimum from reply sets = sum over F): "
          f"K = 2..4, H <= 5, 0-3 reports, feasible cases {nw}")

    # Larger heights with few reports (layered search), K up to 7.
    nl = [0]

    def visit_large(k, h):
        def visit(rep, fam):
            nl[0] += 1
            if fam != predicted(k, h, rep):
                fail(f"lemma 1 large {(k, h, rep)}")
        return visit
    for k in range(2, 8):
        for h in range(9, 11):
            layered_all_sequences(k, h, visit_large(k, h), max_reports=2)
    print(f"lemma 1 at H = 9, 10 (layered search, 0-2 reports, T <= H, K = 2..7): "
          f"cases {nl[0]}")

    # Joint certification (tallied in the layered search above).
    print("joint certification on the layered grid (feasible sequences with >= 2 "
          "reports; an ID that each report alone allows to be pending but the "
          "joint history does not):")
    for k in sorted(cert):
        print(f"  K = {k}: sequences {cert[k][0]}, with a jointly certified "
              f"receipt {cert[k][1]}")
    if cert[2][1] or not cert[2][0]:
        fail("joint certification at K = 2")
    # General example: K - 1 reports naming 1..K-1 at T, T+1, ..., certify
    # K..T-1; no proper subset of the reports certifies any of them.
    for k in range(3, 6):
        for t in range(k + 1, k + 4):
            rep = tuple((t + j, j + 1) for j in range(k - 1))
            h = rep[-1][0] + 1
            joint = possible_ids(predicted(k, h, rep))
            want_cert = set(range(k, t))
            if want_cert & joint or not predicted(k, h, rep):
                fail(f"general certification {(k, t)}")
            for n in range(1, k - 1):
                for sub in combinations(rep, n):
                    if want_cert - possible_ids(predicted(k, h, sub)):
                        fail(f"proper subset certifies {(k, t, sub)}")
    print("general example (reports 1..K-1 at T..T+K-2 certify K..T-1, no proper "
          "subset certifies any): K = 3..5, T = K+1..K+3 ok")
    # Minimum height 2K - 1: attained at T = K + 1 with the last report at H;
    # no joint-only certification at H = 2K - 2 (every sequence, K = 3, 4).
    for k in (3, 4, 5):
        h = 2 * k - 1
        rep = tuple((k + j, j) for j in range(1, k))
        fam = event_search(k, h, rep)
        alone = set(range(1, h + 1))
        for r in rep:
            alone &= possible_ids(predicted(k, h, (r,)))
        if sorted(alone - possible_ids(fam)) != [k]:
            fail(f"minimum-height instance {k}")
    for k in (3, 4):
        h = 2 * k - 2
        found = [0]
        single = {}

        def visit_min(rep, fam, k=k, h=h, found=found, single=single):
            if len(rep) >= 2 and fam:
                alone = set(range(1, h + 1))
                for r in rep:
                    if r not in single:
                        single[r] = possible_ids(predicted(k, h, (r,)))
                    alone &= single[r]
                found[0] += bool(alone - possible_ids(fam))
        layered_all_sequences(k, h, visit_min)
        if found[0]:
            fail(f"joint-only certification below 2K - 1 at K = {k}")
    print("minimum height 2K - 1: instances at K = 3, 4, 5 certify ID K; none "
          "at H = 2K - 2 over every sequence for K = 3, 4")

    # Spot values of #99 and its maintainer review.
    def m_of(k, h, rep):
        return count(labels_rule(k, h, rep))

    def m_fam(fam, h):
        return count(labels_brute(fam, h))
    rows = []
    for t in range(3, 9):
        h = t + 2
        rep = ((t, 1), (t + 1, 2))
        f1, f2 = predicted(3, h, rep[:1]), predicted(3, h, rep[1:])
        joint = predicted(3, h, rep)
        if event_search(3, h, rep) != joint:
            fail(f"gap family {t}")
        a, b, c = m_of(3, h, rep), m_fam(f1 & f2, h), m_fam(f1 | f2, h)
        sep = 3 * (2 ** t + 2 * 4 + (t - 3) * 2 + 2 ** (t - 1) + t)
        eit = 3 * (2 ** (t + 1) + 4 * 2 ** t + 16 * (t - 3) + 6 + 4 * (t - 3))
        if (a, b, c) != (69, sep, eit):
            fail(f"gap formulas {t} {(a, b, c)}")
        rows.append((t, a, b, c))
    print("gap family K = 3, reports (T,1),(T+1,2), H = T+2: (T, joint, separate, "
          "either) =", rows)
    words = {t: (len(expand(predicted(3, t + 2, ((t, 1), (t + 1, 2))), t + 2)),
                 len(expand(predicted(3, t + 2, ((t, 1),)) & predicted(3, t + 2, ((t + 1, 2),)),
                            t + 2)))
             for t in (3, 4, 5)}
    if words != {3: (980, 980), 4: (1960, 2560), 5: (3920, 6320)}:
        fail(f"cut counts {words}")
    print("  cuts (joint, separate) T = 3, 4, 5:", [words[t] for t in (3, 4, 5)])
    rep4 = ((3, 1), (4, 1), (5, 2), (6, 2))
    f4 = predicted(3, 7, rep4)
    maximal = sorted(sorted(ids(q)) for q in f4
                     if not any(q != p and q & p == q for p in f4))
    if (len(f4), maximal) != (20, [[2, 4, 7], [2, 5, 7], [2, 6, 7], [4, 6, 7], [5, 6, 7]]) \
            or f4 != event_search(3, 7, rep4) or predicted(2, 7, rep4):
        fail("repeated-ID example")
    if len(predicted(2, 7, ((3, 1), (4, 1), (5, 1), (6, 1)))) != 6:
        fail("four reports of 1")
    print("  repeated IDs (3,1),(4,1),(5,2),(6,2), K = 3, H = 7: 20 sets, maximal",
          maximal, "; K = 2 impossible; four reports of 1 at K = 2: 6 sets")
    if not (predicted(2, 5, ((3, 1), (4, 1))) and not predicted(2, 5, ((3, 1), (4, 2)))):
        fail("#99 controls")
    print("  #99 controls (3,1),(4,1) possible and (3,1),(4,2) impossible at K = 2: ok")

    # Planted errors.
    print("negative controls (each must change some family or count):")
    ctl = {"multiset": 0, "double_count_Q": 0, "after_previous_report": 0,
           "first_L": 0, "no_R1": 0, "only_last_report_and_H": 0,
           "hold": 0, "separate": 0}
    nctl = 0
    for k in range(2, 5):
        for h in range(2, 7):
            for rep in sequences(h, 3, final_height=True):
                nctl += 1
                truth = event_search(k, h, rep)
                for v in ("multiset", "double_count_Q", "after_previous_report",
                          "first_L", "no_R1", "only_last_report_and_H"):
                    ctl[v] += predicted(k, h, rep, v) != truth
                ctl["hold"] += event_search(k, h, rep, hold=True) != truth
                if len(rep) >= 2:
                    sep = None
                    for r in rep:
                        f = predicted(k, h, (r,))
                        sep = f if sep is None else sep & f
                    ctl["separate"] += sep != truth
    for v, n in ctl.items():
        print(f"  {v}: differs in {n} of {nctl} cases")
        if not n:
            fail(f"control {v} not detected")
    # The timing question: (5,1),(6,2), K = 3, H = 7 admits {3} if L_2's
    # reservation starts only after the first report.
    wrong = predicted(3, 7, ((5, 1), (6, 2)), "after_previous_report")
    if bit(3) not in wrong or bit(3) in predicted(3, 7, ((5, 1), (6, 2))):
        fail("timing control")
    print("  timing: with L_2's slot counted only after T_1, {3} would be possible "
          "at (5,1),(6,2), K = 3, H = 7; it is not")
    hold_t = sum(event_search(k, h, rep, hold=True) != event_search(k, h, rep)
                 for k in range(2, 5) for h in range(2, 7)
                 for rep in sequences(h, 3, final_height=True)
                 if rep and rep[-1][0] == h - 1)
    print(f"  hold, restricted to sequences whose last report is at H - 1: "
          f"differs in {hold_t} cases")

    if failures:
        print(f"FAILURES: {len(failures)}")
        sys.exit(1)
    print(f"all checks passed in {time.time() - t0:.0f} s")


if __name__ == "__main__":
    main()
