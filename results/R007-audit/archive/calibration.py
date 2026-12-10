# SPDX-License-Identifier: Apache-2.0
"""Exact sequential calibration on two finite strata. Python 3.10+."""
import argparse
import json
from fractions import Fraction as Q
from functools import lru_cache
from itertools import combinations, product
from math import comb
from pathlib import Path


@lru_cache(None)
def interval(n, t, x, fixed=False):
    """Residual proportion bounds. fixed=True permits one prespecified look only."""
    assert 0 <= x <= t < n
    den = comb(n, t)
    accepted = []
    for m in range(x, n-t+x+1):  # outside this range observation is impossible
        mass = comb(m, x)*comb(n-m, t-x)
        if fixed:
            # Both inclusive one-sided tail probabilities must exceed 1/80.
            low = sum(comb(m, i)*comb(n-m, t-i) for i in range(x+1))
            keep = min(low, den-low+mass)*80 > den
        else:
            keep = 40*(t+1)*mass > den
        if keep:
            accepted.append(m)
    assert accepted
    return Q(min(accepted)-x, n-t), Q(max(accepted)-x, n-t)


def certify(g, d):
    """Default on disagreements, then first audit group. None means undecided."""
    if d[1]*2 < 1:
        default, risk = 'A', d
    elif d[0]*2 > 1:
        default, risk = 'P', (1-d[1], 1-d[0])
    else:
        return None, None
    priority = 'G' if g[0] > risk[1] else 'D' if risk[0] > g[1] else None
    return default, priority


@lru_cache(None)
def classify(pop, t, x, y, fixed=False):
    # Only observed sizes, counts and look enter the decision.
    (ng, mg), (nd, md) = pop
    g, d = interval(ng, t, x, fixed), interval(nd, t, y, fixed)
    a, b = certify(g, d)
    # Ground truth below is used only to score strict statements.
    u, v = Q(mg-x, ng-t), Q(md-y, nd-t)
    wrong_a = (a == 'A' and 2*v >= 1) or (a == 'P' and 2*v <= 1)
    w = v if a == 'A' else 1-v
    wrong_b = (b == 'G' and u <= w) or (b == 'D' and u >= w)
    outside = not (g[0] <= u <= g[1] and d[0] <= v <= d[1])
    assert not (wrong_a or wrong_b) or outside
    return a, b, wrong_a, wrong_b, outside


def advance(alive, pop, t):
    """Integer masses count prefixes of paired permutations of distinct rows."""
    (ng, mg), (nd, md) = pop
    nxt = {}
    for (x, y), weight in alive.items():
        g = (ng-mg-t+x, mg-x)
        d = (nd-md-t+y, md-y)
        for i, j in product(range(2), repeat=2):
            ways = weight*g[i]*d[j]
            if ways:
                key = x+i, y+j
                nxt[key] = nxt.get(key, 0) + ways
    return nxt


def sequential(pop):
    """Two separate stopping rules plus a monitor of any loss of coverage."""
    (ng, mg), (nd, md) = pop
    assert 0 <= mg <= ng and 0 <= md <= nd
    alive = [{(0, 0): 1} for _ in range(3)]
    den = 1
    errors = [0, 0]
    directions = {s: 0 for s in ('A','P','AG','AD','PG','PD')}
    for t in range(1, min(ng, nd)):
        factor = (ng-t+1)*(nd-t+1)
        den *= factor
        errors = [z*factor for z in errors]
        directions = {s: z*factor for s, z in directions.items()}
        for rule in range(3):
            current = advance(alive[rule], pop, t-1)
            alive[rule] = {}
            for (x, y), mass in current.items():
                a, b, wa, wb, outside = classify(pop, t, x, y)
                if (a, b, outside)[rule]:
                    if rule < 2:
                        directions[a if rule == 0 else a+b] += mass
                        if wa or (rule == 1 and wb):
                            errors[rule] += mass
                else:
                    alive[rule][x, y] = mass
        hit = [Q(den-sum(states.values()), den) for states in alive]
        assert hit[1] <= hit[0] and hit[2] <= Q(1, 20)
        assert all(Q(e, den) <= hit[2] for e in errors)
        assert sum(directions[s] for s in ('A','P')) == hit[0]*den
        assert sum(directions[s] for s in ('AG','AD','PG','PD')) == hit[1]*den
        yield dict(round=t, default=hit[0], both=hit[1], wrong_default=Q(errors[0], den),
                   wrong_both=Q(errors[1], den), ever_outside=hit[2],
                   first={s: Q(z, den) for s, z in directions.items()})


