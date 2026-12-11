# SPDX-License-Identifier: Apache-2.0
"""One possible update. Exact schedule construction and finite adversarial tests."""
from fractions import Fraction as Q
from functools import lru_cache
from itertools import combinations, product


def windows(T):
    return [(t, d) for d in range(1, T+1) for t in range(1, d+1)]


def schedule(W, F):
    """Contract the right endpoints, then hit by earliest deadline."""
    assert F >= 0 and W and all(1 <= t <= d for t, d in W)
    points, packing = [], []
    for t, d in sorted(W, key=lambda w: w[1]):
        if d-t < F:
            return None
        if not points or t > points[-1]:
            points.append(d-F)
            packing.append((t, d))
    return points, packing


def optimum(k, r, B, alpha):
    """Best minimum success at a fixed ordinary error allowance, reliable reads."""
    assert k >= 1 and r >= 1 and B >= 0 and 0 <= alpha <= 1
    if B >= k:
        return Q(1), Q(0)
    x = min(Q(alpha), Q(r*(k-B), 1+k*(r-1)))
    return (B+x/r)/k, x


def lottery(points, r, B, alpha):
    """Yield (mass, check slots, optional guessed switch slot and command)."""
    k = len(points)
    p, x = optimum(k, r, B, alpha)
    if p == 0 or B >= k or x == 0:
        choices = list(combinations(points, min(B, k)))
        for checks in choices:
            yield Q(1, len(choices)), checks, None
        return
    # Fill check marginals from the left. Fill guess marginals from the right.
    j = int(B/p)
    y = B-j*p
    early, pivot = points[:j], points[j]
    g = r*(p-y)
    assert 0 <= y and 0 <= g and y+g <= 1
    modes = [(1-x, None)]
    for i, t in enumerate(points[j:], start=j):
        modes.extend(((g/r if i == j else p), (t, c)) for c in range(1, r+1))
    # If a late guess and a pivot check must coexist, place check mass first
    # on the no-guess mode, then on later guesses. Never check and guess at j.
    left = y
    for mass, guess in modes:
        both = min(left, mass) if guess is None or guess[0] != pivot else Q(0)
        left -= both
        for amt, include in ((both, True), (mass-both, False)):
            if not amt:
                continue
            subsets = list(combinations(early, B-int(include)))
            assert subsets and amt > 0
            for S in subsets:
                checks = S+(pivot,) if include else S
                assert guess is None or all(t < guess[0] for t in checks)
                yield amt/len(subsets), checks, guess
    assert left == 0


def actual(T, checks, guess, t, c):
    """Commit one slow writer's action per slot. Passive input stays stale."""
    rows, target = [], 0
    for u in range(1, T+1):
        if not target:
            if u in checks and u >= t:
                target = c
            elif guess and u == guess[0]:
                target = guess[1]
        rows.append(target)
    return rows


def passed(rows, t, d, c):
    if not c:
        return not any(rows)
    return any(rows == [0]*(s-1)+[c]*(len(rows)-s+1) for s in range(t, d+1))


def check_lottery(W, r, B, alpha):
    points, pack = schedule(W, 0)
    p, x = optimum(len(points), r, B, alpha)
    design = list(lottery(points, r, B, alpha))
    assert sum(w for w, _, _ in design) == 1
    assert all(w > 0 and len(P) <= B for w, P, _ in design)
    T = max(d for t, d in W)+1
    def score(t, d, c):
        return sum(w for w, P, a in design if passed(actual(T, P, a, t, c), t, d, c))
    assert 1-score(T+1, T+1, 0) == x <= alpha
    assert min(score(t, d, c) for t, d in W for c in range(1, r+1)) == p
    assert all(d < u for (_, d), (u, _) in zip(pack, pack[1:]))


def enumerate_paths(T, r, B):
    """Brute force no-change tapes, including reversals and checks after a guess."""
    for n in range(min(B, T)+1):
        for P in combinations(range(1, T+1), n):
            for tape in product(range(r+1), repeat=T):
                yield P, tape


