"""Threshold effects on a precedence graph. Exact for small mixed instances.
SPDX-License-Identifier: Apache-2.0
"""
from itertools import combinations, product
from pathlib import Path
import runpy

api = runpy.run_path(str(Path(__file__).with_name("width.py")))


def mixed(weights, before, probes, rules, past=(), future=()):
    """rules contains (weight, threshold, distinct vote event names).
    A vote event may contribute to several rules. weights counts direct effects.
    """
    before = list(before)
    probes, past, future = set(probes), set(past), set(future)
    rules = [(w, t, tuple(v)) for w, t, v in rules]
    events = dict(weights)
    for w, t, votes in rules:
        if type(w) is not int or w < 0 or type(t) is not int or not 1 <= t <= len(votes):
            raise ValueError("invalid rule")
        if len(set(votes)) != len(votes):
            raise ValueError("repeated vote event")
        for v in votes:
            events.setdefault(v, 0)
    down, known, required, _ = api["order"](events, before, probes, past, future)

    def options(w, t, votes):
        yield 0, set(), set()
        for winners in combinations(votes, t):
            early = set().union(*(required[v] for v in winners))
            for outside in combinations(votes, len(votes)-t+1):
                yield w, early, set(outside)

    best = -1
    for branch in product(*(options(*rule) for rule in rules)):
        early = known.union(*(e for _, e, _ in branch))
        outside = future.union(*(o for _, _, o in branch))
        if early & outside:
            continue
        direct = api["solve"](events, before, probes, early, outside)
        score = direct["value"] + sum(w for w, _, _ in branch)
        if score > best:
            best, cut = score, set(direct["early"])

    # Replay the winning cut in a topological order, cancelling a node if
    # a failed probe is an ancestor. Count physical threshold crossings once.
    assert known <= cut and not future & cut
    assert all(down[v] <= cut for v in cut)
    can_finish = {v for v in down if not (down[v] & (probes-cut))}
    actual = sum(weights[v] for v in weights if v in can_finish-cut)
    for w, t, votes in rules:
        if len(cut.intersection(votes)) < t <= len(can_finish.intersection(votes)):
            actual += w
    assert actual == best
    return best, sorted(cut)


def from_graph(vertices, edges):
    """Max-Cut reduction. Chains A,p,X,q,B. A and B have bonus weight M."""
    edges = list(edges)
    bonus = 2*len(edges)+1
    direct, before, probes, rules = {}, [], [], []
    for i in vertices:
        a, p, x, q, b = [letter+str(i) for letter in "ApxqB"]
        direct[a] = direct[b] = bonus
        before.extend([(a, p), (p, x), (x, q), (q, b)])
        probes.extend([p, q])
    for u, v in edges:
        for i, j in [(u, v), (v, u)]:
            rules.append((1, 2, ["x"+str(i), "A"+str(j)]))
    return direct, before, probes, rules


def private_votes(vertices, edges):
    """Same optimum with disjoint chains and two private votes per unit ID."""
    edges = list(edges)
    bonus = 2*len(edges)+1
    chains, rules = [], []
    for i in vertices:
        def block(prefix):
            events = []
            for j in range(bonus):
                pair = [f"{prefix}-{i}-{j}-{k}" for k in range(2)]
                rules.append((1, 2, pair))
                events.extend(pair)
            return events
        outgoing = [f"x-{i}-{j}" for j in vertices if (i, j) in edges or (j, i) in edges]
        incoming = [f"a-{j}-{i}" for j in vertices if (i, j) in edges or (j, i) in edges]
        rules.extend((1, 2, [x, "a"+x[1:]]) for x in outgoing)
        chains.append(block("A")+incoming+[f"p-{i}"]+outgoing+[f"q-{i}"]+block("B"))
    return chains, rules


def chain_oracle(chains, rules):
    """Enumerate every combination of prefix lengths using bit sets of IDs."""
    owner = {v: 1 << j for j, (_, _, pair) in enumerate(rules) for v in pair}
    assert len(owner) == 2*len(rules)
    assert sorted(owner) == sorted(v for lane in chains for v in lane if v in owner)
    def states(lane):
        for gap in range(len(lane)+1):
            seen = twice = pending = 0
            for j, v in enumerate(lane):
                if v not in owner:
                    if j >= gap:
                        break
                elif j < gap:
                    twice |= seen & owner[v]
                    seen |= owner[v]
                else:
                    pending |= owner[v]
                    twice |= seen & owner[v]
                    seen |= owner[v]
            yield seen, twice, pending
    best = 0
    for parts in product(*(states(lane) for lane in chains)):
        seen = twice = pending = 0
        for s, t, p in parts:
            twice |= t | (seen & s)
            seen |= s
            pending |= p
        best = max(best, (twice & pending).bit_count())
    return best


def brute(weights, before, probes, rules, past=(), future=()):
    # Enumerate before/after assignments. Propagate cancellation on individual
    # edges to a fixed point. No matching, threshold witnesses or closure code.
    nodes = set(weights) | set(probes) | set(past) | set(future)
    nodes.update(v for e in before for v in e)
    nodes.update(v for _, _, vs in rules for v in vs)
    best = -1
    for side in product((False, True), repeat=len(nodes)):
        cut = {v for v, early in zip(sorted(nodes), side) if early}
        if not set(past) <= cut or cut.intersection(future):
            continue
        if any(b in cut and a not in cut for a, b in before):
            continue
        cancelled = set(probes)-cut
        for _ in nodes:
            cancelled.update(b for a, b in before if a in cancelled)
        score = sum(w for v, w in weights.items() if v not in cancelled | cut)
        for w, t, votes in rules:
            if len(set(votes) & cut) < t <= len(set(votes)-cancelled):
                score += w
        best = max(best, score)
    return best


def check():
    pairs = list(combinations("apbc", 2))
    cases = 0
    for mask in range(1 << len(pairs)):
        edges = [e for j, e in enumerate(pairs) if mask >> j & 1]
        for t, u in product((1, 2, 3), (1, 2)):
            for past, future in [("", ""), ("a", "c")]:
                args = ({"a": 2, "c": 1}, edges, ["p"],
                        [(2, t, "abc"), (1, u, "bc")], past, future)
                assert mixed(*args)[0] == brute(*args)
                cases += 1
    print("mixed comparisons", cases)
    vertices = range(3)
    pairs = list(combinations(vertices, 2))
    for mask in range(8):
        edges = [e for j, e in enumerate(pairs) if mask >> j & 1]
        cut = max(sum(s[i] != s[j] for i, j in edges) for s in product((0, 1), repeat=3))
        args = from_graph(vertices, edges)
        expected = 3*(2*len(edges)+1)+cut
        assert mixed(*args)[0] == brute(*args) == expected
        assert chain_oracle(*private_votes(vertices, edges)) == expected
        print("graph", mask, "cut", cut, "late", expected)


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O")
    check()
