# SPDX-License-Identifier: Apache-2.0
"""Exact power envelope for a fixed alternative and balanced verification."""
import argparse
import json
from fractions import Fraction as Q
from math import comb, lcm
from pathlib import Path


def probability_counts(size, t):
    return [[comb(m, x)*comb(size-m, t-x) for x in range(t+1)]
            for m in range(size+1)]


def instance(g, d, m, n, t):
    """Keep only cells contributing positive true issue mass at the alternative."""
    assert 0 <= t < min(g, d) and 0 <= m <= g and 0 <= n <= d
    den = comb(g, t)*comb(d, t)
    ug, ud = probability_counts(g, t), probability_counts(d, t)
    assert all(sum(row) == comb(g, t) for row in ug)
    assert all(sum(row) == comb(d, t) for row in ud)

    def valid(i, j, x, y):
        return Q(j-y, d-t) < min(Q(1, 2), Q(i-x, g-t))

    cells = [(x, y) for x in range(t+1) for y in range(t+1)
             if ug[m][x]*ud[n][y] and valid(m, n, x, y)]
    reward = [ug[m][x]*ud[n][y] for x, y in cells]
    constraints = {}
    for i, row in enumerate(ug):
        for j, col in enumerate(ud):
            bad = [row[x]*col[y] if row[x]*col[y] and not valid(i,j,x,y) else 0
                   for x,y in cells]
            if 20*sum(bad) > den:  # Otherwise even issuing everywhere here is safe.
                constraints[i,j] = bad
    return den, cells, reward, constraints


def common(probs):
    scale = lcm(*(p.denominator for p in probs))
    return scale, [int(scale*p) for p in probs]


def dot(u, v):
    return sum(a*b for a,b in zip(u,v) if a and b)


def solve(den, reward, constraints):
    """Dual simplex with constraint generation. Exact checks below certify the result."""
    cap = Q(den, 20)
    size = len(reward)
    # z_i = 1 - issue_i. Minimize reward dot z. A constraint row is
    # basic = rhs - coefficients dot nonbasic. Its last entry is rhs.
    # The objective row stores reduced costs and the negated constant.
    nonbasic = list(range(size))
    reduced = list(map(Q, reward)) + [Q(0)]
    rows = {size+i: [Q(i == j) for j in range(size)] + [Q(1)] for i in range(size)}
    population = {}
    while True:
        issue = [1-rows[i][-1] if i in rows else Q(1) for i in range(size)]
        scale, units = common(issue)
        worst, key = max(((dot(bad, units), key) for key,bad in constraints.items()),
                         default=(0, None))
        if worst <= cap*scale:
            dual = {population[k]: r for k,r in zip(nonbasic, reduced)
                    if k in population and r}
            return issue, dual

        bad = constraints[key]
        slack = 2*size + len(population)
        population[slack] = key
        # New slack = cap - sum bad_i (1-z_i). Substitute basic z variables.
        row = [-Q(bad[i]) if i < size else Q(0) for i in nonbasic] + [cap-sum(bad)]
        for i, coeff in enumerate(bad):
            if coeff and i in rows:
                row = [a + coeff*b for a,b in zip(row, rows[i])]
        rows[slack] = row

        while any(row[-1] < 0 for row in rows.values()):
            leave = min(i for i,row in rows.items() if row[-1] < 0)
            row = rows.pop(leave)
            col = min((j for j in range(size) if row[j] < 0),
                      key=lambda j: (-reduced[j]/row[j], nonbasic[j]))
            enter, nonbasic[col] = nonbasic[col], leave
            pivot = row[col]
            row[col] = Q(1)
            row = [a/pivot for a in row]

            def eliminate(other):
                mult = other[col]
                if not mult:
                    return other
                other[col] = Q(0)
                return [a-mult*b for a,b in zip(other, row)]

            reduced = eliminate(reduced)
            for i in rows:
                rows[i] = eliminate(rows[i])
            rows[enter] = row


def certify(g, d, m, n, t):
    """Verify matching feasible power and dual bound without trusting solver pivots."""
    den, cells, reward, constraints = instance(g, d, m, n, t)
    issue, dual = solve(den, reward, constraints)
    assert len(issue) == len(cells) and all(0 <= p <= 1 for p in issue)
    assert all(mult >= 0 for mult in dual.values())
    scale, units = common(issue)
    assert all(20*dot(bad, units) <= den*scale for bad in constraints.values())
    lower = Q(dot(reward, issue), den)
    excess = [max(0, c-sum(mult*constraints[key][i] for key,mult in dual.items()))
              for i,c in enumerate(reward)]
    upper = sum(dual.values(), Q())/20 + Q(sum(excess), den)
    assert lower == upper
    return lower, {c:p for c,p in zip(cells,issue) if p}, dual


def main():
    if not __debug__:
        raise RuntimeError('Run with assertions enabled')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('cells', nargs='?', type=Path, default=Path(__file__).with_name('cells.json'))
    parser.add_argument('--witness', action='store_true', help='print exact nonzero primal and dual entries')
    args = parser.parse_args()
    data = json.loads(args.cells.read_text(encoding='utf-8'))
    # Check every smaller look separately. Also include the archived look
    # and all admissible looks for the negative result.
    cases = [('Neighbor', 'original', 11, 9), ('Neighbor', 'reversed', 11, 8),
             ('GPTInst', 'original', 12, 12), ('GPTInst', 'reversed', 30, None)]
    for split, order, last, expected in cases:
        c = data['LLMBar/Adversarial/'+split][order]['cells']
        g = c[0]+c[1]+c[4]+c[5]
        d = sum(c)-g
        m, n = c[4]+c[5], c[2]+c[3]
        print(split, order, 'G,D,m,n', g,d,m,n)
        values = []
        for t in range(last+1):
            power, issue, dual = certify(g,d,m,n,t)
            values.append(power)
            print(t, f'{float(power):.9f}')
            if args.witness:
                print('exact', power)
                for label, entries in [('issue', issue), ('dual', dual)]:
                    print(label, ' '.join(f'{key}={value}' for key,value in sorted(entries.items())))
        first = next((t for t,p in enumerate(values) if p >= Q(4,5)), None)
        assert first == expected
        if first is None:
            assert last == min(g,d)-1 and values.index(max(values)) == 17
            assert values[-1] == Q(9,460)
        print('First balanced t reaching 80 percent:', first)


if __name__ == '__main__':
    main()