def direct_upper(W, r, B):
    """After first informative read, allow perfect immediate implementation."""
    _, pack = schedule(W, 0)
    k = len(pack)
    total = 0
    for P, tape in enumerate_paths(max(d for _, d in W), r, B):
        hits = extra = last = 0
        for i, (t, d) in enumerate(pack):
            learned = min((u for u in P if u >= t), default=len(tape)+1)
            for c in range(1, r+1):
                rows = list(tape[:learned-1]) + [c]*(len(tape)+1-learned)
                ok = passed(rows, t, d, c)
                hits += ok
                extra += ok and learned > d
                last += ok and i == k-1
        assert extra <= int(any(tape))
        assert hits <= r*B+extra
        assert last <= (1 if extra else r)
        total += 1
    return total


def adaptive_cost(W, F):
    """Minimax recursion on actual slots, without shrinking or packing intervals."""
    @lru_cache(None)
    def visit(u, left, failures):
        if not left:
            return 0
        if any(d < u for _, d in left):
            return float("inf")
        wait = visit(u+1, left, failures)
        success = visit(u+1, tuple(w for w in left if w[0] > u), failures)
        fail = visit(u+1, left, failures-1) if failures else 0
        return min(wait, 1+max(success, fail))
    return visit(1, tuple(W), F)


def robust(W, F):
    plan = schedule(W, F)
    optimum = adaptive_cost(W, F)
    if plan is None:
        assert optimum == float("inf")
        return 0
    points, pack = plan
    k = len(points)
    assert optimum == k+F and len(pack) == k
    assert all(d-F < u for (_, d), (u, _) in zip(pack, pack[1:]))
    count = 0
    for f in range(F+1):
        for misses in combinations(range(1, k+F+1), f):
            use = end = 0
            replies = []
            for t in points:
                end = max(t, end+1)
                use += 1
                while use in misses:
                    end += 1
                    use += 1
                replies.append(end)
                assert t <= end <= t+F
            assert use <= k+F
            assert all(any(t <= s <= d for s in replies) for t, d in W)
            count += 1
    return count


def two_writers():
    """A read before publication and a read at commit have different meanings."""
    for c in (0, 1, 2):
        # A queued ordinary action has an authentic reply when admitted in slot 1.
        # The authority may change the target immediately before slot 2.
        expected = [0, c, c]
        fast = expected[:]
        stale = [0, 0, c]
        for policy, checks, guess in [
                ("local", (), None), ("earlier", (1,), None),
                ("current", (2,), None), ("guess hold", (), (2, 1))]:
            slow = actual(3, checks, guess, 2, c)
            # Passive dissemination catches up before slot 3.
            slow[2] = stale[2]
            committed = list(zip(fast, slow, strict=True))
            ok = committed == list(zip(expected, expected, strict=True))
            if policy == "current":
                assert ok
            elif policy == "guess hold":
                assert ok == (c == 1)
            else:
                assert slow == stale and ok == (c == 0)
            print(policy, c, committed, ok)


def hostile(W, F):
    """Perfect ordinary service. Check the deadline attack and all retry tapes."""
    plan = schedule(W, F)
    if plan is None:
        assert any(d-t+1 <= F for t, d in W)
        return 0
    points, pack = plan
    k = len(points)
    T = max(d for _, d in W)
    cases = 0
    for B in range(k+F+1):
        quota = max(0, B-F)
        # Follow a no-failure tape until its first relevant attempt. Even
        # granting immediate retries after that, how many witnesses can pass?
        for P, _ in enumerate_paths(T, 0, B):
            possible = 0
            for t, d in pack:
                first = next((i for i, u in enumerate(P) if u >= t), None)
                if first is not None and P[first]+F <= d and first+1+F <= B:
                    possible += 1
            assert possible <= quota
        # On each selected subset, score the worst tape separately. This
        # even allows the failures to depend on the complete hidden subset.
        sets = list(combinations(points, quota))
        hits = [0]*len(W)
        for S in sets:
            forced = set(range(len(W)))
            for f in range(min(B, F)+1):
                for bad in combinations(range(1, B+1), f):
                    success = set()
                    tasks = list(S)
                    used = 0
                    for u in range(1, T+1):
                        if tasks and u >= tasks[0]:
                            used += 1
                            if used not in bad:
                                tasks.pop(0)
                                success.update(i for i, (t, d) in enumerate(W) if t <= u <= d)
                    assert not tasks and used <= B
                    forced.intersection_update(success)
            for i in forced:
                hits[i] += 1
        assert Q(min(hits), len(sets)) == Q(quota, k)
        cases += 1
    return cases


