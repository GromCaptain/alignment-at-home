# SPDX-License-Identifier: Apache-2.0
"""Finite clarification checks. Run with python -I clarify.py (without -O)."""
from functools import lru_cache
from itertools import combinations, product
from math import inf


def conflicts(menu, n_actions):
    """Bitmasks of inclusion-minimal nonempty groups with no common action."""
    full = (1 << n_actions) - 1
    intersection = [full]
    for actions in menu:
        intersection += [old & actions for old in intersection]
    return [s for s in range(1, len(intersection))
            if not intersection[s] and
            all(intersection[s ^ (1 << h)] for h in range(len(menu)) if s >> h & 1)]


def certificate(menu, reports, n_actions, n_reports):
    """Return one minimal conflict and a possible common report, if any."""
    for group in conflicts(menu, n_actions):
        joint = (1 << n_reports) - 1
        for h, possible in enumerate(reports):
            if group >> h & 1:
                joint &= possible
        if joint:
            return group, (joint & -joint).bit_length() - 1
    return None


def brute_decoder_exists(menu, reports, n_actions, n_reports):
    """Separate oracle: enumerate complete report-to-action lookup tables."""
    for decoder in product(range(n_actions), repeat=n_reports):
        if all(all((menu[h] >> a) & 1 for r, a in enumerate(decoder)
                   if (possible >> r) & 1) for h, possible in enumerate(reports)):
            return True
    return False


def bit_questions(menu, signatures, n_bits, lies):
    """Optimal adaptive depth and smallest fixed panel, queries used at most once.

    A state's entry is remaining allowed errors, or -1 if infeasible.
    Query costs are one and the physical state remains unchanged.
    """
    initial = (lies,) * len(menu)
    bits = tuple(range(n_bits))

    def update(state, q, report):
        return tuple(max(-1, errors - (((word >> q) & 1) != report))
                     for errors, word in zip(state, signatures))

    def common(state):
        alive = [a for e, a in zip(state, menu) if e >= 0]
        if not alive:
            raise ValueError("unreachable transcript")
        allowed = alive[0]
        for actions in alive[1:]:
            allowed &= actions
        return allowed

    @lru_cache(None)
    def depth(state, available):
        if common(state):
            return 0
        best = inf
        for q in available:
            rest = tuple(i for i in available if i != q)
            children = [update(state, q, report) for report in range(2)]
            value = max(depth(child, rest) for child in children if max(child) >= 0)
            best = min(best, 1 + value)
        return best

    def panel_works(panel):
        for transcript in product(range(2), repeat=len(panel)):
            state = initial
            for q, report in zip(panel, transcript):
                state = update(state, q, report)
            if max(state) >= 0 and not common(state):
                return False
        return True

    fixed = next((len(panel) for k in range(n_bits + 1)
                  for panel in combinations(bits, k) if panel_works(panel)), inf)
    return depth(initial, bits), fixed


def main():
    cases = failed = 0
    for menu in product(range(8), repeat=3):
        for reports in product(range(1, 4), repeat=3):
            witness = certificate(menu, reports, 3, 2)
            exists = brute_decoder_exists(menu, reports, 3, 2)
            assert (witness is None) == exists
            if witness is not None:
                s, r = witness
                assert all(reports[h] & (1 << r) for h in range(3) if s >> h & 1)
            cases += 1
            failed += not exists
    print(f"decoder/certificate cross-check: {cases} cases, {failed} infeasible")

    # Each candidate mandate forbids exactly its own action. At most one
    # reported coordinate of the four possible two-bit mandates can be wrong.
    menu = tuple(15 ^ (1 << h) for h in range(4))
    reports = tuple(sum(1 << r for r in range(4) if (h ^ r).bit_count() <= 1)
                    for h in range(4))
    assert conflicts(menu, 4) == [15]
    assert certificate(menu, reports, 4, 4) is None
    assert all(x & y for x, y in combinations(reports, 2))
    for r in range(4):
        alive = [h for h in range(4) if reports[h] >> r & 1]
        assert len(alive) == 3
        assert [a for a in range(4) if all(menu[h] >> a & 1 for h in alive)] == [3 ^ r]
    for n_bits in range(1, 5):
        n = 1 << n_bits
        menu = tuple(((1 << n) - 1) ^ (1 << h) for h in range(n))
        for lies in range(n_bits + 1):
            expected = lies + 1 if lies < n_bits else inf
            assert bit_questions(menu, tuple(range(n)), n_bits, lies) == (expected, expected)
    print("four-mandate panel: all six pairs share a report, each report still certifies one action")
    print("single forbidden action: adaptive and fixed optima match the bound for 1..4 bits")

    # Bit 0 selects which of bits 1 and 2 specifies the required edition.
    menu = tuple(1 << ((h >> (1 + (h & 1))) & 1) for h in range(8))
    assert bit_questions(menu, tuple(range(8)), 3, 0) == (2, 3)
    print("context-dependent mandate: two adaptive reads or three fixed reads")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O so assertions check the model.")
    main()
