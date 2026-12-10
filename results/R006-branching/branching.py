"""Exact late weight for independent recursive delegation. Python 3.10+.
SPDX-License-Identifier: Apache-2.0
"""
from collections import defaultdict, deque
import json
import sys


def grammar(initial, before, after):
    """Compile the two phases. Rule numbers include the sorted switches last."""
    types = set(initial)
    rules = []
    for phase, entries in [("open/", ((u, 0, vs) for u, vs in before)),
                           ("closed/", after)]:
        for u, reward, vs in entries:
            if type(reward) is not int or reward < 0:
                raise ValueError("use nonnegative integer rewards")
            vs = list(vs)
            types.update([u, *vs])
            rules.append((phase+u, reward, [phase+v for v in vs]))
    for u in sorted(types):
        rules.append(("open/"+u, 0, ["closed/"+u]))
    roots = ["open/"+u for u in initial]
    by_type = defaultdict(list)
    for i, (u, _, _) in enumerate(rules):
        by_type[u].append(i)
    reached = set(roots)
    todo = deque(sorted(reached))
    while todo:
        for i in by_type[todo.popleft()]:
            for v in rules[i][2]:
                if v not in reached:
                    reached.add(v)
                    todo.append(v)
    return roots, rules, reached


def solve(initial, before, after):
    roots, rules, live = grammar(initial, before, after)
    # A missing derivation (-1) means stop expanding this occurrence.
    val = dict.fromkeys(sorted(live), 0)
    top = dict.fromkeys(val, -1)
    dag = []
    for _ in range(len(live)+1):
        next_val, next_top = val.copy(), top.copy()
        for i, (u, w, children) in enumerate(rules):
            if u not in live:
                continue
            score = w + sum(val[v] for v in children)
            if score > next_val[u]:
                next_val[u] = score
                next_top[u] = len(dag)
                dag.append([i, [top[v] for v in children]])
        changed = [u for u in val if next_val[u] > val[u]]
        if not changed:
            return dict(value=sum(val[u] for u in roots), upper=val, dag=dag,
                        forest=[top[u] for u in roots])
        val, top = next_val, next_top

    # A strict height-(n+1) improvement has a strict height-n child.
    # Trace the deepest expanded path (ties are fine). All nodes on the
    # path were installed on a strict improvement, even if later superseded.
    heights = []
    for _, ids in dag:
        heights.append(1+max((heights[j] for j in ids if j >= 0), default=0))
    j = top[changed[0]]
    seen, spine = {}, []
    while True:
        i, ids = dag[j]
        u = rules[i][0]
        if u in seen:
            return dict(value=None, dag=dag, loop=spine[seen[u]:])
        seen[u] = len(spine)
        k = max((k for k, child in enumerate(ids) if child >= 0),
                key=lambda k: heights[ids[k]])
        spine.append([j, k])
        j = ids[k]


def verify(result, initial, before, after):
    """Check a finite optimum or a reachable repeatable positive context."""
    if not __debug__:
        raise RuntimeError("verification requires assertions")
    roots, rules, live = grammar(initial, before, after)
    dag, scores, kinds = result["dag"], [], []

    def read(v, j):
        assert type(j) is int
        if j == -1:
            return 0
        assert 0 <= j < len(scores) and kinds[j] == v
        return scores[j]

    for i, ids in dag:
        assert type(i) is int and 0 <= i < len(rules)
        u, w, vs = rules[i]
        assert len(ids) == len(vs)
        scores.append(w + sum(read(v, j) for v, j in zip(vs, ids)))
        kinds.append(u)
    value = result["value"]
    if value is not None:
        upper = result["upper"]
        assert set(upper) == live and all(type(x) is int and x >= 0 for x in upper.values())
        for u, w, vs in rules:
            if u in live:
                assert upper[u] >= w + sum(upper[v] for v in vs)
        assert type(value) is int and value == sum(upper[u] for u in roots)
        forest = result["forest"]
        assert len(roots) == len(forest)
        assert value == sum(read(v, j) for v, j in zip(roots, forest))
        return
    gain = 0
    start = want = None
    for j, k in result["loop"]:
        assert type(j) is int and 0 <= j < len(dag)
        i, ids = dag[j]
        u, _, vs = rules[i]
        assert type(k) is int and 0 <= k < len(vs)
        if start is None:
            start = u
        else:
            assert u == want
        want = vs[k]
        gain += scores[j] - read(want, ids[k])
    assert start in live and want == start and gain > 0


if __name__ == "__main__":
    data = json.load(sys.stdin)
    if "result" in data:
        verify(data.pop("result"), **data)
        print("certificate accepted")
    else:
        answer = solve(**data)
        verify(answer, **data)
        print(json.dumps(answer, indent=2))