def fixed(lengths, F):
    """One read. Disjoint windows. Price every fixed set of unavailable slots."""
    assert min(lengths) > F
    p = 1/sum(Q(n, n-F) for n in lengths)
    assert sum(n*p/(n-F) for n in lengths) == 1
    start = 1
    for n in lengths:
        slots = range(start, start+n)
        # Failures outside the targeted window cannot reduce its success.
        masks = list(combinations(slots, F))
        assert all(sum(p/(n-F) for u in slots if u not in bad) == p for bad in masks)
        # Adverse lottery over the target and a uniform mask in that window.
        for u in slots:
            assert n*p/(n-F)*Q(sum(u not in bad for bad in masks), len(masks)) == p
        start += n
    return p


@lru_cache(None)
def caller(k, left, visible):
    """Worst hit chance if the caller must select one of k remaining points."""
    if left == 0 or left == k:
        return Q(left, k)
    hit = Q(left, k)
    after_hit = caller(k-1, left-1, visible)
    after_miss = caller(k-1, left, visible)
    if visible:
        return hit*min(1, after_hit)+(1-hit)*min(0, after_miss)
    return min(hit, hit*after_hit+(1-hit)*after_miss)


def main():
    two_writers()
    decisions = 0
    for k in range(1, 41):
        for b in range(k+1):
            assert caller(k, b, False) == Q(b, k)
            assert caller(k, b, True) == int(k == b)
            decisions += 1
    print("forced choices, hidden and visible current selection", decisions)
    families = games = runs = paths = designs = active = 0
    pool = windows(4)
    for size in range(1, len(pool)+1):
        for W in combinations(pool, size):
            families += 1
            for F in range(4):
                runs += robust(W, F)
                active += hostile(W, F)
                games += 1
            for r, B, alpha in product((1, 2), range(5), (Q(0), Q(1, 4), Q(1))):
                check_lottery(W, r, B, alpha)
                designs += 1
    print("families, adaptive games, failure tapes", families, games, runs)
    print("scarce budgets with feasible shortened windows", active)
    examples = 0
    for n in range(1, 5):
        for lengths in product(range(1, 6), repeat=n):
            for F in range(min(lengths)):
                fixed(lengths, F)
                examples += 1
    print("fixed-slot games", examples, "lengths 2 and 3, one outage", fixed([2, 3], 1))
    print("lotteries on overlapping windows", designs)
    for T in range(1, 6):
        for g in range(T):
            W = [(t, min(t+g, T)) for t in range(1, T+1)]
            for r, B in product((1, 2, 3), range(T+1)):
                paths += direct_upper(W, r, B)
    print("ordinary tapes and check sets", paths)
    extra = 0
    for k in range(1, 10):
        W = [(i, i) for i in range(1, k+1)]
        for r, B, alpha in product((1, 2, 4), range(k+1), (Q(0), Q(1, 5), Q(2, 3), Q(1))):
            check_lottery(W, r, B, alpha)
            extra += 1
    print("larger lottery tests", extra)
    W = [(t, t+2) for t in range(1, 13)]
    print("12 possible starts, two slots of grace")
    for F in range(4):
        plan = schedule(W, F)
        print("failures", F, "budget", len(plan[0])+F if plan else "impossible",
              "points", plan[0] if plan else [])
    for a in (Q(0), Q(1,5), Q(2,5), Q(1)):
        p, x = optimum(4, 2, 3, a)
        print("allowance", a, "success", p, "ordinary error", x)


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O.")
    main()
