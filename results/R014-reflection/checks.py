# SPDX-License-Identifier: Apache-2.0
"""Replay the population proofs, disclosure comparisons and finite holdout example."""
from fractions import Fraction as F
from itertools import combinations, combinations_with_replacement, permutations, product
from math import ceil, log, sqrt
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from decision import bounds, compare_policies, read_case


def labeled_checks(methods, people):
    # A slot supplies both an immutable method and its judgment.
    # Enumerate injective assignments of switches, without any graph algorithm.
    sets = [frozenset(s) for size in range(1, methods+1)
            for s in combinations(range(methods), size)]
    tests = 0
    for slots in combinations_with_replacement(product(range(methods), (0, 1)), people):
        population = [sum(j == method for j, _ in slots) for method in range(methods)]
        keep = [slots.count((method, 1)) for method in range(methods)]
        for size in range(people+1):
            for reports in combinations_with_replacement(sets, size):
                counts = [sum(slots[i][1] for i in perm)
                          for perm in permutations(range(people), size)
                          if all(slots[i][0] in allowed for allowed, i in zip(reports, perm))]
                receipts = [(a, reports.count(a)) for a in set(reports)]
                if counts:
                    result = bounds(population, keep, receipts)
                    assert (result["harm_lower"], result["harm_upper"]) == (min(counts), max(counts))
                else:
                    try:
                        bounds(population, keep, receipts)
                    except ValueError:
                        pass
                    else:
                        raise AssertionError("impossible receipts accepted")
                tests += 1
    return tests


def erase_checks():
    population = [2, 2, 1]
    methods = frozenset(range(3))
    cases = 0
    for keep in product(*(range(n + 1) for n in population)):
        for demand in product(*(range(n + 1) for n in population)):
            inside = frozenset(j for j in methods if demand[j] > keep[j])
            optimum = sum(min(a, b) for a, b in zip(demand, keep))
            worst = [[0] * (sum(demand) + 1) for _ in range(2)]
            for erased in product(*(range(n + 1) for n in demand)):
                for mode in range(2):
                    records = [(methods, sum(erased))]
                    for j, (a, r) in enumerate(zip(demand, erased)):
                        cell = inside if j in inside else methods - inside
                        records.append((cell if mode else frozenset({j}), a-r))
                    h = bounds(population, keep, records)["harm_upper"]
                    worst[mode][sum(erased)] = max(worst[mode][sum(erased)], h)
            for r in range(sum(demand) + 1):
                expected = min(sum(demand), sum(keep), optimum + r)
                assert worst[0][r] == worst[1][r] == expected
                cases += 1
    return cases


def menu():
    pop = (320, 240, 240, 200)
    keep = (15, 25, 210, 200)
    options = [("fallback", 0, 0)]
    for name, demand in [("concise", (220, 160, 70, 50)), ("broad", (280, 220, 110, 70))]:
        r = bounds(pop, keep, [(frozenset({i}), a) for i, a in enumerate(demand)])
        print(name, r)
        options.append((name, r["harm_upper"], r["net_gain_lower"]))
    value, rule = compare_policies(options, 180)
    assert value == 200 and dict(rule)["broad"] == F(1, 3)
    print("best advice-only lottery, gain units per 1000", value, rule)
    for cost in (300, 400, 540):
        answer = compare_policies(options + [("direct", 0, 550-cost)], 180)
        print("direct cost", cost, "gain and lottery", answer)
        assert answer[0] == {300: 250, 400: F(2460, 11), 540: 200}[cost]


def shared_question():
    keep = [4, 4, 4, 4]
    demand = ([20, 20, 1, 1], [20, 1, 20, 1])
    # Check all deterministic partitions into two, three or four messages.
    for m in (1, 2, 3, 4):
        best = min(max(sum(min(sum(a[j] for j in range(4) if encoding[j] == k),
                               sum(keep[j] for j in range(4) if encoding[j] == k))
                           for k in range(m)) for a in demand)
                   for encoding in product(range(m), repeat=4))
        assert best == {1: 16, 2: 13, 3: 13, 4: 10}[m]
        print("reusable messages", m, "minimum worst upper harm per 100", best)


def finite():
    # Counts of outside-or-unknown switches, all switches, and possible protected keeps in D.
    n = 300_000
    outside, switched, kept = 39_600, 159_000, 12_300
    eps = sqrt(log(60)/(2*n))
    upper = min(1.0, outside/n + kept/n + 2*eps)
    lower = switched/n - eps - 2*upper
    assert upper < .18 and lower > .17
    print("fixed holdout, bound on harm and net gain", upper, lower)
    # Uniformly sufficient for 95% power at the specified planning margins.
    n_power = ceil(8*log(60)/(.18-.173)**2)
    eps_power = sqrt(log(60)/(2*n_power))
    assert .173 + 4*eps_power <= .18 and .53-2*eps_power-2*.18 > .16
    print("sufficient per arm at 95% power", n_power)


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Assertions required")
    print("labeled populations and receipt patterns", labeled_checks(2, 4), labeled_checks(3, 3))
    print("erasure cases by direct placement of refusals", erase_checks())
    print("one-bit example", read_case(Path(__file__).with_name("example.json")))
    menu()
    shared_question()
    finite()
