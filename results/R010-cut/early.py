"""R010 r1. Can an early refusal save a query without naming someone? Apache-2.0."""

from collections import defaultdict
from itertools import combinations

V = frozenset(range(8))
PAIRS = tuple(map(frozenset, combinations(sorted(V), 2)))
DUOS = [frozenset((i, i + 1)) for i in range(0, 8, 2)]
BLOCKS = [x | y for x, y in combinations(DUOS, 2)]


def subsets(items):
    for size in range(len(items) + 1):
        for part in combinations(items, size):
            yield frozenset(part)


def play(stage, visible, refuse):
    groups = defaultdict(set)
    saved = set()
    for pair in PAIRS:
        log = ""
        for i, block in enumerate(BLOCKS):
            if stage == i:
                if (pair & visible) in refuse:
                    assert not pair <= block
                    saved.add(pair)
                    log += "N"
                    continue
                log += "?"  # Retry this request on the closed source.
            if pair <= block:
                log += "Y"
                groups[(log, block)].add(pair)
                break
            log += "N"
        else:
            raise AssertionError("no approval")
    failures = {}
    for (log, block), worlds in groups.items():
        if not all({x in p for p in worlds} == {True, False} for x in block):
            failures[log] = sorted("".join(map(str, sorted(p))) for p in worlds)
    return saved, failures


def verify():
    if not __debug__:
        raise SystemExit("Enable assertions")
    tested = safe = 0
    for i, block in enumerate(BLOCKS):
        for visible in subsets(sorted(V - block)):
            reached = [p for p in PAIRS if not any(p <= b for b in BLOCKS[:i])]
            observations = {p & visible for p in reached}
            assert frozenset() in observations
            choices = observations - {frozenset()}
            whole = frozenset().union(*(d for d in DUOS if d <= visible))
            gate = {o for o in choices if o & whole}
            baseline, fail = play(i, visible, gate)
            assert not fail
            for rule in subsets(choices):
                served, fail = play(i, visible, rule)
                tested += 1
                if not fail:
                    safe += 1
                    assert served <= baseline
            if i == 0 and visible == {5, 6, 7}:
                raw, fail = play(i, visible, choices)
                print("early refusals", len(raw), len(baseline))
                print("unsafe transcript ?NY", fail["?NY"])
                assert (len(raw), len(baseline), fail["?NY"]) == (18, 13, ["04", "14"])
    print("rules", tested, "passing", safe)
    assert (tested, safe) == (2615, 167)


if __name__ == "__main__":
    verify()
