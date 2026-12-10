"""Exact maximum for independent event chains linked by threshold effects.
Python 3.10+ standard library. Run python -I lanes.py with trusted siblings
thresholds.py and width.py for comparisons. SPDX-License-Identifier: Apache-2.0
"""
from bisect import bisect_left
from itertools import combinations, product
from pathlib import Path
from random import Random
import runpy


def domains(chains, probes, past, future):
    """Keep (early length, finishable length) once per attainable probe count."""
    result = []
    for lane in chains:
        lo = max((i + 1 for i, v in enumerate(lane) if v in past), default=0)
        hi = min((i for i, v in enumerate(lane) if v in future), default=len(lane))
        if lo > hi:
            raise ValueError("inconsistent cut facts on a chain")
        stops = [i for i, v in enumerate(lane) if v in probes]
        starts = [lo] + [i + 1 for i in stops if lo <= i < hi]
        stops.append(len(lane))
        result.append([(k, stops[bisect_left(stops, k)]) for k in starts])
    return result


def min_degree(n, scopes):
    """A deterministic heuristic. Fill a clique on the remaining neighbors."""
    graph = {i: set() for i in range(n)}
    for scope in scopes:
        for i, j in combinations(scope, 2):
            graph[i].add(j)
            graph[j].add(i)
    order = []
    while graph:
        i = min(graph, key=lambda x: (len(graph[x]), x))
        neighbors = graph.pop(i)
        for j in neighbors:
            graph[j].update(neighbors - {j})
            graph[j].remove(i)
        order.append(i)
    return order


def assignments(scope, sizes):
    return product(*(range(sizes[i]) for i in scope))


def add_rule(tables, rule, where, states, sizes):
    weight, t, votes = rule
    by_lane = {}
    for v in votes:
        i, pos = where[v]
        by_lane.setdefault(i, []).append(pos)
    scope = tuple(sorted(by_lane))
    # Multiple votes of the same rule may lie in one lane.
    counts = []
    for i in scope:
        positions = sorted(by_lane[i])
        counts.append([(bisect_left(positions, k), bisect_left(positions, end))
                       for k, end in states[i]])
    table = tables.setdefault(scope, {})
    for key in assignments(scope, sizes):
        early = final = 0
        for lookup, choice in zip(counts, key):
            a, b = lookup[choice]
            early += a
            final += b
        table[key] = table.get(key, 0) + (weight if early < t <= final else 0)


def eliminate(tables, sizes, order):
    """Bucket elimination with traceback. A scalar carries completed components."""
    rank = {i: j for j, i in enumerate(order)}
    buckets = {i: [] for i in order}
    for scope, table in tables.items():
        buckets[min(scope, key=rank.get)].append((scope, table))
    tables.clear()
    trace = []
    best = width = visits = 0
    for i in order:
        factors = buckets.pop(i)
        rest = tuple(sorted({j for scope, _ in factors for j in scope} - {i}))
        width = max(width, len(rest))
        index = {v: j for j, v in enumerate(rest + (i,))}
        terms = [(tuple(index[v] for v in scope), table) for scope, table in factors]
        message, choice = {}, {}
        for key in assignments(rest, sizes):
            for x in range(sizes[i]):
                point = key + (x,)
                value = sum(table[tuple(point[j] for j in slots)] for slots, table in terms)
                visits += 1
                if key not in message or value > message[key]:
                    message[key], choice[key] = value, x
        trace.append((i, rest, choice))
        if rest:
            buckets[min(rest, key=rank.get)].append((rest, message))
        else:
            best += message[()]
    chosen = {}
    for i, rest, choice in reversed(trace):
        chosen[i] = choice[tuple(chosen[j] for j in rest)]
    return best, chosen, width, visits


def replay(chains, probes, rules, weights, prefixes):
    """Execute the prefixes, then each suffix up to its first failed probe."""
    early, finished = set(), set()
    for lane, k in zip(chains, prefixes):
        early.update(lane[:k])
        for v in lane[k:]:
            if v in probes:
                break
            finished.add(v)
    final = early | finished
    value = sum(w for v, w in weights.items() if v in finished)
    for w, t, votes in rules:
        if sum(v in early for v in votes) < t <= sum(v in final for v in votes):
            value += w
    return value, early


