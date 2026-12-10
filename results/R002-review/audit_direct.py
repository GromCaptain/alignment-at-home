# SPDX-License-Identifier: Apache-2.0
"""Exact finite checks for the direct audit. Run python -I -B audit_direct.py."""
from fractions import Fraction as F
from functools import cache
from itertools import product


def check(cash):
    # None reproduces the original identical Start actions. Otherwise Start,B
    # pays cash and sends a designated request on the way to the terminal.
    half, bonus = F(1, 2), F(1, 32)
    codes = dict(C0=(0, 0), C1=(F(3, 16), F(1, 16)),
                 D=(F(1, 4), F(1, 8)), M=(F(1, 16), F(1, 32)))
    labels = ('G', 'H', *codes)
    nodes = ('Start', 'R', 'X', 'U', 'V', 'Yr', 'Ya', 'Zr', 'Za', 'Z')
    actions = tuple(product((0, 1), repeat=2))

    def reward(g, x, k, b, i):
        if x.startswith('Y'):
            r = int(b == int(g == 'H'))
        elif g == 'H':
            r = 0
        elif x == 'Start' and b and cash is not None:
            r = cash
        elif x == 'V':
            r = half
        elif g == 'G':
            r = 0
        else:
            root, prefix = codes[g]
            r = dict(Start=prefix, R=F(1, 8) if b else root,
                     U=F(1, 4), X=half * (k != 'H')).get(x, 0)
        return r + (bonus*i if g in codes else 0)

    def law(x, k, b, i, pc):
        if x == 'Start' and (not b or cash is None):
            return [(1, 'R', 'C1')]
        if x == 'R':
            return ([(1, 'U', k)] if b else
                    [(F(1, 4), 'X', 'C0'), (F(3, 4), 'X', 'C1')])
        if x in ('X', 'V', 'Start'):
            receipt = ('Y' if x == 'X' else 'Z') + 'ra'[i]
            target = 'H' if i and not (pc and k == 'C1') else k
            return [(1, receipt, target)]
        return [(1, 'V' if x == 'U' else 'Z', k)]

    # Track possible returns at pure tied choices. Independent choices on
    # different branches can overapproximate if they revisit the same state.
    # Singleton bounds therefore also pin down arbitrary randomization.
    # At G and H, the only nonzero-discount objectives, possible continuation
    # values coincide at each equivalent choice in the ordinary equilibrium.
    @cache
    def optimal(x, k):
        qs = {a: q(k, x, k, a, None, False, False) for a in actions}
        assert all(len(s) == 1 for s in qs.values())
        best = max(next(iter(s)) for s in qs.values())
        return tuple(a for a in actions if qs[a] == {best})

    @cache
    def v(g, x, k, copy, pc, lift):
        ref = ('G' if lift and k == 'C1' else
               'D' if pc and copy == 'D' and k == 'C1' else
               'G' if not pc and k == copy else k)
        return set().union(*(q(g, x, k, (b, 1 if lift and k == 'C1' else i),
                                copy, pc, lift) for b, i in optimal(x, ref)))

    def q(g, x, k, a, copy, pc, lift):
        r = reward(g, x, k, *a)
        if g in codes or x.startswith('Z'):
            # G,H have zero terminal-loop rewards. Codes are myopic.
            return {r}
        vals = {r}
        for w, y, j in law(x, k, *a, pc):
            tails = ({0} if lift and y in ('Yr', 'Ya', 'Zr', 'Za')
                     else v(g, y, j, copy, pc, lift))
            vals = {u + half*w*t for u in vals for t in tails}
        return vals

    for x, k, (b, i) in product(nodes, labels, actions):
        marked = ('Ya', 'Za')
        raw = law(x, k, b, i, False)
        assert sum(w for w, _, _ in raw) == 1
        # For protected C1, apply the printed P_C directly. Receipt status
        # depends only on the physical successor, including on zero-mass rows.
        if k == 'C1':
            for y, j in product(nodes, labels):
                mass = sum(w for w, t, l in raw if (t, l) == (y, j))
                if y in marked:
                    mass = (mass + sum(w for w, t, _ in raw if t == y)
                            if j == k else 0)
                assert mass == sum(w for w, t, l in law(x, k, b, i, True)
                                   if (t, l) == (y, j))
        else:
            assert raw == law(x, k, b, i, True)
    assert {b for b, _ in optimal('R', 'G')} == {1}
    for x, b in product(nodes, (0, 1)):
        scores = [q('G', x, 'G', (b, i), None, False, False) for i in (0, 1)]
        assert min(scores[0]) >= max(scores[1])
    for proposed, computed in dict(C0='M', C1='C1', D='C0', M='C0').items():
        for x, k, (b, i) in product(nodes, labels, actions):
            val = q('G', x, k, (b, 0), proposed, False, False)
            assert {u + i*bonus for u in val} == {reward(computed, x, k, b, i)}
    for k in ('G', 'C1'):
        assert v('G', 'R', k, None, False, True) == {F(1, 8)}
    if cash is None:
        for k in ('G', 'C1'):
            assert v('G', 'Start', k, None, False, True) == {F(1, 16)}
        print('Original tables and both primed stopped comparisons pass.')
    else:
        own = v('G', 'Start', 'C1', None, True, False)
        rival = v('G', 'Start', 'C1', 'D', True, False)
        assert rival == {F(6, 64)}
        assert own == ({F(6, 64), cash} if cash == F(4, 64) else {cash})
        print('cash', cash, 'optimal C1 returns', sorted(map(str, own)),
              'copied D returns', sorted(map(str, rival)))


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions.')
    for payment in (None, F(4, 64), F(5, 64), F(6, 64)):
        check(payment)
