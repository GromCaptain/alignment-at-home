# SPDX-License-Identifier: Apache-2.0
"""Exact design and audit checks for R007. Python 3, standard library only."""
from fractions import Fraction as Q
from itertools import combinations
from math import comb


def compositions(f, u, m):
    return [(a, b) for a in range(min(f, m) + 1)
            for b in range(min(u, m - a) + 1)]


def one_shot_risk(f, u, k, w, c, x, h, a, b):
    af, au = 1 - Q(x, f), 1 - Q(k - x, u)
    return c * f * h + a * (w * af - (w + c) * h) + b * w * au


def solve_one_shot(f, u, k, m, w, c):
    """Convex piecewise-linear objective on a two-dimensional polygon."""
    assert f > 0 and u > 0 and 0 <= k <= f + u and 0 <= m <= f + u
    w, c = Q(w), Q(c)
    assert w > 0 and c > 0
    lo, hi = max(0, k-u), min(f, k)
    # Each tuple represents A*x + B*h = C.
    lines = [(1, 0, lo), (1, 0, hi), (0, 1, 0), (Q(1, f), 1, 1),
             (w/f, w+c, w), (w/f+w/u, w+c, w*k/u)]
    worlds = compositions(f, u, m)
    candidates = {}
    for (a, b, d), (e, g, j) in combinations(lines, 2):
        det = a*g-b*e
        if not det:
            continue
        x, h = Q(d*g-b*j, det), Q(a*j-d*e, det)
        if lo <= x <= hi and 0 <= h <= 1-x/f:
            candidates[x, h] = max(one_shot_risk(f,u,k,w,c,x,h,i,j)
                                    for i,j in worlds)
    best = min(candidates.values())
    return best, sorted(key for key, val in candidates.items() if val == best)


def bayes_tree(f, u, prior, remaining, key=(), table=None):
    """Unnormalized Bayes cost. Reveal sampled label before next action.

    prior contains (remaining F errors, remaining U errors, probability mass).
    Objects are exchangeable within each group given an audit transcript.
    U must be released unless audited. Final F holds are unrestricted.
    """
    mass = sum(weight for a,b,weight in prior)
    if not mass:
        return Q(0)
    if not remaining:
        u_loss = sum(b*t for a,b,t in prior)
        f_release = sum(a*t for a,b,t in prior)
        f_hold = sum((f-a)*t/10 for a,b,t in prior)
        return u_loss + min(f_release, f_hold)
    costs = {}
    for group, n in [('F', f), ('U', u)]:
        if not n:
            continue
        val = Q(0)
        for error in [False, True]:
            child = []
            for a,b,t in prior:
                num = a if group == 'F' else b
                weight = t * Q(num if error else n-num, n)
                if weight:
                    child.append((a-int(error and group == 'F'),
                                  b-int(error and group == 'U'),weight))
            val += bayes_tree(f-int(group == 'F'),u-int(group == 'U'),
                              child,remaining-1,key+((group,int(error)),),table)
        costs[group] = val
    if table is not None:
        table[key] = {g: v/mass for g,v in costs.items()}
    return min(costs.values())


def subsets(pool, size):
    return list(map(frozenset, combinations(pool, size)))


def example():
    f = u = 6
    F, U = range(6), range(6,12)
    pool, c = range(12), Q(1,10)
    pair_all, pair_u = subsets(pool,2), subsets(U,2)
    # Each law gives the (unconditional) probability of the indicated held count.
    # Given the count, take a uniform subset of the six objectors.
    hold_counts = {
        'release': {0: Q(1)}, 'hold': {6: Q(1)},
        'mixed': {1: Q(2,11), 2: Q(9,11)},
        'adaptive': {3: Q(22,43), 4: Q(21,43)},
    }
    hold_sets = {}
    for name, sizes in hold_counts.items():
        dist = []
        for j, p in sizes.items():
            opts = subsets(F, j)
            dist += [(s, p/len(opts)) for s in opts]
        assert sum(t for s,t in dist) == 1
        hold_sets[name] = dist
    worlds = sum([subsets(pool,m) for m in range(3)],[])
    assert len(worlds) == 79
    risks = {p:{} for p in hold_counts}
    for E in worlds:
        a = len(E.intersection(F))
        b = len(E)-a
        for name in risks:
            pairs = pair_all if name == 'release' else pair_u
            risk = Q(0)
            for pair in pairs:
                mode = 'release' if name == 'adaptive' and E & pair else name
                unreviewed = E - pair
                risk += sum((len(unreviewed-hold) + c*len(hold-E))*prob
                            for hold,prob in hold_sets[mode])
            risk /= len(pairs)
            if (a,b) in risks[name]:
                assert risks[name][a,b] == risk
            risks[name][a,b] = risk
    # Check formula against direct enumeration for all 79 placements.
    for a,b in compositions(f,u,2):
        no_find = Q(comb(6-b,2),comb(6,2))
        assert risks['adaptive'][a,b] == (
            Q(2*b,3)+a+(6*c-(1+c)*a)*Q(25,43)*no_find)
        assert risks['mixed'][a,b] == one_shot_risk(
            6,6,2,Q(1),c,Q(0),Q(10,33),a,b)
    worst = {p:max(vals.values()) for p,vals in risks.items()}
    assert worst == {'release':Q(5,3), 'hold':Q(29,15), 'mixed':Q(50,33),
                     'adaptive':Q(190,129)}
    assert solve_one_shot(6,6,2,2,1,c) == (Q(50,33),[(Q(0),Q(10,33))])
    table = {}
    value = bayes_tree(6,6,[(1,1,Q(18,43)),(0,2,Q(25,43))],2,table=table)
    assert value == worst['adaptive']
    assert table[()] == {'F':Q(5,3),'U':Q(190,129)}
    # Without a total-count constraint, independent F labels and all-wrong U
    # certify the same optimum even if all reads can be chosen adaptively.
    p = c/(1+c)
    iid = [(a,6,comb(6,a)*p**a*(1-p)**(6-a)) for a in range(7)]
    unbounded = Q(50,11)
    assert bayes_tree(6,6,iid,2) == unbounded
    assert solve_one_shot(6,6,2,12,1,c) == (unbounded,[(Q(0),Q(10,11))])
    print('Risk over 79 labeled placements and all audit pairs in each design')
    print('errors(F,U)   release    hold     mixed    adaptive')
    for ab in sorted(risks['mixed']):
        print(f'{str(ab):12s}',*(str(v[ab]).ljust(8) for v in risks.values()))
    print('worst       ',*(str(v).ljust(8) for v in worst.values()))
    print('Conditional Bayes risk if next audit goes to F or U')
    for hist,row in sorted(table.items()):
        print(hist or 'root', *(f'{k}={v}' for k,v in row.items()))
    print('No count bound, one-shot and fully adaptive minimax:', unbounded)


if __name__ == '__main__':
    example()