def solve(chains, probes, rules, weights=None, past=(), future=(), order=None):
    """Return exact value, one maximizing vector of prefix lengths and diagnostics.

    Every event occurs once in one chain. No cross-chain precedence. Rules are
    (weight, threshold, distinct vote names). Votes can be shared across rules.
    weights maps event names to additional direct charges. All charges add.
    past and future constrain the cut only. order permutes zero-based lane IDs.
    """
    chains = [tuple(lane) for lane in chains]
    probes, past, future = set(probes), set(past), set(future)
    weights = {} if weights is None else weights
    rules = [(w, t, tuple(vs)) for w, t, vs in rules]
    where = {}
    for i, lane in enumerate(chains):
        for j, v in enumerate(lane):
            if not isinstance(v, str) or v in where:
                raise ValueError("event names must be distinct strings")
            where[v] = i, j
    if not (probes | past | future) <= where.keys():
        raise ValueError("unknown probe or cut fact")
    factors = rules + [(w, 1, (v,)) for v, w in weights.items()]
    for w, t, vs in factors:
        if type(w) is not int or w < 0 or type(t) is not int or not 1 <= t <= len(vs):
            raise ValueError("invalid weight or threshold")
        if len(set(vs)) != len(vs) or any(v not in where or v in probes for v in vs):
            raise ValueError("repeated, unknown or probe vote")
    states = domains(chains, probes, past, future)
    sizes = list(map(len, states))
    tables = {}
    for rule in factors:
        add_rule(tables, rule, where, states, sizes)
    order = min_degree(len(chains), tables) if order is None else list(order)
    if sorted(order) != list(range(len(chains))) or any(type(i) is not int for i in order):
        raise ValueError("order must permute the lane indices")
    value, choices, width, visits = eliminate(tables, sizes, order)
    prefixes = [states[i][choices[i]][0] for i in range(len(chains))]
    actual, early = replay(chains, probes, rules, weights, prefixes)
    if actual != value or not past <= early or early & future:
        raise AssertionError("invalid maximizing cut")
    return dict(value=value, prefixes=prefixes, order=order, width=width,
                sizes=sizes, visits=visits)


def private_case(api, vertices, edges):
    chains, rules = api["private_votes"](vertices, edges)
    votes = {v for _, _, pair in rules for v in pair}
    probes = {v for lane in chains for v in lane} - votes
    return chains, probes, rules


def checks(api):
    vertices = range(3)
    pairs = list(combinations(vertices, 2))
    for mask in range(8):
        edges = [e for j, e in enumerate(pairs) if mask >> j & 1]
        chains, probes, rules = private_case(api, vertices, edges)
        answer = solve(chains, probes, rules)
        assert answer["value"] == api["chain_oracle"](chains, rules)
    print("private vote oracle comparisons", 8)

    rng = Random(6061)
    for _ in range(240):
        chains = [[f"{i}.{j}" for j in range(rng.randrange(4))] for i in range(rng.randrange(4))]
        events = [v for lane in chains for v in lane]
        probes = {v for v in events if rng.randrange(3) == 0}
        votes = [v for v in events if v not in probes]
        weights = {v: rng.randrange(4) for v in votes if rng.randrange(2)}
        rules = []
        for _ in range(rng.randrange(6)):
            if votes:
                vs = rng.sample(votes, rng.randint(1, len(votes)))
                rules.append((rng.randrange(5), rng.randint(1, len(vs)), vs))
        before, past, future = [], [], []
        for lane in chains:
            before.extend(zip(lane, lane[1:]))
            gap = rng.randrange(len(lane)+1)
            for j, v in enumerate(lane):
                if rng.randrange(3) == 0:
                    (past if j < gap else future).append(v)
        direct = api["brute"](weights, before, probes, rules, past, future)
        for order in (None, reversed(range(len(chains)))):
            assert solve(chains, probes, rules, weights, past, future, order)["value"] == direct
    print("mixed brute comparisons", 240, "in two orders")
    try:
        solve(["ab"], [], [], past="b", future="a")
    except ValueError:
        pass
    else:
        raise AssertionError("accepted inconsistent cut facts")


def triangle_ring(api):
    # Spine 0,...,50. Each consecutive pair shares a triangle with a private
    # third vertex. Close with the extra edge (0,50).
    k = 50
    edges = [(0, k)]
    for i in range(k):
        edges.extend([(i, i+1), (i, k+1+i), (i+1, k+1+i)])
    data = private_case(api, range(2*k+1), edges)
    ans = solve(*data)
    expected = (2*k+1)*(2*len(edges)+1) + 2*k+1
    assert ans["value"] == expected and ans["width"] == 2 and max(ans["sizes"]) == 3
    print("triangle ring: votes and probes", sum(map(len, data[0])), "IDs", len(data[2]))
    print("value", ans["value"], "width", ans["width"], "visits", ans["visits"])
    print("first ten prefix lengths", ans["prefixes"][:10])
    return ans


def strip():
    # Five rows, 32 columns. Read column by column. Each three-vote rule
    # joins one vertical pair to the top of the adjacent pair on its right.
    height, columns = 5, 32
    chains = [[f"{i}{s}" for s in "apbqc"] for i in range(height*columns)]
    probes = {lane[j] for lane in chains for j in (1, 3)}
    rules = []
    for col in range(columns-1):
        for row in range(height-1):
            i = height*col + row
            for j, t in enumerate((1, 2, 3)):
                votes = (chains[i][2*j], chains[i+1][(2*j+2) % 6],
                         chains[i+height][(2*j+4) % 6])
                rules.append((1+(col+row+j) % 5, t, votes))
    weights = {lane[2]: 1 for lane in chains}
    past = {chains[i][1] for i in range(0, len(chains), 13)}
    future = {chains[i][3] for i in range(0, len(chains), 17)}
    for label, a, b in [("unknown", (), ()), ("observed", past, future)]:
        answers = [solve(chains, probes, rules, weights, a, b, order)
                   for order in (range(len(chains)), reversed(range(len(chains))))]
        assert answers[0]["value"] == answers[1]["value"]
        print("strip", label, [(x["value"], x["width"], x["visits"]) for x in answers])


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O")
    trusted = runpy.run_path(str(Path(__file__).with_name("thresholds.py")))
    checks(trusted)
    triangle_ring(trusted)
    strip()
