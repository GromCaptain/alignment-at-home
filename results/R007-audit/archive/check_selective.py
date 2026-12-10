# SPDX-License-Identifier: Apache-2.0
"""Small, independent item-level enumeration for selective.py."""
from fractions import Fraction as Q
from functools import lru_cache
from itertools import combinations
from pathlib import Path
import runpy

module = runpy.run_path(str(Path(__file__).with_name('selective.py')))
PRICES, evaluate, fit = (module[k] for k in ('PRICES','evaluate','fit'))


def brute(train, items, mode, size=4):
    # Work with numbered rows, all possible expert pairs, and individual
    # query choices. Do not call the fitted policy or use count transitions.
    pairs = list(combinations(range(size), 2))

    def replace(obs, i, b):
        return obs[:i] + ((obs[i][0], b),) + obs[i+1:]

    @lru_cache(None)
    def chance(a, b, field):
        matching = [i for i in range(8)
                    if (i//2)%2 == a and (b is None or i%2 == b)]
        total = sum(train[i]+1 for i in matching)
        ones = sum(train[i]+1 for i in matching
                   if (i >= 4 if field == 'wrong' else i%2 == 1))
        return Q(ones, total)

    @lru_cache(None)
    def decide(obs):
        risk = [chance(a, b, 'wrong') for a, b in obs]
        pair_values = [risk[i]+risk[j] for i, j in pairs]
        best = max(pair_values)
        tied = [ij for ij, x in zip(pairs, pair_values) if x == best]
        action = None
        if mode == 'full':
            action = min((a for a, b in obs if b is None), default=None)
        elif mode != 'none':
            for a in (0, 1):
                for i, value in enumerate(obs):
                    if value != (a, None):
                        continue
                    p = chance(a, None, 'b')
                    gain = ((1-p)*decide(replace(obs, i, 0))[0]
                            + p*decide(replace(obs, i, 1))[0] - mode)
                    if gain > best:
                        best, action = gain, a
        return best, action, tied

    @lru_cache(None)
    def play(batch, obs):
        _, action, tied = decide(obs)
        if action is None:
            misses = sum(x >= 4 and i not in pair
                         for pair in tied for i, x in enumerate(batch))
            return Q(0), Q(misses, len(tied))
        choices = [i for i, x in enumerate(obs) if x == (action, None)]
        answers = [play(batch, replace(obs, i, batch[i]%2)) for i in choices]
        return (1 + sum(q for q, m in answers)/len(choices),
                sum(m for q, m in answers)/len(choices))

    batches = list(combinations(items, size))
    answers = [play(batch, tuple(((i//2)%2, None) for i in batch)) for batch in batches]
    return (sum(q for q, m in answers)/len(batches),
            sum(m for q, m in answers)/len(batches))


if __name__ == '__main__':
    checks = 0
    for train in ((5, 1, 1, 5, 1, 5, 4, 2), (1,)*8, (0, 7, 0, 0, 5, 0, 1, 1)):
        policy = fit(train)
        for items in (tuple(range(8)), (0, 0, 3, 4, 4, 4, 5, 6), (0, 0, 1, 1, 1, 4, 5, 5)):
            test = [items.count(i) for i in range(8)]
            for mode in ('none', 'full', *PRICES):
                observed = evaluate(policy, test, mode, size=4)
                expected = brute(train, items, mode)
                assert observed == expected, (train, test, mode, observed, expected)
                checks += 1
    print(f'{checks} exact comparisons passed (70 batches per comparison).')
