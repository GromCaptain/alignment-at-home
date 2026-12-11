# SPDX-License-Identifier: Apache-2.0
"""Minimum number of ordinary primary replies at zero error, one lost relay."""
from itertools import product
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import routes as r


def threshold(n, edges, b):
    """Return max silent edges and a tightest induced-set bound, or a negative cap."""
    r.validate(n, edges, b)
    bounds = [(min(len(edges), b), ())]
    for W in r.subsets(range(n)):
        if len(W) >= 2:
            e = sum(W.issuperset(edge) for edge in edges)
            bounds.append(((b*len(W)-e)//(len(W)-1), tuple(sorted(W))))
    return min(bounds)


def build(n, edges, b, s):
    """Maximum matching of workers to primary relay slots. Unmatched workers poll silently."""
    k = b-s
    match = {}

    def add(i, visited):
        for v in edges[i]:
            for j in range(k):
                slot = v, j
                if slot in visited:
                    continue
                visited.add(slot)
                if slot not in match or add(match[slot], visited):
                    match[slot] = i
                    return True
        return False

    for i in range(len(edges)):
        add(i, set())
    assigned = {i: v for (v, _), i in match.items()}
    if len(assigned) < len(edges)-s:
        return None
    enabled = frozenset(sorted(assigned)[:len(edges)-s])
    return tuple(assigned[i] if i in enabled else a for i, (a, _) in enumerate(edges)), enabled


def verify(n, edges, b, primary, enabled):
    """Replay no loss and each loss. Ordinary backup contacts are silent."""
    assert all(v in edge for v, edge in zip(primary, edges, strict=True))
    for f, command in product(range(-1,n), range(3)):
        extra = returns = 0
        for i, (a, c) in enumerate(edges):
            first = primary[i]
            answer = command if first != f and (command or i in enabled) else None
            if answer is None:
                extra += 1
                second = c if a == first else a
                if second != f and command:
                    answer = command
            returns += answer is not None
            assert (answer if answer is not None else 0) == command
        assert extra <= b
        if not command:
            assert returns + extra == len(edges)


def brute(n, edges):
    """Best peak by number of silent workers. Enumerate silence or either live endpoint."""
    m = len(edges)
    best = [m+1]*(m+1)
    for choices in product(*[(None, a, b) for a,b in edges]):
        s = choices.count(None)
        peak = s + max(choices.count(f) for f in range(n))
        best[s] = min(best[s], peak)
    return best


def main():
    checks = 0
    for n in range(1,5):
        for E in r.subsets(r.clique(n)):
            edges = sorted(E)
            best = brute(n, edges)
            for b in range(len(edges)+1):
                cap, witness = threshold(n, edges, b)
                for s in range(min(b, len(edges))+1):
                    plan = build(n, edges, b, s)
                    assert (s <= cap) == (best[s] <= b) == (plan is not None)
                    if plan is not None:
                        verify(n, edges, b, *plan)
                    checks += 1
    print("hybrid cases", checks)
    for n, edges, name in [(6, r.clique(6), "K6"), (8, r.bipartite(4), "K4,4"),
                           (8, r.clique(5)+[(4,5),(5,6),(6,7)], "clique with tail")]:
        pulses = []
        for b in range(len(edges)+1):
            s, W = threshold(n, edges, b)
            if s >= 0:
                plan = build(n, edges, b, s)
                verify(n, edges, b, *plan)
                if s < min(len(edges), b):
                    assert len(W) >= 2 and build(n, edges, b, s+1) is None
            pulses.append(len(edges)-s if s >= 0 else "-")
        print(name, *pulses)


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O.")
    main()
