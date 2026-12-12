# SPDX-License-Identifier: Apache-2.0
"""Sharp bounds for binary changes of plan and freely chosen reflection methods."""
from itertools import combinations
from pathlib import Path
import argparse
import json
import sys

# Use the existing integer max-flow routine and its cut certificate.
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "R014-coverage"))
from capacity import flow


def match(receipts, capacities):
    """Match switched cases to slots. Return the value and a minimizing method set."""
    count = len(receipts)
    source = count + len(capacities)
    sink = source + 1
    mass = sum(n for _, n in receipts)
    edges = [(source, i, n) for i, (_, n) in enumerate(receipts)]
    for i, (allowed, _) in enumerate(receipts):
        edges.extend((i, count + j, mass + 1) for j in allowed)
    edges.extend((count + j, sink, n) for j, n in enumerate(capacities))
    value, reachable = flow(edges, source, sink)
    cut = frozenset(j for j in range(len(capacities)) if count + j in reachable)
    cut_cost = sum(capacities[j] for j in cut)
    cut_cost += sum(n for allowed, n in receipts if not allowed <= cut)
    assert value == cut_cost
    return value, sorted(cut)


def bounds(method_counts, keep_counts, receipts):
    """All masses are integer units on the same population scale."""
    if not method_counts or len(keep_counts) != len(method_counts):
        raise ValueError("one population size and one keep count per method required")
    if any(type(n) is not int or n < 0 for n in [*method_counts, *keep_counts]):
        raise ValueError("counts must be nonnegative integers")
    if not sum(method_counts) or any(b > n for b, n in zip(keep_counts, method_counts)):
        raise ValueError("inconsistent reflection population")
    for allowed, n in receipts:
        if not allowed or any(type(j) is not int or not 0 <= j < len(method_counts)
                              for j in allowed):
            raise ValueError("empty or unknown method set")
        if type(n) is not int or n < 0:
            raise ValueError("invalid switch count")
    switches = sum(n for _, n in receipts)
    if match(receipts, method_counts)[0] < switches:
        raise ValueError("switch receipts cannot fit in the stated population")
    change_counts = [n - b for n, b in zip(method_counts, keep_counts)]
    upper, cut = match(receipts, keep_counts)
    lower = switches - match(receipts, change_counts)[0]
    return {"switches": switches, "harm_lower": lower, "harm_upper": upper,
            "net_gain_lower": switches - 2*upper, "net_gain_upper": switches - 2*lower,
            "upper_cut": cut}


def compare_policies(options, harm_cap):
    """Optimize a lottery on (name, upper harm, lower gain) using exact rationals."""
    from fractions import Fraction

    candidates = [(gain, ((name, Fraction(1)),)) for name, harm, gain in options
                  if harm <= harm_cap]
    for left, right in combinations(sorted(options, key=lambda x: x[1]), 2):
        a, ha, ga = left
        b, hb, gb = right
        if ha < harm_cap < hb:
            p = Fraction(harm_cap-ha, hb-ha)
            candidates.append(((1-p)*ga + p*gb, ((a, 1-p), (b, p))))
    if not candidates:
        raise ValueError("no feasible lottery")
    return max(candidates, key=lambda item: item[0])


def read_case(path):
    case = json.loads(path.read_text(encoding="utf-8"))
    receipts = [(frozenset(record["methods"]), record["count"]) for record in case["switches"]]
    return bounds(case["population"], case["keep"], receipts)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case", type=Path)
    print(json.dumps(read_case(parser.parse_args().case)))
