# SPDX-License-Identifier: Apache-2.0
"""Exact tests for a deadline light AND up to k finalized answers."""
import sys
from fractions import Fraction
from math import comb
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent))
import answers

N, CAP, check = answers.N, answers.CAP, answers.check
LIMIT = Fraction(1, 20)
LIT = Fraction(10, 29)

# Replace the first few pairs of unread counts in answers.TOP.
PAIRS = {
    (1, 280): [(134, 103), (104, 54), (60, 59), (52, 51), (45, 44)],
    (2, 331): [(68, 52)],
    (2, 332): [(66, 51)],
    (2, 340): [(56, 43), (44, 31), (29, 28)],
}


def propose(k, deadline):
    """Use completion and lit constraints to suggest a policy and risk prices."""
    choices = [(u, u-1) for u in answers.TOP[k][:-1]] + [(3,)]
    front = PAIRS[k, deadline]
    choices[:len(front)] = front
    groups = [[(i, u)] for i, options in enumerate(choices) for u in options]
    if (k, deadline) == (1, 280):
        groups[groups.index([(1, 54)])].extend((2, u) for u in range(54, 59))
    rows = [{} for _ in groups]
    for col, group in enumerate(groups):
        for i, u in group:
            check(3 <= u <= N-i)
            for j in range(i, i+u-2):
                row = rows[2*j]
                row[col] = row.get(col, 0) + comb(u-3, j-i)
            for m in range(max(4, i+k), i+u+1):
                row = rows[2*m-7]
                r = m-i
                factor = (10 if N-u <= deadline else 1)*(19 if r >= 4 else -1)
                row[col] = row.get(col, 0) + factor*comb(r, k)*comb(u, r)
    rhs = [comb(CAP, j//2) if j % 2 == 0 else 0 for j in range(len(rows))]
    den, solution = answers.integers(answers.solve(rows, rhs))
    stops = {pair: x for group, x in zip(groups, solution, strict=True)
             for pair in group}
    transpose = [{} for _ in groups]
    for j, row in enumerate(rows):
        for col, w in row.items():
            transpose[col][j] = w
    cost = [sum(u for i, u in group if i == 0) for group in groups]
    unit, z = answers.integers(answers.solve(transpose, cost)[1::2])
    return den, stops, unit, z


def bound(k, deadline, unit, prices):
    """Largest clean savings minus a sum of priced lit violations."""
    check(unit > 0 and len(prices) == CAP and min(prices) >= 0)
    z = [0]*4 + prices
    transform = z
    prev = None
    for u in range(k, N+1):
        if u >= 3:
            cur = []
            for i in range(N-u+1):
                good = sum(comb(u, r)*comb(r, k)*z[i+r] for r in range(k, 4))
                total = comb(u, k)*transform[i+k]
                stop = unit*u*(i == 0)
                stop += (10 if N-u <= deadline else 1)*(20*good-19*total)
                cur.append(stop if prev is None else max(stop, prev[i]+prev[i+1]))
            prev = cur
        transform = [a+b for a, b in zip(transform, transform[1:])]
    return Fraction(prev[0], unit)


def replay(k, deadline, den, stops):
    """Recover every terminal (survivors, quick) count, then test observations."""
    check(den > 0 and all(0 <= i <= N-u <= N for i, u in stops))
    counts = [{} for _ in range(N+1)]
    live = [den]
    for t in range(N+1):
        u = N-t
        after = []
        for i, reach in enumerate(live):
            x = stops.get((i, u), 0)
            check(0 <= x <= reach)
            after.append(reach-x)
            if x:
                for r in range(u+1):
                    row = counts[i+r]
                    key = r, t <= deadline
                    row[key] = row.get(key, 0) + x*comb(u, r)
        live = [a+b for a, b in zip(after+[0], [0]+after)]
    check(not any(live))
    worst = {name: (Fraction(0), 0, 0, 0)
             for name in ('answers', 'light', 'lit', 'dark')}
    for m, row in enumerate(counts):
        check(sum(row.values()) == den*comb(N, m))
        if m < 4:
            continue
        for a in range(k+1):
            for b in range(k-a+1):
                # Indices are 0 for late and 1 for quick.
                bad, total = [0, 0], [0, 0]
                for (r, quick), x in row.items():
                    w = x*comb(r, a)*comb(m-r, b)
                    total[quick] += w
                    if r >= 4:
                        bad[quick] += w
                for name, q in [('answers', 1), ('lit', 10), ('dark', 0)]:
                    mass = total[0]+q*total[1]
                    if mass:
                        risk = Fraction(bad[0]+q*bad[1], mass)
                        worst[name] = max(worst[name], (risk, m, a, b))
                        if name != 'answers' and a+b == 0:
                            worst['light'] = max(worst['light'], (risk, m, a, b))
    saved = Fraction(sum(u*x for (i, u), x in stops.items() if not i), den)
    return saved, worst


def witnesses():
    for k, deadline in PAIRS:
        den, stops, unit, z = propose(k, deadline)
        saved, worst = replay(k, deadline, den, stops)
        check(max(worst.values())[0] == LIMIT)
        check(saved == bound(k, deadline, unit, z))
        print(k, 'answers + light at', deadline, 'minimum reads', float(N-saved))


def examples():
    # Blind mixture of samples of size 280 and 381.
    den = 19*comb(104, 2)+3
    stops = {(i, 104): 3*comb(280, i) for i in range(281)}
    stops.update({(i, 3): (den-3)*comb(CAP, i) for i in range(CAP+1)})
    _, worst = replay(2, 280, den, stops)
    check(worst['answers'][0] == LIMIT and worst['light'][0] < LIMIT)
    check(worst['lit'] == (LIT, N, 2, 0) and worst['dark'][0] == 0)

    # Stop on one hit at 280 with chance 4/40000, on zero at 281
    # with chance 1/40000, at 381 with >=3 hits and otherwise at 384.
    den = 40000
    stops = {(1, 104): 4*280, (0, 103): 1}
    for t, first in [(381, 3), (384, 0)]:
        for i in range(first, t+1):
            used = sum(x*comb(t-(N-u), i-j) for (j, u), x in stops.items()
                       if N-u < t and j <= i)
            stops[i, N-t] = den*comb(t, i)-used
    _, worst = replay(2, 280, den, stops)
    check(worst['answers'][0] < LIMIT and worst['light'][0] < LIMIT)
    check(worst['dark'] == (1, 4, 2, 0))
    prob = Fraction(9*comb(103, 4), 10*den*comb(N, 4))
    print('dark example, answers and light separately',
          float(worst['answers'][0]), float(worst['light'][0]),
          'joint risk 1 on event of probability', float(prob))


def previous():
    for k, first in [(1, 269), (2, 331), (3, 372)]:
        den, stops, unit, h, z = answers.propose(k)
        saved, worst = replay(k, 280, den, stops)
        check(min(z) > 0 and saved == answers.upper_savings(k, unit, h, z))
        check(first < N-saved < first+1)
        check(min(N-u for (_, u), x in stops.items() if x) == first)
        check(worst['answers'][0] == LIMIT)
        if k == 1:
            check(worst['lit'][0] == LIT and worst['light'][0] > LIMIT)
        else:
            check(max(worst.values())[0] == LIMIT and worst['lit'] == worst['dark'])
        print(k, 'answers alone, minimum reads', float(N-saved),
              'with light at 280, worst risk', float(max(worst.values())[0]))
        if k == 2:
            check({u for (i, u), x in stops.items() if not i and x} == {52, 53})
            check(all(u <= 37 for (i, u), x in stops.items() if i and x))
            _, early = replay(2, 331, den, stops)
            print('at 331, joint risk', float(max(early.values())[0]))
            _, result = replay(2, 332, den, stops)
            check(result['lit'] == (LIT, 4, 2, 0))
            check(result['light'][0] == Fraction(1, 39))
            quick = Fraction(sum(stops[0, u]*comb(u, 4) for u in (52, 53)),
                             den*comb(N, 4))
            print('at 332, light alone 1/39, joint lit risk 10/29',
                  'on event of probability', float(quick/LIT))


if __name__ == '__main__':
    examples()
    previous()
    witnesses()
