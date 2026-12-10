# SPDX-License-Identifier: Apache-2.0
"""R009 r1. Integer timing examples and checks, standard library only."""

from itertools import combinations, product
from math import inf


def band(u, v, lo, hi):
    """Bounds on time(v) minus time(u)."""
    return [(u, v, hi), (v, u, -lo)]


def close(edges):
    nodes = sorted({x for u, v, _ in edges for x in (u, v)})
    d = {(u, v): (0 if u == v else inf) for u, v in product(nodes, repeat=2)}
    for u, v, b in edges:
        d[u, v] = min(d[u, v], b)
    for w in nodes:
        for u, v in product(nodes, repeat=2):
            d[u, v] = min(d[u, v], d[u, w] + d[w, v])
    if any(d[u, u] < 0 for u in nodes):
        raise ValueError("inconsistent evidence")
    return d


def project(d, keep):
    return [(u, v, d[u, v]) for u, v in product(keep, repeat=2) if d[u, v] < inf]


def dominates(a, b):
    return all(x >= y for x, y in zip(a, b, strict=True))


def frontier(rows):
    # Cut is the last component.
    rows = {r for r in rows if r[-1] > 0}
    return frozenset(r for r in rows if not any(t != r and dominates(t, r) for t in rows))


def accepts(rows, g):
    return all(any(x >= y for x, y in zip(g, r, strict=True)) for r in rows)


def repeated():
    # A clock with bounded offset. Compare forgetting calibration at each
    # restart to keeping the reference and the old finish, eliminating cuts.
    edges = band("origin", "f", 9, 11)
    compact = edges
    prev = "f"
    local_lower = 0
    for i in range(1, 21):
        now = f"cut{i}"
        fresh = band("origin", now, 9+3*i, 11+3*i) + [(now, prev, 0)]
        edges += fresh
        small = close(compact + fresh)
        compact = project(small, ["origin", "f", now])
        d = close(edges)
        assert compact == project(d, ["origin", "f", now])
        local_lower -= d[now, prev]
        assert local_lower == i and -d[now, "f"] == 3*i-2
        prev = now
    try:
        close(edges + [(prev, "f", -1000)])
    except ValueError:
        pass
    else:
        raise AssertionError("contradiction accepted")
    print("20 cuts: elapsed lower bounds 20 after forgetting, 58 with projection")


def counters():
    checks = 0
    for lo in range(1, 5):
        for hi in range(lo, 7):
            counts = {0}
            first = {}
            for t in range(15):
                assert counts == set(range(t*lo, t*hi+1))
                for n in counts:
                    first.setdefault(n, t)
                counts = {n+j for n in counts for j in range(lo, hi+1)}
            for n, t in first.items():
                for h in range(1, 10):
                    assert (t >= h) == (n > hi*(h-1))
                    checks += 1
    print(checks, "counter comparisons")


P = ("p", "q", "c")


def correlated():
    edges = band("p", "q", -2, 2) + band("p", "c", 0, 4) + band("q", "c", 0, 4)
    rows = set()
    for origin in ("p", "q"):
        d = close(edges + band(origin, "f", -2, -2))
        rows.add(tuple(4 + d[p, "f"] for p in P))
    assert rows == {(2, 4, 2), (4, 2, 2)}
    merged = [tuple(map(max, zip(*rows)))]
    assert accepts(rows, (2, 2, 0)) and not accepts(merged, (2, 2, 0))
    for g in product(range(6), repeat=3):
        safe = all(max(a+g[0], b+g[1], g[2]) >= f+4
                   for a, b in product(range(-4, 1), repeat=2) if abs(a-b) <= 2
                   for f in (a-2, b-2))
        assert accepts(rows, g) == safe
    print("216 guards: separate rows pass (2,2,0), merged maxima reject")


