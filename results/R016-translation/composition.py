# SPDX-License-Identifier: Apache-2.0
"""Replay the finite controls in composition.md with python -I composition.py."""

from itertools import permutations, product


BITS = (0, 1)
PAIRS = tuple(product(BITS, repeat=2))
SUBSETS = ((0,), (1,), (0, 1))


def menu(predicates, outcomes):
    """Return None on inconsistent evidence, otherwise a possibly empty safe set."""
    if not predicates:
        return None
    return {
        a for a, xs in outcomes.items()
        if xs and all(p[x] for p in predicates for x in xs)
    }


def file_witness():
    # Columns are directly readable, mediated, offline, lost.
    table = {(h, t): (1, int(h == t), h, 0) for h, t in PAIRS}
    genuine = {(0, 0), (1, 1)}
    by_history = {h: {t for g, t in genuine if h == g} for h in BITS}
    paired = {(h, t) for h in BITS for t in by_history[h]}
    mixed = set(product({h for h, _ in genuine}, {t for _, t in genuine}))
    acts = {"keep": (0,), "replace": (1,), "store offline": (2,)}
    assert paired == genuine and mixed == set(PAIRS)
    assert all(p[0] == 1 and p[3] == 0 for p in table.values())
    assert menu([table[i] for i in paired], acts) == {"keep", "replace"}
    assert menu([table[i] for i in mixed], acts) == {"keep"}
    assert menu([], acts) is None
    assert menu([(0, 0, 0, 0)], acts) == set()
    assert menu([(1,)], {"unavailable": ()}) == set()
    assert menu([(1, 0), (0, 1)], {"left": (0,), "right": (1,)}) == set()
    # A supported singleton at either stage cannot introduce a mixed pair.
    for membership in product(BITS, repeat=4):
        j = [pair for pair, keep in zip(PAIRS, membership) if keep]
        h_values, t_values = {h for h, _ in j}, {t for _, t in j}
        if len(h_values) == 1 or len(t_values) == 1:
            assert set(j) == set(product(h_values, t_values))


def merge_control():
    total = failures = masked = 0
    for values in product(range(3), repeat=4):
        # 0 fails final tests, 1 passes them, 2 also respects joint constraints.
        status = dict(zip(PAIRS, values))
        viable = {h: {t for t in BITS if status[h, t] == 2} for h in BITS}
        if not all(viable.values()):
            continue
        for labels in product(BITS, repeat=4):
            p = dict(zip(PAIRS, labels))
            edges = {
                (h, k) for h, k in PAIRS if h != k
                and all(p[h, t] for t in viable[h])
                and any(status[h, t] and not p[h, t] for t in viable[k])
            }
            for q in ((0, 1), (0, 0)):
                agrees = []
                for subset in SUBSETS:
                    direct = [(h, t) for h in subset for t in viable[h]]
                    staged = [(h, t) for h in subset for k in BITS if q[k] == q[h]
                              for t in viable[k] if status[h, t]]
                    assert set(direct) <= set(staged)
                    agrees.append(all(p[i] for i in direct) == all(p[i] for i in staged))
                assert all(agrees) == all(q[h] != q[k] for h, k in edges)
                total += 1
                failures += not all(agrees)
                masked += not all(agrees) and agrees[-1]
    assert (total, failures, masked) == (800, 46, 28)
    return total, failures, masked


def endpoint_control():
    # Every nonempty Boolean predicate family on three states, evaluated on
    # actions attaining each of the seven nonempty sets of possible outcomes.
    predicates = tuple(product(BITS, repeat=3))
    acts = {b: tuple(x for x, seen in enumerate(b) if seen)
            for b in predicates if any(b)}
    total = enlarged = 0
    for membership in product(BITS, repeat=len(predicates)):
        f = {p for p, keep in zip(predicates, membership) if keep}
        if not f:
            continue
        rect = set(product(*({p[x] for p in f} for x in range(3))))
        assert f <= rect and menu(f, acts) == menu(rect, acts)
        for perm in permutations(range(3)):
            # perm[x] is the new name of old x; relabel outcomes and predicates.
            moved = {tuple(p[perm.index(y)] for y in range(3)) for p in f}
            new_acts = {a: tuple(perm[x] for x in xs) for a, xs in acts.items()}
            assert menu(moved, new_acts) == menu(f, acts)
        total += 1
        enlarged += f != rect
    assert (total, enlarged) == (255, 228)
    # The same anchored pair supports a unanimous tie only before recombination.
    f = {(0, 0, 1), (1, 1, 1)}
    rect = set(product(*({p[x] for p in f} for x in range(3))))
    assert menu(f, acts) == menu(rect, acts) == {(0, 0, 1)}
    assert all(p[0] == p[1] for p in f)
    assert not all(p[0] == p[1] for p in rect)
    assert (1, 0, 1) in rect - f
    return total, enlarged


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O so that assertions are enabled.")
    file_witness()
    n, lost, masked = merge_control()
    f, enlarged = endpoint_control()
    print("Paired translation allows keeping and replacement. Mixing allows only keeping.")
    print(f"Checked {n} merge cases. Of {lost} losses, {masked} were masked on the full input.")
    print(f"Of {f} predicate families, {enlarged} enlarged. Every robust menu was preserved.")
    print("All six bijective renamings preserved each of the 255 menus.")
    print("Verified a unanimous tie can be lost when combining final predicate coordinates.")
