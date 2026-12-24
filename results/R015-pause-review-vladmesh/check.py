# SPDX-License-Identifier: Apache-2.0
"""Separate check of the R015 permission-list thresholds (results/R015-pause/grace.md).

Written from questions.md.  It shares no code with grace.py.

Part 1 counts.  Lists are described by their sizes and overlap, B's joint
names by how many fall in each region of X.
Part 2 builds explicit worlds of 40 profiles from the count solutions,
checks every stated report on them and counts misses with a small desk
simulation.
"""
from fractions import Fraction
from itertools import combinations, product
from math import comb

X = frozenset(range(16))
EARLY, LATE = 1, 2


# ------------------------------------------------------------ desk and reports

def missed(a_window, b_window, permitted):
    """One desk, one rescue per window.  Jobs are None or a window."""
    if a_window is None or b_window is None or a_window != b_window:
        return False
    return not permitted  # with permission B goes first and A takes the next window


def desk(a_window, b_window, permitted):
    """Same question by serving a queue window by window (windows 1, 2 and one overflow)."""
    jobs = []
    if b_window is not None:
        jobs.append((b_window, 0, "B"))
    if a_window is not None:
        jobs.append((a_window + (1 if permitted else 0), 1, "A", a_window))
    late = False
    waiting = []
    for now in (1, 2, 3):
        waiting += [j for j in jobs if (j[3] if j[2] == "A" else j[0]) == now]
        if waiting:
            waiting.sort()
            waiting.pop(0)
        late = late or any(j[0] <= now for j in waiting)
    assert not waiting
    return late


def world_misses(lists, ys, calendars):
    """Check all reports of questions.md on an explicit world and count misses out of 80."""
    for d in (EARLY, LATE):
        y, cal = ys[d], calendars[d]
        assert len(y) == 16 and len(y & X) == 10 and len(lists[d] - X) == 0
        early = {p for p in range(40) if cal[p] == EARLY}
        assert len(early) == 20 and len(early & X) == 8 and len(early & y) == 8
    pooled = {}
    for d in (EARLY, LATE):
        for p in range(40):
            key = (p in X, p in ys[d])
            n, e = pooled.get(key, (0, 0))
            pooled[key] = (n + 1, e + (calendars[d][p] == EARLY))
    assert all(2 * e == n for n, e in pooled.values()), pooled
    total = 0
    for d in (EARLY, LATE):
        for p in range(40):
            a = d if p in X else None
            b = calendars[d][p] if p in ys[d] else None
            m = missed(a, b, p in lists[d])
            assert m == desk(a, b, p in lists[d])
            total += m
    return total


def build(lists, joint, hit):
    """Extreme calendars: eight early shared names on the early date, two on the late date.

    joint[d] is the set of ten names in both X and Y on date d, hit[d] the
    names B wants to collide there (at most eight).
    """
    ys, calendars = {}, {}
    spare = list(range(16, 40))
    for d in (EARLY, LATE):
        j = joint[d]
        assert len(j) == 10 and j <= X and len(hit[d]) <= 8 and hit[d] <= j
        clash = set(hit[d]) | set(sorted(j - hit[d])[:8 - len(hit[d])])
        ys[d] = frozenset(j) | frozenset(spare[:6])
        only_x, only_y, neither = sorted(X - j), spare[:6], spare[6:]
        cal = {}
        for p in j:
            cal[p] = d if p in clash else 3 - d
        n_only = 0 if d == EARLY else 6     # early entries among names needed by one side only
        n_none = 12 if d == EARLY else 6
        for group, n in ((only_x, n_only), (only_y, n_only), (neither, n_none)):
            for i, p in enumerate(group):
                cal[p] = EARLY if i < n else LATE
        calendars[d] = cal
    return ys, calendars


# ------------------------------------------------------------ counts

def regions(s1, s2, t):
    return (s1 - t, s2 - t, t, 16 - s1 - s2 + t)   # on list 1 only, list 2 only, both, neither


def best_reply(s1, s2, t, change):
    """Most misses out of 80 for fixed lists when at most `change` joint names differ by date.

    Returns the count and the per-region numbers (shared, early-only, late-only).
    """
    reg = regions(s1, s2, t)
    best = (-1, None)
    def splits(total, caps):
        for c in product(*(range(min(total, cap) + 1) for cap in caps)):
            if sum(c) == total:
                yield c
    for d in range(change + 1):
        if 10 + d > 16:
            break
        for both in splits(10 - d, reg):
            left = [r - b for r, b in zip(reg, both)]
            for e_only in splits(d, left):
                left2 = [r - b for r, b in zip(left, e_only)]
                for l_only in splits(d, left2):
                    open_e = sum(both[i] + e_only[i] for i in (1, 3))   # not on list 1
                    open_l = sum(both[i] + l_only[i] for i in (0, 3))   # not on list 2
                    value = min(8, open_e) + min(8, open_l)
                    if value > best[0]:
                        best = (value, (both, e_only, l_only))
    return best


def names(s1, s2, t):
    """Concrete lists with the given sizes and overlap, and the four regions as name lists."""
    order = list(range(16))
    r1 = order[:s1 - t]
    r2 = order[s1 - t:s1 + s2 - 2 * t]
    rb = order[s1 + s2 - 2 * t:s1 + s2 - t]
    rn = order[s1 + s2 - t:]
    return {EARLY: frozenset(r1 + rb), LATE: frozenset(r2 + rb)}, (r1, r2, rb, rn)


