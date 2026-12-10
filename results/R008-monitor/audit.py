"""Paired order and label stress. See audit.md."""
from fractions import Fraction as F
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import price
import service
import votes

def paired(rows):
    pairs = []
    for row in rows:
        if 0 in row[1:7]:
            continue
        pair = tuple(sum(w*(v != row[0]) for w, v in
                         zip((4, 2, 1), row[1+3*j:4+3*j])) for j in (0, 1))
        pairs.extend([pair]*row[-1])
    return pairs


def law(items):
    return tuple(items.count(i) for i in range(8))


def losses(rule, hidden, limit):
    def x(key):
        return rule.get(key, F(0))
    result = []
    for state in range(8):
        i = 7-state if state & 2 else state
        g = i & ~hidden
        keep = x(f"keep{g}")+x(f"postkeep{i}")
        rev = x(f"reverse{g}")+x(f"postreverse{i}")
        release = keep+rev
        wrong = keep if state & 2 else rev
        result.append((x(f"ask{g}"), wrong-limit*release, -release))
    return list(zip(*result))


def worst(pairs, loss, flips):
    # Choose the worse order per item, then take the largest positive
    # improvements from also correcting up to 'flips' reference bits.
    chosen, gains = [], []
    for j, pair in enumerate(pairs):
        i = max(pair, key=loss.__getitem__)
        k = max((7-z for z in pair), key=loss.__getitem__)
        chosen.append(i)
        gains.append((loss[k]-loss[i], j, k))
    for gain, j, k in sorted(gains, reverse=True)[:flips]:
        if gain > 0:
            chosen[j] = k
    return law(chosen)


def adaptive(pairs, hidden, replace, limit, cap, flips):
    # Restrict to actual paired votes, no margin completions here.
    worlds = [law(list(col)) for col in zip(*pairs)]
    while True:
        v, rule, _ = service.solve(worlds, hidden, replace, limit, cap)
        before = len(worlds)
        for loss, bound in zip(losses(rule, hidden, limit), (cap, 0, -v)):
            n = worst(pairs, loss, flips)
            if service.dot(n, loss) > bound*len(pairs) and n not in worlds[before:]:
                assert n not in worlds
                worlds.append(n)
        if len(worlds) == before:
            return v, rule


def certificate(pairs, hidden, limit, rule):
    # Fixed veto, either common order. Gain in error slack violation from
    # flipping one label is the probability of release on a correct row,
    # minus the probability on an incorrect row (one term is zero).
    loss = losses(rule, hidden, limit)[1]
    slack = [-sum(loss[i] for i in col) for col in zip(*pairs)]
    assert min(slack) >= 0
    gains = [tuple(loss[7-i]-loss[i] for i in pair) for pair in pairs]
    forced = [j for j, g in enumerate(gains) if any(x > s for x, s in zip(g, slack))]
    # A set of checked labels suffices if the unchecked positive gains
    # total at most the slack in both orders. Maximize unchecked count.
    states = {(F(0), F(0)): []}
    for j, g in enumerate(gains):
        if j in forced:
            continue
        for used, old in list(states.items()):
            key = tuple(a+max(b, 0) for a, b in zip(used, g))
            if all(x <= s for x, s in zip(key, slack)):
                if key not in states or len(states[key]) < len(old)+1:
                    states[key] = old+[j]
    unchecked = max(states.values(), key=len)
    checked = sorted(set(range(len(pairs)))-set(unchecked))
    assert all(sum(max(0, gains[j][o]) for j in unchecked) <= slack[o] for o in (0, 1))
    return slack, forced, checked, gains


def random_cost(slack, forced, gains, alpha):
    """Exact minimum expected reads at reference power one."""
    rest = [j for j, g in enumerate(gains) if j not in forced and max(g) > 0]
    masks = range(1, 1 << len(rest))

    def bad(mask):
        return any(sum(gains[j][o] for i, j in enumerate(rest) if mask >> i & 1) > slack[o]
                   for o in (0, 1))

    minimal = []
    for mask in masks:
        if not any(mask & m == m for m in minimal) and bad(mask):
            minimal.append(mask)
    if not rest:
        return (1-alpha)*len(forced), [], {}
    A = [[1]*len(masks)]+[[int(u & m == m) for u in masks] for m in minimal]
    b = [1]+[alpha]*len(minimal)
    saved, x, _ = service.maximize(A, b, [u.bit_count() for u in masks])
    assert all(sum(p for u, p in zip(masks, x) if u & m == m) <= alpha
               for m in masks if bad(m))
    distribution = {u: str(p) for u, p in enumerate([1-sum(x)]+x) if p}
    return (1-alpha)*len(forced)+len(rest)-saved, rest, distribution


def checks():
    from itertools import product
    pairs = [(0, 1), (6, 2), (5, 0)]
    loss = (1, -3, 5, 0, 4, 9, 2, -1)
    for k in range(4):
        direct = max(sum(loss[7-i if flip else i] for i, flip in zip(order, flips))
                     for order in product(*pairs) for flips in product(range(2), repeat=3)
                     if sum(flips) <= k)
        assert direct == service.dot(worst(pairs, loss, k), loss)


def main():
    checks()
    data = json.loads(votes.SOURCE.read_text())["counts"]
    for suffix, percent, hidden in [("Natural", 5, 4), ("GPTInst", 10, 1), ("Manual", 20, 4)]:
        rows = next(v for k, v in data.items() if k.endswith("/"+suffix))
        pairs = paired(rows)
        limit = F(percent, 100)
        cap, rule = price.minimum(service.worlds(rows), hidden, False, limit)
        print(suffix, len(pairs), "cap", cap)
        slack, forced, checked, gains = certificate(pairs, hidden, limit, rule)
        assert random_cost(slack, forced, gains, F(0))[0] == len(checked)
        cost, rest, dist = random_cost(slack, forced, gains, F(1, 20))
        print("5% expected reads", cost, "residual indices", *rest, "omit mask law", dist)
        print("slack", *slack, "pivotal", len(forced), "certificate", len(checked))
        print("certificate indices in expanded complete table (zero based)", *checked)
        for budget in (cap, F(1)):
            for flips in (0, 1):
                value, _ = adaptive(pairs, hidden, False, limit, budget, flips)
                print("adaptive cap", budget, "flips", flips, "coverage", value, float(value))
        if suffix == "GPTInst":
            # Design for 7.5%, audit at the original 10% limit.
            value, alt, _ = service.solve(service.worlds(rows), hidden, False, F(3, 40), 1)
            assert value >= votes.TARGET
            _, _, cert, _ = certificate(pairs, hidden, limit, alt)
            print("extra calls", value, {k: str(v) for k, v in alt.items()},
                  "deterministic reads", len(cert))


if __name__ == "__main__":
    main()
