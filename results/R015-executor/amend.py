"""One calendar exchange after clearance. Exact finite author checks.

Original check by Codex via GromCaptain. SPDX-License-Identifier: Apache-2.0
"""
from fractions import Fraction
from itertools import combinations


def subsets(group, size):
    for members in combinations(sorted(group), size):
        yield frozenset(members)


G = frozenset(range(10))
F = frozenset(range(10, 16))
picks = tuple(subsets(G, 2))
replacements = frozenset((10, 11))


def reachable(joint, initial):
    """Collision sets on one date with at most one exchange inside the ten."""
    yield initial
    for old in initial:
        for new in joint - initial:
            yield initial - {old} | {new}


def hidden():
    # Identical eight collisions on both dates, with two hidden joint names.
    initial = F | {2, 3}
    seen = set()
    for extra in subsets(G - initial, 2):
        joint = initial | extra
        possible = list(reachable(joint, initial))
        assert len(possible) == 17 and set.union(set(), *possible) == joint
        seen.update(joint)
    assert seen == G | F
    after = initial - {2} | {0}
    assert not initial & {0, 1} and after & {0, 1} == {0}
    print("hidden: possible exposed successes", len(seen & G))


def guarantee():
    # The worst number of misses for an arm is attained by putting every
    # unprotected joint F in the eight collisions. The same eight fit both.
    totals = []
    for joint in subsets(G | F, 10):
        loss = 0
        for pair in picks:
            plan = G if pair & joint else (G - pair) | replacements
            assert len(plan) == 10 and (G & joint) <= plan
            loss += 2 * len(joint - plan)
        totals.append(Fraction(12) - Fraction(loss, len(picks)))
        # Default plus five fixed options, each used on both dates.
        if F <= joint:
            assert any(i not in joint for i in range(5))
    print("joint sets, pairs, minimum gain, minimizers:",
          len(totals), len(picks), min(totals), totals.count(min(totals)))
    assert (len(totals), min(totals), totals.count(min(totals))) == (
        8008, Fraction(4, 3), 210)


def ceiling():
    # Hard family. Positions with the same union size r are symmetric.
    # Enumerate distinct allocations to left only, right only and both.
    hard = tuple(subsets(G, 4))
    bounds = []
    for r in range(11):
        holes = frozenset(range(r))
        safe = sum(not (holes & group) for group in hard)
        pay = max(min(6, r - right) + min(6, r - left)
                  for left in range(r + 1) for right in range(r - left + 1))
        bounds.append(Fraction(safe * pay, len(hard)))
    print("upper bounds by union size:", *(str(x) for x in bounds))
    assert max(bounds) == Fraction(4, 3) and bounds.index(max(bounds)) == 2


def repair():
    # All six F collide on both dates. Fix the four joint G by symmetry.
    # Choose the amendment after the draw, including the no-change option.
    joint = F | {0, 1, 2, 3}
    starts = [F | pair for pair in subsets(joint & G, 2)]
    worst, checks = [], 0
    for early in starts:
        for late in starts:
            cuts = [(early, late)]
            cuts += [(new, late) for new in list(reachable(joint, early))[1:]]
            cuts += [(early, new) for new in list(reachable(joint, late))[1:]]
            total = 0
            for pair in picks:
                use = not pair & (early | late)
                plan = (G - pair) | replacements if use else G
                losses = []
                for dates in cuts:
                    loss = 0
                    for collisions in dates:
                        added = (collisions & G) - plan
                        assert len(added) <= 1
                        fixed = (plan - {10}) | added if added else plan
                        assert len(fixed) == 10 and (collisions & G) <= fixed
                        loss += len(collisions - fixed)
                    losses.append(loss)
                    checks += 1
                total += 12 - max(losses)
            worst.append(Fraction(total, len(picks)))
    print("amendment cases, minimum repaired gain:", checks, min(worst))
    assert (checks, min(worst)) == (53460, Fraction(4, 3))


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    hidden()
    guarantee()
    ceiling()
    repair()
