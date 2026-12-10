# SPDX-License-Identifier: Apache-2.0
"""Compare field-separation certificates with the synthetic ZIP reader in archive.py."""

import itertools
import math
import runpy
from collections import Counter
from pathlib import Path


def edges(issued, requests):
    """Fields that could distinguish an issued row from each other allowed request."""
    return {frozenset(j for j, values in enumerate(zip(r, q)) if values[0] != values[1])
            for r in issued for q in requests if r != q}


def minimal(keys):
    return sorted((k for k in keys if not any(j < k for j in keys)),
                  key=lambda k: (len(k), sorted(k)))


def cartesian_counts(issued, key, domains):
    """Compute (issued failures, unissued acceptances) without expanding the domain."""
    buckets = Counter(tuple(r[j] for j in sorted(key)) for r in issued)
    singles = sum(n == 1 for n in buckets.values())
    volume = math.prod(len(values) for j, values in enumerate(domains) if j not in key)
    return len(issued) - singles, singles * (volume - 1)


def main(path):
    # Independent oracle. fetch() actually reopens the ZIP and enforces unique matching.
    archive = runpy.run_path(str(path))
    fields, rows = archive["FULL"], archive["CATALOG"]
    expected = dict(rows)
    issued = set(expected)
    assert len(issued) == len(rows) == len(set(expected.values()))
    source = archive["original"](rows)
    keys = [frozenset(s) for i in range(len(fields) + 1)
            for s in itertools.combinations(range(len(fields)), i)]
    base = tuple({r[j] for r in issued} for j in range(len(fields)))
    fresh = ("Fog", "South", "Map")
    assert all(v not in pool for v, pool in zip(fresh, base))
    extended = (base[0], base[1] | {fresh[1]}, base[2])
    mutations = {r[:j] + (fresh[j],) + r[j+1:] for r in issued for j in range(len(fields))}
    cases = (
        ("issued only", issued, None),
        ("one South request", issued | {("Rain", "South", "Text")}, None),
        ("observed Cartesian", set(itertools.product(*base)), base),
        ("Cartesian plus South", set(itertools.product(*extended)), extended),
        ("one fresh field per test", issued | mutations, None),
    )
    images = {k: archive["migrate"](source, tuple(fields[j] for j in sorted(k))) for k in keys}
    checks = 0
    print("domain | requests | valid subsets | minimal keys | minimal extra with title fixed")
    def show(k):
        return "".join(fields[j][0].upper() for j in sorted(k)) or "-"
    for label, queries, domain in cases:
        obligations = edges(issued, queries)
        accepted = []
        counted = {}
        failures = {}
        for key in keys:
            issued_fail = unissued_accept = 0
            failures[key] = set()
            for q in queries:
                got = archive["fetch"](images[key], q)
                issued_fail += (q in expected and got != expected[q])
                unissued_accept += (q not in expected and got is not None)
                if got != expected.get(q):
                    failures[key].add(q)
            checks += len(queries)
            counted[key] = (issued_fail, unissued_accept)
            certificate = all(key & e for e in obligations)
            assert certificate == (counted[key] == (0, 0)), (label, key, counted[key])
            if domain is not None:
                assert counted[key] == cartesian_counts(issued, key, domain)
            if certificate:
                accepted.append(key)
        fixed = [k - {0} for k in accepted if 0 in k]
        print(f"{label} | {len(queries)} | {len(accepted)} |",
              ",".join(map(show, minimal(accepted))), "|", ",".join(map(show, minimal(fixed))))
        if label == "observed Cartesian":
            controls = {frozenset(): (3, 0), frozenset({0}): (2, 5),
                        frozenset({1}): (0, 9), frozenset({0, 2}): (0, 6),
                        frozenset({0, 1}): (0, 3)}
            assert all(counted[k] == v for k, v in controls.items())
            print("  (failed issued, accepted unissued):",
                  ", ".join(f"{show(k)} {v}" for k, v in controls.items()))
            negatives = sorted(queries - issued)
            def same_valid_keys(probes):
                inspected = issued.union(probes)
                return all((not (bad & inspected)) == (key in accepted)
                           for key, bad in failures.items())
            assert not same_valid_keys(())
            assert not any(same_valid_keys((q,)) for q in negatives)
            pairs = [p for p in itertools.combinations(negatives, 2) if same_valid_keys(p)]
            example = (("Rain", "East", "Audio"), ("Rain", "North", "Text"))
            assert len(pairs) == 8 and example in pairs
            print("  with all issued receipts: 0/9 single probes and 8/36 pairs suffice")
    print(f"{checks} ZIP lookups; {len(cases) * len(keys)} field-subset comparisons passed")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O so assertions check the results.")
    main(Path(__file__).with_name("archive.py"))