def profiles():
    # Two past productive jobs on lane L, no others. K=2, L first,
    # D=2, J=4. Test shifts of packed L probes, an R embargo probe,
    # and internally safe mixed patterns. Time origin is c=0 by translation.
    checks = 0
    for s in (1, 2):
        domains, obligations = [], {"R": [], "L1": [], "L2": []}
        for ref in ("p", "q"):
            edges = (band("p", "c", 0, 3) + band("q", "c", 0, 3)
                     + band(ref, "v", -2, 0) + band("u", "v", s, s+2))
            d = close(edges)
            clocks = []
            for a, b, u, v in product(range(-3, 1), range(-3, 1),
                                      range(-9, 1), range(-5, 1)):
                t = dict(p=a, q=b, c=0, u=u, v=v)
                if all(t[y]-t[x] <= z for x, y, z in edges):
                    clocks.append(t)
            domains.extend(clocks)
            for label, finish, delay in [("R", "v", 2), ("L1", "u", 6),
                                          ("L2", "u", 6), ("L2", "v", 6-s)]:
                row = tuple(delay+d[p, finish] for p in P)
                assert all(d[p, finish] == max(t[finish]-t[p] for t in clocks) for p in P)
                assert any(all(t[finish]-t[p] == d[p, finish] for p in P) for t in clocks)
                obligations[label].append(row)
        reduced = {key: frontier(rows) for key, rows in obligations.items()}
        for key, rows in reduced.items():
            for r in rows:
                g = tuple(x-1 for x in r)
                assert not accepts(rows, g) and accepts(rows-{r}, g)
        # A pattern gives offsets of up to two productive L jobs and one
        # zero-weight R occupation. Internal gaps satisfy the calendar.
        for left, right in [((0,), ()), ((0, s), ()), ((), (0,)),
                            ((0, s+2), (2*s+4,)), ((s, 2*s), (0,))]:
            for g in product(range(7), repeat=3):
                tests = [(f"L{i+1}", v-i*s) for i, v in enumerate(left)]
                tests.extend(("R", v) for v in right)
                predicted = all(accepts(reduced[key], tuple(x+h for x in g))
                                for key, h in tests)
                safe = True
                for t in domains:
                    start = max(t[p]+h for p, h in zip(P, g))
                    if ((right and start+right[0] < t["v"]+2)
                            or (left and start+left[0] < t["u"]+6)
                            or (len(left) == 2 and start+left[1] < t["v"]+6)):
                        safe = False
                        break
                assert predicted == safe
                checks += 1
    print(checks, "shifted pattern comparisons")


def compression(d, h, loss):
    # One finish at the cut. Ages 0..h, d other references.
    b = loss + 1
    labels = [tuple(b+x for x in ages)+(b,) for ages in product(range(h+1), repeat=d)]
    families = {frozenset()}
    for r in labels:
        families.update([a | {r} for a in families
                         if all(not dominates(t, r) and not dominates(r, t) for t in a)])
    families.remove(frozenset())
    codes = set()
    for a in families:
        code = frontier(tuple(min(b+h, b+((x-b)//b)*b+loss) for x in r[:-1])+(b,)
                        for r in a)
        codes.add(code)
        for g in product(range(b+h+1), repeat=d+1):
            if accepts(a, g):
                assert accepts(code, tuple(x+loss for x in g))
            else:
                assert not accepts(code, g)
    packed = [a for a in families if all(x % b == 0 for r in a for x in r)]
    for a, other in combinations(packed, 2):
        x, y = next((x, y) for x, y in ((a, other), (other, a))
                    if any(not any(dominates(t, r) for t in y) for r in x))
        r = next(r for r in x if not any(dominates(t, r) for t in y))
        g = tuple(v-b for v in r)
        assert accepts(y, g) and not accepts(x, tuple(v+loss for v in g))
    assert len(codes) == len(packed)
    print("d, h, loss", d, h, loss, "minimum codes", len(codes))


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    repeated()
    counters()
    correlated()
    profiles()
    for args in [(2, 2, 0), (2, 2, 1), (3, 1, 0), (3, 1, 1)]:
        compression(*args)
