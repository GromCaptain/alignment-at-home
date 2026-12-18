# SPDX-License-Identifier: Apache-2.0
"""R004 r1 C/D. Exact synthetic check. CPython 3.12.2, python -I -S -B rotation.py"""
from collections import Counter
from fractions import Fraction as F
from itertools import product

bits = (0, 1)
types = list(product(bits, repeat=3))

for a, n, p, y in product(bits, repeat=4):
    z = a*n + (1-a)*(1-y)
    w = a*p*(1-y)
    delta = a*(1-y)*(n+p-1)
    assert a*(n != y) == a - z + 1-y - 2*w + 2*delta

seen, edges = Counter(), Counter()
for offset, k in product(bits, range(12)):
    old = [16 + offset + 2*j for j in range(12)]
    i = old[k]
    new = [x + (x >= i) for x in old]
    used = list(range(1, 15)) + [i] + [v for x in new for v in (x, x+1)]
    assert len(set(used)) == len(used) == 39 and max(used) <= 60
    assert 60-len(used)+len(new) == 33 and new[k] == i+1
    seen[i] += 1
    edges.update(new)
assert seen == Counter(range(16, 40)) and max(edges.values()) == 12
old_edges = Counter({x: 12 for x in range(16, 40)})
assert edges - old_edges == Counter({40: 12})
assert old_edges - edges == Counter(range(16, 40, 2))
print("Probe layouts", sum(seen.values()), "largest edge count", max(edges.values()))

# In each interior cell condition on branch and adjacent P bits.
# For the hard pair also test equality of each possible single-booking view.
views = {}
for world in ("Stable", "Alternating", "Low", "High"):
    table = Counter()
    q = z = w = complement = F(0)
    for flag, a, p in product(bits, repeat=3):
        if not flag and a != p:
            continue
        if flag and world in ("Stable", "Alternating"):
            if (a != p) != (world == "Alternating"):
                continue
        hard = world in ("Low", "High")
        mass = F(1, 10) if not flag else F(1 if hard else 2, 5)
        view = Counter()
        for coin, flip in product(bits, repeat=2):
            y = coin if flag else p
            n = y ^ (1-p) if flag else 1-p
            if hard and flag and ((a == p) == (world == "High")):
                n ^= flip
            v = mass/4
            table[n, p, y] += v
            q += v*a*(n != y)
            z += v*(a*n + (1-a)*(1-y))
            w += v*a*p*(1-y)
            complement += v*(1-a)*p*(1-y)
            view["N", n] += 1
            view["PY", p, y] += 1
        if hard:
            key = (flag, a, p)
            if world == "Low":
                views[key] = view
            else:
                assert views[key] == view
    assert [20*table[t] for t in types] == (
        [1,3,3,3,5,1,1,3] if hard else [0,4,4,2,6,0,0,4])
    assert w + complement == F(1, 5)
    b = 1 - z - 2*w
    rate = F(7, 50) + q/5
    assert z == F(1, 2) and abs(q-b) <= F(1, 10)
    if hard:
        assert b == F(3, 10) and abs(q-b) == F(1, 10)
    else:
        assert q == b
    assert 100*rate == dict(Stable=16, Alternating=24, Low=18, High=22)[world]
    print(world, "Z W B q mismatch", z, w, b, q, rate)


# Fixed design, no late releases. Binomial CDF from exact counts of strings.
def cdf(n, k, p):
    x, y = p.numerator, p.denominator-p.numerator
    term = y**n
    value = term
    for j in range(1, k+1):
        term, remainder = divmod(term*(n+1-j)*x, y*j)
        assert not remainder
        value += term
    return F(value, (x+y)**n)


low = F(5, 6)**25
upper = [F(94, 100)**150]
for j in range(60):
    # For w in [j/1000,(j+1)/1000], use opposite endpoints for the two factors.
    z_min = F(7, 12) - 2*F(j+1, 1000)
    upper.append((1-F(j, 1000))**150 * cdf(500, 269, z_min))
high = max(upper)
power = (1-F(1, 5)**25)*cdf(500, 269, F(1, 2))
assert low+high < F(1, 20) and power > F(19, 20)
print("False decisions, bounds", float(low), float(high), float(low+high))
print("Alternating power", float(power))


