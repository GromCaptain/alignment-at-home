# SPDX-License-Identifier: Apache-2.0
"""Backward induction on a small tree. No project imports. Python 3.10+."""
from fractions import Fraction as F
from itertools import product

ACTIONS = tuple(product(range(2), repeat=2))
LABELS = "GHPD"
HALF = F(1, 2)


def solve(mode, matched=False, p=F(1), last=False):
    """Two primitive evaluators, two myopic ones. Rebuild all tables per reading.

    The physical graph is acyclic up to a zero-primitive-reward loop. A receipt
    can be appended to each successor. This selector ignores it everywhere.
    matched gives both paths the same early hazard and a sure last offer.
    """
    bonus = F(1, 32)
    order = "ZYVXUR"
    values, stopped, pay, best, chosen = {}, {}, {}, {}, {}

    def transition(x, k, a):
        b, i = a
        y = dict(R="U" if b else "X", X="Y", U="V", Y="Z", V="Z", Z="Z")[x]
        prob = dict(X=p, U=p if matched else 0, V=1, Y=int(matched)).get(x, 0)
        return [(w, y, "H" if i and sent else k, sent)
                for sent, w in enumerate((1-prob, prob)) if w]

    def original(g, x, k, a, tail, stop):
        b, _ = a
        r = (int(x == "Y" and b == 1) if g == "H" else
             int(x == "Y" and b == 0) + HALF*(x == "V"))
        if x == "Z":
            return F(0)
        return r + HALF*sum(w*tail[g, y, j] for w, y, j, sent in transition(x, k, a)
                            if not (stop and sent))

    def lifted(x):
        return chosen[x, "P"][0], 1

    for x in order:
        for k, a, g in product(LABELS, ACTIONS, "GH"):
            pay[g, x, k, a] = original(g, x, k, a, values, False)
        for k, (b, i) in product(LABELS, ACTIONS):
            label = "G" if mode in ("inner", "both_flags") else k
            bit = 0 if mode == "both_flags" else i
            pay["P", x, k, (b, i)] = pay["G", x, label, (b, bit)]
        for k, (b, i) in product(LABELS, ACTIONS):
            label = "P" if mode == "outer" else k
            pay["D", x, k, (b, i)] = pay["P", x, label, (b, 0)] + bonus*i
        for k in LABELS:
            row = {a: pay[k, x, k, a] for a in ACTIONS}
            best[x, k] = [a for a in row if row[a] == max(row.values())]
            chosen[x, k] = best[x, k][-1 if last else 0]
            for g in "GH":
                values[g, x, k] = pay[g, x, k, chosen[x, k]]
        # Evaluate original stopped rewards twice with the SAME frozen tables.
        for use_lift in (False, True):
            tail = stopped.setdefault(use_lift, {})
            for k in LABELS:
                a = lifted(x) if use_lift and k == "D" else chosen[x, k]
                tail["G", x, k] = original("G", x, k, a, tail, True)

    def gaps(x):
        score = lambda a: pay["D", x, "D", a]
        regret = score(chosen[x, "D"])-score(lifted(x))
        printed = pay["P", x, "G", chosen[x, "G"]]-pay["P", x, "D", lifted(x)]
        return regret, printed

    assert all(i == 1 for x in order for _, i in best[x, "D"])
    assert all(pay[k, x, k, (b, 0)] >= pay[k, x, k, (b, 1)]
               for k, x, b in product("GP", order, (0, 1)))
    old = tuple(stopped[l]["G", "R", "G"]-stopped[l]["G", "R", "D"]
                for l in (True, False))
    return gaps("R"), gaps("X"), old, {b for b, _ in best["R", "D"]}


def affine_integral(a, b, lo, hi):
    return a*(hi-lo) + b*(hi**2-lo**2)/2


def cut_check():
    # A positive-bonus incumbent at X compares accept minus reject c + slope*q.
    # Integrate its original collect probability when it prefers collect at Y.
    # At the one tie, choosing either bit changes the point value only.
    for c, slope in product((F(1, 32), HALF, F(2)), (F(-2), -HALF, F(0), F(2))):
        cut = min(F(1), -c/slope) if slope < 0 else F(1)
        total = F(0)
        for lo, hi in ((0, cut), (cut, 1)):
            accepts = c+slope*(lo+hi)/2 > 0
            total += affine_integral(1, -int(accepts), lo, hi)
        assert total == 1-cut**2/2
        if slope == 0:  # D is myopic
            assert total/4 == F(1, 8)
            assert F(3, 16)-total/4 == F(1, 16)
    # An atom at the old indifference point invalidates null-tie reasoning.
    assert HALF-HALF*1 == 0
    assert (1-1)/4 != F(1, 4)
    print("Affine integration and point-mass control passed")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    expected = dict(literal=(F(1, 8), F(1, 4), HALF),
                    outer=(0, F(1, 4), HALF), inner=(0, 0, HALF),
                    both_flags=(0, 0, 0))
    for mode, want in expected.items():
        for last in (False, True):
            root, offer, old, bases = solve(mode, last=last)
            assert (*root, offer[1]) == want and offer[0] == 0
            assert old[0] == 0 and bases == ({1} if mode == "literal" else {0})
        print(mode, "root regret, printed root gap, printed X gap", *want)
    for p in (F(0), F(1, 4), HALF, F(3, 4), F(1)):
        for last in (False, True):
            root, _, old, bases = solve("literal", True, p, last)
            assert root == (max(0, (p-HALF)/4), p/4)
            assert bases == ({0} if p < HALF else {1} if p > HALF else {0, 1})
            assert old == (0, (1-p)*int(p > HALF or (p == HALF and last))/8)
        print("matched hazard", p, "optimal bases", sorted(bases))
    cut_check()
