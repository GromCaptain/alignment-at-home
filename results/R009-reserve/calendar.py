# SPDX-License-Identifier: Apache-2.0
"""Admission calendars, exact repair and counterfactual stop checks."""
from itertools import product
from pathlib import Path
from statistics import mean, stdev
import runpy


# Offers (start, exclusive finish, allowed addresses). A plan fixes one
# address per retained interval. First probe may be any member of first.
def earliest(tail, a, first, d, k, lag):
    t = 0
    if tail:
        _, f, b = tail[-1]
        t = f + (d if b in first and b != a else 0)
    same = [f for _, f, b in tail if b == a]
    if k and len(same) >= k:
        t = max(t, same[-k] + lag + (d if a in first else 0))
    return t


def allowed(tail, job, *contract):
    return job[0] >= earliest(tail, job[2], *contract)


def memory(tail, width):
    keep = []
    for j in reversed(tail):
        if sum(b == j[2] for _, _, b in keep) < width:
            keep.append(j)
    return tuple(reversed(keep))


def trim(offers, first, d, k, lag):
    """Max retained count. k=None means receipt only."""
    width = k or 1
    dp = {(): ()}
    for s, f, choices in offers:
        # Forget jobs whose latest possible retry has passed.
        new = {}
        for tail, plan in dp.items():
            tail = tuple(j for j in tail if j[1]+d+lag > s)
            for a in ('', *choices):
                j = (s, f, a)
                if a and not allowed(tail, j, first, d, k, lag):
                    continue
                v = plan + ((j,) if a else ())
                key = memory(tail + ((j,) if a else ()), width)
                if key not in new or len(v) > len(new[key]):
                    new[key] = v
        dp = new
    return max(dp.values(), key=len)


def delay(plan, first, d, k, lag):
    """Earliest safe starts with fixed order, durations and addresses."""
    out = []
    for s, f, a in plan:
        t = max(s, earliest(out, a, first, d, k, lag))
        out.append((t, t+f-s, a))
    return out


def stops(plan, first, d, k, lag):
    """Direct stop insertion, including idle ticks. Time starts at zero."""
    at = {t: a for s, f, a in plan for t in range(s, f)}
    assert len(at) == sum(f-s for s, f, _ in plan)
    for t in range(max(at, default=-1)+1):
        for a in first:
            for h in range(1, d+1):
                u, box = t, a
                if at.get(t) == a:
                    u, box = t+h, ('R' if a == 'L' else 'L')
                if at.get(u) == box:
                    return False
                late = sum(f > t and (s <= u or (s <= u+lag and b != box))
                           for s, f, b in plan)
                if k and late > k:
                    return False
    return True


def controls():
    checked = 0
    for gaps in product((0, 1, 3), repeat=2):
        s = 1+gaps[0]
        u = s+2+gaps[1]
        times = [(0, 1), (s, s+2), (u, u+1)]
        for first, d, k, lag in product(('L', 'LR'), (1, 2, 4), (None, 1, 2, 3), (0, 2)):
            legal = {}
            for letters in product(('', 'L', 'R'), repeat=3):
                p = [(s, f, a) for (s, f), a in zip(times, letters) if a]
                ok = stops(p, first, d, k, lag)
                assert ok == all(allowed(p[:i], j, first, d, k, lag)
                                 for i, j in enumerate(p))
                legal[letters] = ok
                assert stops(delay(p, first, d, k, lag), first, d, k, lag)
                checked += 1
            for choices in product(('L', 'R', 'LR'), repeat=3):
                offers = [(s, f, a) for (s, f), a in zip(times, choices)]
                opt = max(sum(bool(x) for x in w) for w, ok in legal.items()
                          if ok and all(x in c for x, c in zip(w, choices)))
                assert len(trim(offers, first, d, k, lag)) == opt
            # Every safe delayed triple in a small box must dominate delay().
            for letters in product('LR', repeat=3):
                p = [(s, f, a) for (s, f), a in zip(times, letters)]
                early = delay(p, first, d, k, lag)
                for shifts in product(range(3), repeat=3):
                    v = [(s+x, f+x, a) for (s, f, a), x in zip(p, shifts)]
                    if all(i[1] <= j[0] for i, j in zip(v, v[1:])) and stops(v, first, d, k, lag):
                        assert all(i[0] <= j[0] for i, j in zip(early, v))
    print(checked, "direct calendar checks")


def estimate(xs):
    return f"{mean(xs):.2f} ({stdev(xs)/len(xs)**0.5:.2f})"


def main():
    controls()
    sim = runpy.run_path(str(Path(__file__).with_name('queues') / 'study.py'))
    # All contracts see identical full4 job offers. Exclude the unfinished
    # tail before optimization. No replanning of ordinary grants or arrivals.
    contracts = [('L', 8, None), ('L', 8, 2), ('L', 8, 1),
                 ('LR', 8, None), ('LR', 8, 2), ('LR', 8, 1),
                 ('L', 2, 1), ('LR', 2, 1)]
    contracts = [(a, d, k, 0) for a, d, k in contracts] + [
        (a, 8, k, lag) for a, k, lag in product(("L", "LR"), (1, 2), (2, 8))]
    for group in (1, 4):
        rows = {c: [] for c in contracts}
        counts = []
        for seed in range(256, 384):
            jobs, end = sim['workload'](4, group, seed)
            starts = sim['simulate'](jobs, 4, end, 8, 'full4')[2]
            offers = [(s, f, 'LR'[i % 2]) for s, i, j, _, f in starts if f <= end]
            flex = [(s, f, 'LR' if j % 2 else a)
                    for (s, i, j, _, f), (_, _, a) in zip(
                        (x for x in starts if x[4] <= end), offers, strict=True)]
            counts.append(len(offers))
            for c in contracts:
                kept = trim(offers, *c)
                routed = trim(flex, *c)
                later = delay(offers, *c)
                for p in (kept, routed, later):
                    assert all(allowed(p[:i], job, *c) for i, job in enumerate(p))
                fixed = len(kept)
                moved = sum(f <= end for _, f, _ in later)
                rows[c].append((fixed, len(routed), moved,
                                len(routed)-fixed, moved-fixed))
        print("group", group, "offered", estimate(counts))
        for c, data in rows.items():
            print(c, *map(estimate, zip(*data)))


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    main()
