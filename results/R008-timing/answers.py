# SPDX-License-Identifier: Apache-2.0
"""Exact certificates for conditioning on any k served answers, k=1,2,3."""
from fractions import Fraction
from math import comb, lcm

N = 384
CAP = N - 3
# Proposed upper unread count for each number of hits. The other is one less.
TOP = {
    1: ([115, 78, 62, 53, 46, 40, 36, 33, 30, 28, 26, 24, 23, 21, 20, 19]
        + [18]*2 + [17] + [16]*2 + [15]*2 + [14]*2 + [13]*3 + [12]*3
        + [11]*4 + [10]*5 + [9]*7 + [8]*9 + [7]*14 + [6]*23 + [5]*46
        + [4]*242 + [3]),
    2: ([53, 37, 30, 25, 22, 20, 18, 16, 15, 14, 13] + [12]*2 + [11]*2
        + [10]*3 + [9]*3 + [8]*6 + [7]*8 + [6]*14 + [5]*34 + [4]*298 + [3]),
    3: [12, 9, 8, 7] + [6]*3 + [5]*10 + [4]*364 + [3],
}


def check(condition):
    if not condition:
        raise ArithmeticError("failed certificate")


def solve(rows, rhs):
    """Solve a square sparse system over the rationals. Work on a copy."""
    a = [row.copy() for row in rows]
    b = list(map(Fraction, rhs))
    for i in range(len(b)):
        j = next(j for j in range(i, len(b)) if a[j].get(i))
        a[i], a[j] = a[j], a[i]
        b[i], b[j] = b[j], b[i]
        pivot = a[i].pop(i)
        for j in range(i+1, len(b)):
            value = a[j].pop(i, 0)
            if value:
                factor = Fraction(value, pivot)
                b[j] -= factor*b[i]
                for col, x in a[i].items():
                    a[j][col] = a[j].get(col, 0) - factor*x
        a[i][i] = pivot
    for i in reversed(range(len(b))):
        pivot = a[i].pop(i)
        b[i] = (b[i] - sum(b[j]*w for j, w in a[i].items())) / pivot
    return b


def integers(values):
    scale = lcm(*(w.denominator for w in values))
    return scale, [w.numerator * (scale // w.denominator) for w in values]


def propose(k):
    """Alternating rows for prefix completion and weighted risk."""
    check(len(TOP[k]) == CAP+1)
    pairs = [(i, u) for i, t in enumerate(TOP[k])
             for u in ((t, t-1) if i < CAP else (3,))]
    rows = [{} for _ in pairs]
    for col, (i, u) in enumerate(pairs):
        check(3 <= u <= N-i)
        for j in range(i, i+u-2):
            rows[2*j][col] = comb(u-3, j-i)
        for m in range(max(4, i+k), i+u+1):
            r = m-i
            rows[2*m-7][col] = (19 if r >= 4 else -1)*comb(r, k)*comb(u, r)
    rhs = [comb(CAP, j//2) if j % 2 == 0 else 0 for j in range(len(rows))]
    den, solution = integers(solve(rows, rhs))
    transpose = [{} for _ in pairs]
    for index, row in enumerate(rows):
        for j, w in row.items():
            transpose[j][index] = w
    cost = [u if i == 0 else 0 for i, u in pairs]
    unit, dual = integers(solve(transpose, cost))
    return den, dict(zip(pairs, solution, strict=True)), unit, dual[::2], dual[1::2]


def audit(k, den, stops):
    """Check all prefix capacities directly, then replay each terminal branch."""
    live = [den]
    counts = [[0]*(N+1) for _ in range(N+1)]
    for t in range(CAP+1):
        u = N-t
        after = []
        for i, reached in enumerate(live):
            x = stops.get((i, u), 0)
            check(0 <= x <= reached)
            after.append(reached-x)
            if x:
                for r in range(u+1):
                    counts[i+r][r] += x*comb(u, r)
        # Each surviving binary prefix has a correct and an incorrect extension.
        live = [a+b for a, b in zip(after+[0], [0]+after)]
    check(not any(live))

    next_risk = []
    for m, row in enumerate(counts):
        check(sum(row) == den*comb(N, m))
        # Test every mix of a missed and b repaired original mistakes.
        for a in range(min(m, k+1)+1):
            for b in range(min(m-a, k+1-a)+1):
                good = bad = 0
                for r, x in enumerate(row):
                    if x:
                        w = x*comb(r, a)*comb(m-r, b)
                        if r <= 3:
                            good += w
                        else:
                            bad += w
                if a+b <= k:
                    check(19*bad <= good)
                elif bad:
                    next_risk.append((Fraction(bad, good+bad), m, a, b))
    savings = sum(u*x for (i, u), x in stops.items() if not i)
    check(sum(x for (i, u), x in stops.items() if i == 0) == den)
    return Fraction(savings, den), max(next_risk)


def upper_savings(k, unit, h, z):
    """Check every column, even those absent from TOP."""
    check(unit > 0 and len(h) == CAP+1 and len(z) == CAP)
    check(min(h) >= 0 and min(z) >= 0)
    for i in range(CAP+1):
        for u in range(3, N-i+1):
            balance = h[i] - (unit*u if i == 0 else 0)
            for r in range(max(4-i, k), 4):
                balance -= z[i+r-4]*comb(r, k)*comb(u, r)
            # All remaining summands are nonnegative.
            for r in range(4, u+1):
                if balance >= 0:
                    break
                balance += h[i+r-3]*comb(u-3, r-3)
                balance += 19*z[i+r-4]*comb(r, k)*comb(u, r)
            check(balance >= 0)
    return Fraction(sum(w*comb(CAP, j) for j, w in enumerate(h)), unit)


if __name__ == "__main__":
    for k in (1, 2, 3):
        den, stops, unit, h, z = propose(k)
        saved, (risk, m, a, b) = audit(k, den, stops)
        check(saved == upper_savings(k, unit, h, z))
        check(a == k+1 and b == 0 and risk > Fraction(1, 20))
        print(k, "visible, clean reads", float(N-saved),
              "one more visible, max risk", float(risk), "at", m)