def one_look(pop, t):
    """Fixed-time central hypergeometric intervals, evaluated only at t."""
    def outcomes(n, m):
        return [(x, comb(m, x)*comb(n-m, t-x)) for x in range(t+1)
                if x <= m and t-x <= n-m]
    counts = [0]*5
    den = comb(pop[0][0], t)*comb(pop[1][0], t)
    for (x, gx), (y, dy) in product(*(outcomes(n, m) for n, m in pop)):
        a, b, wa, wb, outside = classify(pop, t, x, y, fixed=True)
        for i, event in enumerate((a, b, wa, b and (wa or wb), outside)):
            if event:
                counts[i] += gx*dy
    assert counts[4]*20 <= den
    return dict(zip(('default','both','wrong_default','wrong_both','outside'),
                    (Q(z, den) for z in counts)))


def exhaustive(pop):
    """Enumerate both complete binary orderings, then inspect every prefix."""
    total = comb(*pop[0])*comb(*pop[1])
    cap = min(n for n, m in pop)-1
    sums = [[0]*5 for _ in range(cap)]
    fixed_sums = [[0]*5 for _ in range(cap)]
    orders = [list(combinations(range(n), m)) for n, m in pop]
    for g, d in product(*orders):
        x = y = 0
        default = both = bad_a = bad_b = outside = False
        for i in range(cap):
            x += i in g
            y += i in d
            a, b, wa, wb, off = classify(pop, i+1, x, y)
            if a and not default:
                default, bad_a = True, wa
            if b and not both:
                both, bad_b = True, wa or wb
            outside |= off
            for j, event in enumerate((default, both, bad_a, bad_b, outside)):
                sums[i][j] += int(event)
            a, b, wa, wb, off = classify(pop, i+1, x, y, fixed=True)
            for j, event in enumerate((a, b, wa, b and (wa or wb), off)):
                fixed_sums[i][j] += int(bool(event))
    for i, record in enumerate(sequential(pop)):
        keys = ('default','both','wrong_default','wrong_both','ever_outside')
        assert [record[k]*total for k in keys] == sums[i]
        assert [v*total for v in one_look(pop, i+1).values()] == fixed_sums[i]
    return total


def self_test():
    # Include nontrivial certificates and a possible coverage failure.
    assert certify((Q(2, 3), Q(1)), (Q(4, 5), Q(1))) == ('P', 'G')
    assert certify((Q(0), Q(1, 10)), (Q(1, 4), Q(1, 3))) == ('A', 'D')
    assert certify((Q(0), Q(0)), (Q(1, 2), Q(1))) == (None, None)
    assert all(lo*2 <= 1 <= hi*2 for n in range(2, 28) for t in range(1, n)
               for x in range(t+1) for lo, hi in [interval(n, t, x)])
    assert interval(28, 15, 0)[1]*2 < 1
    tests = [((5, 2), (6, 3)), ((30, 30), (30, 0)),
             ((30, 0), (30, 29)), ((16, 8), (16, 0))]
    assert any(r['both'] for r in sequential(tests[1]))
    assert any(r['ever_outside'] for r in sequential(tests[-1]))
    return sum(exhaustive(p) for p in tests)


def report(data):
    for order in ('original','reversed'):
        for split, table in sorted(data.items()):
            observed = table[order]
            assert observed['missing_PAB'][1] == 0, 'A must cast a binary vote'
            c = observed['cells']  # 4*wrong proposal + 2*A objection + B objection
            ng = sum(c[i] for i in (0, 1, 4, 5))
            pop = ((ng, c[4]+c[5]), (sum(c)-ng, c[2]+c[3]))
            cap = min(n for n, m in pop)-1
            base = sum(c)//12
            assert 1 <= base <= cap
            counts = sorted({base, min(2*base, cap), cap})
            trace = list(sequential(pop))
            for t in counts:
                trace[t-1]['fixed'] = one_look(pop, t)
            yield dict(split=split, order=order, groups=pop, trace=trace)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('cells', nargs='?', type=Path,
                        default=Path(__file__).with_name('cells.json'))
    parser.add_argument('--json', action='store_true', help='all looks as rational strings')
    parser.add_argument('--test', action='store_true', help='run exhaustive small checks only')
    args = parser.parse_args()
    if args.test:
        print(self_test(), 'pairs of complete orderings checked')
    else:
        records = list(report(json.loads(args.cells.read_text(encoding='utf-8'))))
        if args.json:
            print(json.dumps(records, default=str, indent=2))
        else:
            print('order split (N,M) for G,D | rounds | by then: default both wrong-default wrong-both ever-outside | fixed: default both wrong-default wrong-both')
            for r in records:
                for look in r['trace']:
                    if 'fixed' in look:
                        keys = ('default','both','wrong_default','wrong_both')
                        values = [look[k] for k in keys+('ever_outside',)]
                        values += [look['fixed'][k] for k in keys]
                        print(r['order'], r['split'].split('/')[-1], r['groups'], look['round'],
                              *(f'{float(v):.7g}' for v in values))