# Full-support test. A route specifies the first display, then the
# continuation on 0 and 1 (honor, standard, fast). No private form after N.
routes = ["direct", "N"] + ["P"+a+b for a, b in product("-s", "-sf")]


def outcomes(route, delays):
    for n, p, y in types:
        for late in range(1+int(delays and p)):
            if route in ("direct", "N"):
                yield y if route == "direct" else n
            else:
                mode = route[1+p]
                yield p if mode == "-" else (0 if mode == "s" and late else y)


def equivalent(target, delays):
    required = list(outcomes(target, delays))
    return {r for r in routes if list(outcomes(r, delays)) == required}


for delays in (False, True):
    assert equivalent("P--", delays) == {"P--"}
    assert equivalent("N", delays) == {"N"}
    assert equivalent("P-f", delays) == ({"P-f"} if delays else {"P-f", "P-s"})
    assert equivalent("direct", delays) == (
        {"direct", "Psf"} if delays else {"direct", "Pss", "Psf"})
assert equivalent("P-s", True) == {"P-s"}

# Allocation preservation. The row is shared across both halves.
# Entries give mass in tenths, P16, P17, whether 17 is special, tail regime.
rows = [(1, 0, 0, True,  "special"), (1, 1, 1, True,  "hidden"),
        (3, 0, 0, False, "visible"), (3, 1, 1, False, "hidden"),
        (1, 0, 1, False, "special"), (1, 1, 0, False, "visible")]


def answers(p, special, flip):
    # N and Y conditional on the highlighted bit and the branch.
    if special:
        yield 1-p, p, F(1)
        return
    for y in bits:
        n = y ^ (1-p)
        yield n, y, (1-flip)/2
        yield 1-n, y, flip/2


def cells(i, row, high):
    # Return previous P, current P, conditional mass, special flag, flip rate.
    _, b, c, special, tail = row
    if i == 17:
        flip = F(1, 3) if b == c else F(1)
        yield b, c, F(1), special, flip if (b == c) == high else F(0)
    elif i == 18:
        for p in bits:
            yield c, p, F(1, 2), tail == "special", F((c == p) == high, 2)
    elif tail == "visible":
        for a, p in product(bits, repeat=2):
            yield a, p, F(1, 4), False, F((a == p) == high)
    else:
        for p in bits:
            a = p ^ (high and tail == "hidden")
            yield a, p, F(1, 2), tail == "special", F(0)


left = [1, 3, 3, 3, 5, 1, 1, 3]
views = {}
for high in bits:
    costs = []
    for i in range(17, 41):
        table = Counter()
        cost = F(0)
        for row in rows:
            mass, b, c, special, tail = row
            for a, p, chance, fixed, flip in cells(i, row, high):
                view = Counter()
                for n, y, weight in answers(p, fixed, flip):
                    prob = F(mass, 10)*chance*weight
                    table[n, p, y] += prob
                    cost += prob*a*(n != y)
                    if weight:
                        view["N", n] += weight
                        view["Y", y] += weight
                if i == 17 or tail != "hidden":
                    # Condition on fixed P values. A route can see N or (P,Y).
                    key = (i, row, a, p)
                    if high:
                        assert views[key] == view
                    else:
                        views[key] = view
                else:
                    # On the hidden branch N alone and Y alone are fresh.
                    assert len(view) == 4 and set(view.values()) == {F(1, 2)}
        assert [20*table[t] for t in types] == left
        costs.append(cost)
    assert costs == [F(1+2*high, 10), F(2+2*high, 10)] + [F(1+4*high, 10)]*22
    # Conditional on the highlighted starts in 18..40, only their parity matters.
    for offset in bits:
        for start in bits:
            sequence = {i: start ^ (high*((i-offset) % 2)) for i in range(18, 41)}
            assert all(sequence[i] == start for i in range(18+offset, 40, 2))
    rate = F(7, 50) + sum(costs)/120
    assert rate == F(193+92*high, 1200)
    print("Two slots, costs at 16, 17, later and total rate", *costs[:3], rate)
assert (F(1, 5)+11*F(2, 5))/60 == F(23, 300) == F(92, 1200)
