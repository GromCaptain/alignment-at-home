# SPDX-License-Identifier: Apache-2.0
"""Train a selective B query rule and evaluate on an unseen finite split."""
import argparse
import json
from fractions import Fraction as Q
from functools import lru_cache
from math import comb
from pathlib import Path

PRICES = (Q(0), Q(1, 100), Q(1, 20))
STOP = -1


def ratio(a, b):
    # A missing type receives zero mass in the evaluator.
    return Q(a, b) if b else Q(0)


def reveal(s, a, b):
    # State order: A0 and A1 unqueried, then queried AB00, AB01, AB10, AB11.
    t = list(s)
    t[a] -= 1
    t[2 + 2*a + b] += 1
    return tuple(t)


def fit(cells, k=2):
    """Fixed plug-in model. Never updated from test counts or revealed bits."""
    smooth = tuple(x + 1 for x in cells)
    n = [smooth[i] + smooth[i+4] for i in range(4)]
    p1 = tuple(Q(n[j+1], n[j]+n[j+1]) for j in (0, 2))
    risk = tuple(Q(sum(smooth[4+j:6+j]), n[j]+n[j+1]) for j in (0, 2))
    risk += tuple(Q(smooth[i+4], n[i]) for i in range(4))
    tiers = [[i for i in range(6) if risk[i] == r] for r in sorted(set(risk), reverse=True)]

    @lru_cache(None)
    def reads(s):
        remaining = k
        take = [Q(0)]*6
        for tier in tiers:
            size = sum(s[i] for i in tier)
            if not size:
                continue
            slots = min(size, remaining)
            for i in tier:
                take[i] = Q(s[i]*slots, size)
            remaining -= slots
            if not remaining:
                break
        assert sum(take) == k
        return tuple(take)

    @lru_cache(None)
    def value(s, price):
        best = sum(x*y for x, y in zip(reads(s), risk))
        action = STOP
        for a in (0, 1):
            if s[a]:
                gain = sum(p * value(reveal(s, a, b), price)[0]
                           for b, p in enumerate((1-p1[a], p1[a]))) - price
                if gain > best:
                    best, action = gain, a
        return best, action

    def choose(s, mode):
        if mode == 'none':
            return STOP
        if mode == 'full':
            return next((a for a in (0, 1) if s[a]), STOP)
        assert isinstance(mode, Q) and mode >= 0
        return value(s, mode)[1]

    return choose, reads


def evaluate(policy, test, mode, size=12):
    """Expected queries and wrong releases. Test law is never fed to fit()."""
    choose, reads = policy
    n = [test[i]+test[i+4] for i in range(4)]
    wrong = tuple(ratio(test[i+4], n[i]) for i in range(4))
    N = sum(n)
    assert 0 < size <= N

    @lru_cache(None)
    def walk(s):
        # Population counts left in each AB type after queries. Unseen rows
        # inside the batch are exchangeable with unseen rows of the same A.
        rem = [n[i]-s[i+2] for i in range(4)]
        assert min(rem) >= 0
        action = choose(s, mode)
        if action == STOP:
            hidden = tuple(ratio(sum(rem[i]*wrong[i] for i in (j, j+1)),
                                 rem[j]+rem[j+1]) for j in (0, 2))
            caught = sum(x*y for x, y in zip(reads(s), hidden+wrong))
            return Q(0), caught
        j = 2*action
        queries, caught = Q(1), Q(0)
        for b in (0, 1):
            if rem[j+b]:
                p = Q(rem[j+b], rem[j]+rem[j+1])
                q, c = walk(reveal(s, action, b))
                queries += p*q
                caught += p*c
        return queries, caught

    queries, caught, mass = Q(0), Q(0), Q(0)
    for h in range(size+1):
        p = Q(comb(sum(n[:2]), h)*comb(sum(n[2:]), size-h), comb(N, size))
        if p:
            q, c = walk((h, size-h, 0, 0, 0, 0))
            mass += p
            queries += p*q
            caught += p*c
    assert mass == 1 and 0 <= queries <= size
    misses = Q(size*sum(test[4:]), N)-caught
    assert 0 <= misses <= size
    return queries, misses


def results(data):
    groups = [sorted(s for s in data if s.startswith(prefix))
              for prefix in ('LLMBar/', 'CaseStudy/')]
    assert list(map(len, groups)) == [5, 2] and len(data) == 7
    for order in ('original', 'reversed'):
        for group in groups:
            for held in group:
                sources = [s for s in group if s != held]
                train = tuple(map(sum, zip(*(data[s][order]['cells'] for s in sources))))
                test = data[held][order]['cells']
                assert len(train) == len(test) == 8
                policy = fit(train)
                q0, m0 = evaluate(policy, test, 'none')
                q1, m1 = evaluate(policy, test, 'full')
                assert q0 == 0 and q1 == 12
                for cost in PRICES:
                    q, m = evaluate(policy, test, cost)
                    loss = m + cost*q
                    yield dict(order=order, held=held, train=sources, cost=cost,
                               none=m0, full=m1, queries=q, misses=m,
                               net_none=m0-loss, net_full=m1+cost*q1-loss)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('cells', nargs='?', type=Path,
                        default=Path(__file__).with_name('cells.json'))
    parser.add_argument('--json', action='store_true', help='exact rational strings')
    args = parser.parse_args()
    rows = list(results(json.loads(args.cells.read_text(encoding='utf-8'))))
    if args.json:
        print(json.dumps(rows, default=str, indent=2))
    else:
        print('order split cost none_miss full_miss queries misses net_vs_none net_vs_full')
        for r in rows:
            print(r['order'], r['held'].split('/')[-1],
                  *(f"{float(r[key]):.5f}" for key in
                    ('cost','none','full','queries','misses','net_none','net_full')))
