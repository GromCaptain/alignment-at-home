# SPDX-License-Identifier: Apache-2.0
"""Exact tests for restart summaries. Time starts at zero."""
from itertools import product, combinations_with_replacement
from math import comb


def plans(t, end):
    if t == end:
        yield ()
        return
    yield from plans(t+1, end)
    for f in range(t+1, end+1):
        for lane, effect in product(range(2), repeat=2):
            for tail in plans(f, end):
                yield ((t, f, lane, effect),) + tail


def direct(plan, first, d, j, k):
    """Insert every possible pause. Unproductive occupations still block."""
    at = {t: a for s, f, a, _ in plan for t in range(s, f)}
    for t, a, h in product(range(max(at, default=-1)+1), first, range(1, d+1)):
        u, box = (t+h, 1-a) if at.get(t) == a else (t, a)
        if at.get(u) == box:
            return False
        effects = sum(w for s, f, b, w in plan if f > t and
                      (s <= u or (b != box and s <= u+j)))
        if effects > k:
            return False
    return True


# Each lane stores an absolute embargo followed by K absolute thresholds,
# oldest productive obligation first. Zero means no constraint.
def empty(k):
    return ((0,)*(k+1),)*2


def join(states):
    return tuple(tuple(map(max, zip(*lane))) for lane in zip(*states))


def up(x, q):
    return ((x+q-1)//q)*q


def advance(state, job, first, d, j, q=1):
    s, f, a, w = job
    if s < max(state[a][0], state[a][1] if w else 0):
        return None
    out = list(state)
    if a in first:
        out[1-a] = (max(state[1-a][0], up(f+d, q)),) + state[1-a][1:]
    if w:
        out[a] = (state[a][0],) + state[a][2:] + (up(f+j+d*(a in first), q),)
    return tuple(out)


def run(state, jobs, first, d, j, q=1):
    for job in jobs:
        state = advance(state, job, first, d, j, q)
        if state is None:
            break
    return state


def canonical(state, c, duration=1):
    result = []
    for embargo, *row in state:
        floor = max(c, embargo)
        out = [floor]
        for x in row:
            t = max(floor, x)
            out.append(t)
            floor = t+duration
        result.append(tuple(out))
    return tuple(result)


def check_splits():
    prefixes = list(plans(0, 3))
    tails = list(plans(3, 5))
    checks = merges = 0
    for first, d, j, k in product([(0,), (0, 1)], (1, 2), (0, 2), (1, 2)):
        args = first, d, j
        alive = []
        for p in prefixes:
            st = run(empty(k), p, *args)
            assert (st is not None) == direct(p, *args, k)
            if st is None:
                continue
            alive.append(st)
            for w in tails:
                checks += 1
                expected = direct(p+w, *args, k)
                assert expected == (run(st, w, *args) is not None)
                assert expected == (run(canonical(st, 3), w, *args) is not None)
        union = join(alive)
        for w in tails:
            outcomes = [run(st, w, *args) for st in alive]
            wanted = None if None in outcomes else join(outcomes)
            assert run(union, w, *args) == wanted
            merges += 1
    print(checks, "prefix and continuation comparisons,", merges, "merged transitions")


def compression():
    checks = 0
    for k, s, b, loss in product(range(1, 5), (1, 2, 3), range(1, 10), range(4)):
        h = max(0, b-(k-1)*s)
        c = b+k*s
        q = loss+1
        codes = set()
        packing = set()
        for v in combinations_with_replacement(range(h+1), k):
            # Realize every vector with exactly K past productive jobs.
            ends = [c-b+i*s+x for i, x in enumerate(v)]
            if h == 0:
                ends = [c-(k-1-i)*s for i in range(k)]
            jobs = [(f-s, f, 0, 1) for f in ends]
            assert jobs[-1][1] <= c and jobs[0][0] >= 0
            st = run(empty(k), jobs, (0,), b, 0)
            starts = canonical(st, c, s)[0][1:]
            assert tuple(x-c-i*s for i, x in enumerate(starts)) == v
            code = tuple(min(h, x//q*q+loss) for x in v)
            assert all(x <= y <= x+loss for x, y in zip(v, code))
            codes.add(code)
            if all(x % q == 0 for x in v):
                packing.add(v)
            checks += 1
        assert len(packing) == len(codes) == comb(h//q+k, k)
    print(checks, "realized thresholds and quantizations")


def repeated():
    # Keep absolute grid deadlines through two losses. Compare with
    # directly rounding the exact state on the same actual history.
    checks = 0
    for first, d, j, k, q in product([(0,), (0, 1)], (1, 2), (0, 1), (1, 2), (2, 3)):
        for jobs in plans(0, 4):
            exact = rounded = empty(k)
            for job in jobs:
                rounded = advance(rounded, job, first, d, j, q)
                if rounded is None:
                    break
                exact = advance(exact, job, first, d, j)
                assert exact is not None
                assert rounded == tuple(tuple(up(x, q) for x in lane) for lane in exact)
                assert all(up(x, q) == x for lane in rounded for x in lane)
                checks += 1
    print(checks, "accepted grid transitions")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    check_splits()
    compression()
    repeated()
