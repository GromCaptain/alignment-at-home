# SPDX-License-Identifier: Apache-2.0
"""R003 r1. Test the coverage tradeoff on physical omission schedules."""
from functools import cache
from itertools import combinations, product


def gain(starts, last, a, b, credit_last=False):
    """Maximize a*credited requests - b*successes in unnormalized seed units.

    Before issuance the players see past attempts including retries. After
    issuance a successful read suffices, so fail the first if still possible.
    """
    nominal = (*starts[:-1], last)
    due = dict(zip(starts, [s+1 for s in nominal]))
    n = len(starts)
    mass = [a**i * b**(n-1-i) for i in range(n)]
    plans = tuple((i, tuple(x for x in nominal if x != t)) for i, t in enumerate(nominal))

    def issue(t, rows, spent):
        value = 0
        for i, plan in rows:
            # Run every remaining slot through the actual deadline.
            can_fail = not spent
            success = 0
            for slot in range(t, due[t]+1):
                if plan and plan[0] <= slot:
                    if can_fail:
                        can_fail = False
                    else:
                        success = 1
                        break
            value += mass[i]*(a*int(i < n-1 or credit_last) - b*success)
        return value

    @cache
    def wait_or_issue(t, rows, spent):
        if not rows or t > starts[-1]:
            return 0
        # The obstruction can condition on this attempt but not on the
        # pending private queue. Caller action occurs before that split.
        busy = tuple((i, plan) for i, plan in rows if plan and plan[0] <= t)
        idle = tuple(row for row in rows if row not in busy)
        done = tuple((i, plan[1:]) for i, plan in busy)
        after = wait_or_issue(t+1, done, spent)
        if not spent:
            after = max(after, wait_or_issue(t+1, busy, True))
        wait = wait_or_issue(t+1, idle, spent) + after
        return max(wait, issue(t, rows, spent)) if t in due else wait

    return wait_or_issue(starts[0], plans, False)


def grid():
    count = 0
    for n in range(2, 9):
        for gaps in product((1, 2), repeat=n-1):
            starts = [1]
            for gap in gaps:
                starts.append(starts[-1]+gap)
            for a, b in ((1, 4), (1, 3), (1, 2), (2, 3), (1, 1)):
                last = starts[-1]+1
                assert gain(starts, last, a, b) == 0
                # If we credit every plan, the final start after n-1 attempts
                # attains this positive gain. The extra credit is at most that.
                assert gain(starts, last, a, b, True) == a**n
                count += 1
    print("physical grids and broken controls", count)


def prefixes():
    # Exhaust every distribution over the first missing attempt on grids
    # containing the claimed optimum, pooling all continuations after n-1 attempts.
    for n, a, b in ((2, 1, 3), (3, 1, 3), (4, 1, 2), (5, 1, 2)):
        den = sum(a**i * b**(n-1-i) for i in range(n))
        best, opt, count = den*a, [], 0
        # Non-increasing ordinary prefix masses r[1],...,r[n-1].
        # Stars and bars, with n ordered nonnegative masses summing to den.
        for cuts in combinations(range(den+n-1), n-1):
            r = [den] + [den-v+i for i, v in enumerate(cuts)] + [0]
            pressure = max(a*x-b*y for x, y in zip(r, r[1:]))
            if pressure < best:
                best, opt = pressure, []
            if pressure == best:
                opt.append(r)
            count += 1
        assert best == a**n
        assert len(opt) == 1
        r = opt[0]
        assert [x-y for x, y in zip(r, r[1:])] == [a**i*b**(n-1-i) for i in range(n)]
        print("n, u, grid size, prefix masses over denominator", n, (a, b), count, r)

    # Last nominal time moved from 4 to 3. Issue at 1 and fail the first read.
    # A retry or a delayed planned read can now create an ambiguous receipt.
    attempts = []
    for omit in (1, 2, 3):
        x, y = [s for s in (1, 2, 3) if s != omit]
        attempts.append((x, x+1, max(y, x+2)))
    assert all(3 in row for row in attempts)
    assert sum(w for w, row in zip((9, 3, 1), attempts) if row[1] <= 2) == 4
    print("adjacent final time", attempts)


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run with assertions enabled")
    grid()
    prefixes()