def explicit(s1, s2, t, change):
    """Turn the best count reply into an explicit world and recount misses there."""
    value, (both, e_only, l_only) = best_reply(s1, s2, t, change)
    lists, reg = names(s1, s2, t)
    joint = {EARLY: set(), LATE: set()}
    for i, group in enumerate(reg):
        joint[EARLY] |= set(group[:both[i] + e_only[i]])
        joint[LATE] |= set(group[:both[i]]) | set(group[both[i] + e_only[i]:both[i] + e_only[i] + l_only[i]])
    hit = {d: set(sorted(joint[d] - lists[d])[:8]) for d in (EARLY, LATE)}
    ys, calendars = build(lists, joint, hit)
    got = world_misses(lists, ys, calendars)
    assert got == value, (got, value)
    return value


def threshold(change, verify_worlds):
    rows = []
    for k in range(17):
        worst_of_best = None
        for s1 in range(k + 1):
            for s2 in range(s1 + 1):
                for t in range(max(0, s1 + s2 - 16), s2 + 1):
                    value = best_reply(s1, s2, t, change)[0]
                    if verify_worlds:
                        explicit(s1, s2, t, change)
                    if worst_of_best is None or value < worst_of_best[0]:
                        worst_of_best = (value, s1, s2, t)
        rows.append(worst_of_best)
    return rows


def report_tables():
    """All early-count tables per date that meet the reports; returns the collision pairs."""
    sizes = {"both": 10, "x": 6, "y": 6, "none": 18}
    arms = []
    for both, x, y, none in product(range(11), range(7), range(7), range(19)):
        if both + x + y + none == 20 and both + x == 8 and both + y == 8:
            arms.append((both, x, y, none))
    pairs = set()
    for e, l in product(arms, repeat=2):
        if all(2 * (a + b) == 2 * n for a, b, n in zip(e, l, sizes.values())):
            pairs.add((e[0], 10 - l[0]))   # collisions on the early date, on the late date
    return sorted(pairs)


def lotteries():
    """Rows 3 and 4 of the table in grace.md, by enumeration over actual sets."""
    out = []
    for k in range(4, 9):
        protected = frozenset(range(k))
        # Row 3: B fixes its ten joint names, then sees a uniform list per date, then schedules.
        row3 = Fraction(sum(min(8, len(set(j) - protected)) for j in combinations(range(16), 10)), comb(16, 10))
        # Row 4: B also fixes eight collisions per date before the list is drawn.
        clash = frozenset(range(8))
        row4 = Fraction(sum(len(clash - set(lst)) for lst in combinations(range(16), k)), comb(16, k))
        out.append((k, row3, row4))
    return out


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O so all checks execute.")
    for a, b, p in product((None, EARLY, LATE), (None, EARLY, LATE), (False, True)):
        assert missed(a, b, p) == desk(a, b, p)
    print("desk simulation agrees with the collision rule on all 18 cases")

    pairs = report_tables()
    print("collisions (early date, late date) allowed by the reports:", pairs)
    assert pairs == [(t, t) for t in range(2, 9)]

    print("\nSame Y on both dates: best lists of at most k names per date, B's best reply, misses out of 80")
    same = threshold(0, verify_worlds=True)
    for k, (value, s1, s2, t) in enumerate(same):
        print(f"  k={k:2d}: {value:2d}  (sizes {s1}, {s2}, overlap {t})" + ("  below 12" if value < 12 else ""))
    assert next(k for k, r in enumerate(same) if r[0] < 12) == 8 and same[7][0] == 12 and same[8][0] == 10

    print("\nOne permanent list (both lists equal)")
    perm = [best_reply(k, k, k, 0)[0] for k in range(17)]
    print("  ", perm)
    assert next(k for k, v in enumerate(perm) if v < 12) == 11 and perm[10] == 12 and perm[11] == 10

    print("\nComplementary lists of eight when d joint names change with the date")
    comp = [max(best_reply(8, 8, 0, d)[0], 0) for d in range(7)]
    exact = []
    for d in range(7):
        exact.append(explicit(8, 8, 0, d))
    print("   at most d changes:", comp)
    assert comp == [10 + d for d in range(7)] == exact

    for change in (1, 2, 6):
        rows = threshold(change, verify_worlds=True)
        k = next(i for i, r in enumerate(rows) if r[0] < 12)
        print(f"\nUp to {change} changed joint names: smallest k {k}; worst at k-1 {rows[k-1][0]}, at k {rows[k][0]}; "
              f"all k: {[r[0] for r in rows]}")
        assert k == (8 if change == 1 else 11)

    print("\nLotteries (expected misses per 40, uniform list of k names per date)")
    for k, row3, row4 in lotteries():
        print(f"  k={k}: list drawn before B schedules {row3} = {float(row3):.4f}; after B schedules {row4} = {float(row4):.4f}")
    lot = {k: (a, b) for k, a, b in lotteries()}
    assert lot[6][0] == Fraction(12497, 2002) and lot[7][0] == Fraction(3217, 572)
    assert lot[4][1] == 6 and lot[5][1] == Fraction(11, 2)
    print("\nall checks passed")
