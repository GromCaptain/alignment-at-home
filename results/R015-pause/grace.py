# SPDX-License-Identifier: Apache-2.0
"""R015 r1. Public and late-drawn permission lists, integer/count checks."""
from fractions import Fraction
from itertools import combinations


def hits(eligible_e, eligible_l, both, overlap):
    """Fixed lists. Cells count X names by eligibility in E and L."""
    blocks = (overlap, eligible_e-overlap, eligible_l-overlap,
              16-eligible_e-eligible_l+overlap)
    assert min(blocks) >= 0
    worst = 0
    for shared in range(max(0, both-sum(blocks[1:])), min(both, blocks[0])+1):
        for e_only in range(min(both-shared, blocks[1])+1):
            for l_only in range(min(both-shared-e_only, blocks[2])+1):
                neither = both-shared-e_only-l_only
                if neither <= blocks[3]:
                    # Pick up to eight non-extendible collisions on each side.
                    worst = max(worst, min(8, l_only+neither) + min(8, e_only+neither))
    return worst


def public():
    # More permission never hurts. Both arms can exhaust the allowance.
    same, different = [], []
    for k in range(17):
        totals = [hits(k, k, 10, j) for j in range(max(0, 2*k-16), k+1)]
        same.append(Fraction(totals[-1], 2))
        different.append(Fraction(min(totals), 2))
    return same, different


def draw():
    # Enumerate sets of ten joint demands for each fixed list length.
    # After B commits, use a fixed collision set of eight among the 16.
    # Before B commits, let B target up to eight joint demands in each arm.
    early, late = [], []
    for k in range(17):
        values = [min(8, sum(i >= k for i in joint))
                  for joint in combinations(range(16), 10)]
        early.append(Fraction(sum(values), len(values)))
        values = [sum(i < 8 for i in unprotected)
                  for unprotected in combinations(range(16), 16-k)]
        late.append(Fraction(sum(values), len(values)))
    return early, late


def replacements():
    # Split the 16 into two halves. Enumerate how many of the ten
    # joint names in each arm lie in the first half, exposed only in E.
    worst = {}
    for e in range(2, 9):
        for l in range(2, 9):
            # Intersections inside each half of eight.
            for left in range(max(0, e+l-8), min(e, l)+1):
                for right in range(max(0, 12-e-l), min(10-e, 10-l)+1):
                    d = 10-left-right
                    worst[d] = max(worst.get(d, 0), e+10-l)
    assert worst == {d: 10+d for d in range(7)}
    print("joint replacements -> worst misses per 80", sorted(worst.items()))


def different_needs():
    # At eight permissions use complementary lists on X names 0..15.
    # Fill Y independently per arm. Positions 16..21 need only B.
    reports = []
    for window in (1, 2):
        protected = set(range(8)) if window == 1 else set(range(8, 16))
        target = set(range(16)) - protected
        joint = target | set(sorted(protected)[:2])
        misses = 0
        counts = []
        for cell, names, n in [
                (11, joint, 8), (10, set(range(16))-joint, 0),
                (1, set(range(16, 22)), 0), (0, set(range(22, 40)), 12)]:
            same = target if cell == 11 else set(sorted(names)[:n])
            counts.append(len(same) if window == 1 else len(names)-len(same))
            for i in names:
                b = window if i in same else 3-window
                misses += trace(window, b, i < 16, cell in (11, 1), i in protected)
        assert misses == 8
        reports.append(counts)
    assert reports == [[8, 0, 0, 12], [2, 6, 6, 6]]


def trace(a, b, x, y, grace, again=False):
    """Earliest deadline first. With grace break a possible tie for B."""
    pending = []
    for time in (1, 2, 3):
        if x and a == time:
            pending.append((a+int(grace), "A"))
        if y and (b == time or (again and time == b+1)):
            pending.append((time, "B"))
        if pending:
            pending.remove(min(pending, key=lambda job: (job[0], job[1] == "A")))
        if any(end <= time for end, _ in pending):
            return True
    assert not pending
    return False


def check():
    replacements()
    different_needs()
    for a in (1, 2):
        for b in (1, 2):
            for x in (False, True):
                for y in (False, True):
                    for grace in (False, True):
                        assert trace(a, b, x, y, grace) == (x and y and a == b and not grace)
    assert trace(1, 1, True, True, True, again=True)
    names = ("fixed", "window-specific", "draw before B schedules", "draw after B schedules")
    for name, curve, threshold in zip(names, public()+draw(), (11, 8, 7, 5)):
        assert all(l >= r for l, r in zip(curve, curve[1:]))
        k = next(i for i, risk in enumerate(curve) if risk < 6)
        assert k == threshold
        print(name, "k", k, "at k-1 and k per 40:", curve[k-1], curve[k])


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O so all checks execute.")
    check()
