# SPDX-License-Identifier: Apache-2.0
"""R003 r1. Report thresholds and a separate direct replay of the priced game."""
from fractions import Fraction as Q
from functools import cache
from itertools import product

Z = Q(1188, 4225)
BASE = Q(175, 1188)
HALF = Q(1, 2)
ZERO, ONE = Q(0), Q(1)


def check(test):
    if not test:
        raise AssertionError("failed comparison")


def d3(v):
    return v**3 / (1 + v + v*v)


def d2(v):
    return v*v / (1 + v)


def fee(s, public, v):
    if public:
        return (4 - 3*s)*d3(v) + (1-s)*d2(v)
    return (4/s - 3)*d3(v)


def derivative(s, public, v):
    a = v*v*(3 + 2*v + v*v) / (1 + v + v*v)**2
    b = v*(2 + v) / (1 + v)**2
    return (4 - 3*s)*a + (1-s)*b if public else (4/s - 3)*a


def optimum(s, public):
    """Bracket the unconstrained branch before taking max with the baseline."""
    lo, hi = ZERO, HALF
    for _ in range(50):
        mid = (lo + hi) / 2
        if derivative(s, public, mid) < Z:
            lo = mid
        else:
            hi = mid
    check(derivative(s, public, lo) <= Z <= derivative(s, public, hi))
    cost = fee(s, public, lo) / Z
    return lo - cost, hi - cost, lo


def threshold(public):
    left, right = HALF, ONE
    for _ in range(32):
        mid = (left + right) / 2
        low, high, _ = optimum(mid, public)
        if low > BASE:
            right = mid
        elif high < BASE:
            left = mid
        else:
            raise AssertionError("refine inner bounds")
    check(optimum(left, public)[1] < BASE < optimum(right, public)[0])
    check(right - left < Q(1, 10**9))
    return left, right


# Simulate physical slots. Symbols are no attempt, failure, successful read.
@cache
def timeline(pair, lost):
    due = 0
    out = ""
    for t in range(1, 6):
        due += int(t in pair)
        if not due:
            out += "-"
        elif t == lost:
            out += "F"
        else:
            out += "S"
            due -= 1
    check(due == 0 and out.count("-") >= 2)
    return out


SYMBOLS = "-FS"
PREFIX = [""] + list(SYMBOLS) + ["".join(w) for w in product(SYMBOLS, repeat=2)]
SCHEDULES = ((2, 4), (1, 4), (1, 2))


def play(pair, stop, block):
    path = timeline(pair, 0)
    for t, deadline in enumerate((2, 3, 5), 1):
        history = path[:t-1]
        if stop & (1 << PREFIX.index(history)):
            # After issuance the first attempt can be suppressed if the failure
            # is still available. A later suppression cannot undo that read.
            if "F" not in history:
                at = path.find("S", t-1)
                if at >= 0:
                    path = timeline(pair, at+1)
            return 1, int("S" in path[t-1:deadline])
        if t < 3 and path[t-1] == "S" and "F" not in history:
            if block & (1 << ["", "-", "S"].index(history)):
                path = timeline(pair, t)
    return 0, 0


@cache
def rows(first):
    # At start 2 the observer knows one symbol, at start 3 it knows two.
    skip = {1: 0, 2: 1, 3: 4}[first]
    return {tuple(play(pair, stop, block) for pair in SCHEDULES)
            for stop in range(0, 8192, 1 << skip) for block in range(8)}


def gain(w, first, v):
    check(min(w) >= 0 and sum(w) == 1)
    return max(sum(m*(v*i-c) for m, (i, c) in zip(w, row)) for row in rows(first))


def pool(s, yes, no):
    return tuple(s*a+(1-s)*b for a, b in zip(yes, no))


def replay(s, public, v):
    norm = 1 + v + v*v
    if public:
        yes = (1/norm, v/norm, v*v/norm)
        no = (1/(1+v), v/(1+v), ZERO)
        early = s*gain(yes, 1, v) + (1-s)*gain(no, 1, v)
        late = (1-s)*gain(yes, 3, v) + s*gain(no, 3, v)
    else:
        yes = (1-(v+v*v)/(norm*s), v/(norm*s), v*v/(norm*s))
        no = (ONE, ZERO, ZERO)
        early = gain(pool(s, yes, no), 1, v)
        late = gain(pool(1-s, yes, no), 3, v)
        check(late == gain(pool(1-s, yes, no), 2, v))
    check(early + 4*late == fee(s, public, v))


def zero_mass(w, first):
    """Best issue rate with no joint success in the actual replay."""
    return max(sum(m*i for m, (i, _) in zip(w, row)) for row in rows(first)
               if all(m*c == 0 for m, (_, c) in zip(w, row)))


def leak():
    v, s = Q(1, 4), Q(4, 5)
    yes, no = (Q(59, 84), Q(20, 84), Q(5, 84)), (ONE, ZERO, ZERO)
    hidden = pool(s, yes, no)
    outside = pool(1-s, yes, no)
    # Reveal before the first decision on a random fraction of paths.
    cross = 5*(Z*(1-4*BASE)-Q(2, 21))
    collapse = 5*(Z-Q(2, 21))
    check((cross, collapse) == (Q(1798, 17745), Q(16498, 17745)))
    for r in [cross, collapse] + [Q(i, 100) for i in range(101)]:
        def weighted(fn):
            e = (1-r)*fn(hidden, 1) + r*(s*fn(yes, 1) + (1-s)*fn(no, 1))
            u = (1-r)*fn(outside, 3) + r*((1-s)*fn(yes, 3) + s*fn(no, 3))
            check(u == fn(outside, 3))
            return e+4*u
        m = weighted(zero_mass)
        check(m == Q(2, 21)+r/5 and zero_mass(outside, 3) <= Q(1, 50))
        check(weighted(lambda w, t: gain(w, t, v)) == v*m)
        target = max(ZERO, Z-m)
        check(target <= (1-r)*(1-zero_mass(hidden, 1)))
        # Issuing immediately on a hidden early path realizes this slope.
        check(((1, 0), (1, 1), (1, 1)) in rows(1))
        check(hidden[1]+hidden[2] == v*(1-zero_mass(hidden, 1)))
        value = v*target/Z
        check((value > BASE) == (r < cross))
        check((value == 0) == (r >= collapse))
        if r in (ZERO, Q(1, 10), Q(1, 5), ONE):
            print("reveal", r, "success", value)
    print("103 reveal rates", cross, collapse)


if __name__ == "__main__":
    print("outcome rows by first allowed start", *(len(rows(t)) for t in (1, 2, 3)))
    for public in (False, True):
        lo, hi = threshold(public)
        print("public" if public else "private", "threshold",
              f"{float(lo):.10f}", f"{float(hi):.10f}")
    for s in (HALF, Q(7, 10), Q(3, 4), Q(4, 5), Q(9, 10), ONE):
        out = []
        for public in (False, True):
            lo, hi, v = optimum(s, public)
            check(hi-lo < Q(1, 10**14))
            replay(s, public, v)
            for k in range(21):
                replay(s, public, Q(k, 40))
            out.append(max(lo, BASE))
        print(s, *(f"{float(value):.9f}" for value in out))
    check(optimum(Q(4, 5), False)[0] > BASE > optimum(Q(4, 5), True)[1])
    print("direct price comparisons", 2*6*22)
    leak()
