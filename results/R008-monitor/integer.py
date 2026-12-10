"""Certify a discrete implementation, including activation rounding. See integer.md."""
from fractions import Fraction as F
from itertools import product
import json
from pathlib import Path
from bisect import bisect_right
from functools import lru_cache

HERE = Path(__file__).resolve().parent

S = 2**40
STEPS = 16
EPS = F(1, 100000)
assert 2**(STEPS+1)*F(1, S)+F(32**3, 3*4**STEPS) < EPS


def quantize(model, level):
    W, b, w, d = model
    def scale(values):
        if not any(values):
            return F(1)
        power = 1
        while max(abs(F(v)) for v in values)*power > level:
            power *= F(1, 2)
        while max(abs(F(v)) for v in values)*power*2 <= level:
            power *= 2
        return F(power)
    a = scale(sum(W, [])+b)
    c = scale(w+[d])
    rows = [[round(a*F(v)) for v in row+[bias]] for row, bias in zip(W, b, strict=True)]
    head = [round(c*F(v)) for v in w+[d]]
    assert max(map(abs, sum(rows, [])+head)) <= level
    assert all(sum(map(abs, row)) <= 32*a for row in rows)
    # Store the ratio taking integer preactivations to real arguments.
    ratio = 1/(a*level)
    return rows, head, ratio.numerator, ratio.denominator


@lru_cache(maxsize=262144)
def activation(x, num, den, level):
    """Integer approximation to level*tanh(x*num/den), odd and monotone."""
    v = (S*abs(x)*num)//(den << STEPS)
    for _ in range(STEPS):
        v = (2*S*S*v)//(S*S+v*v)
    result = (2*level*v+S)//(2*S)
    return -result if x < 0 else result


def dot(a, b):
    return sum(x*y for x, y in zip(a, b, strict=True))


def score(net, x, level):
    rows, head, num, den = net
    h = [activation(dot(row, x+(level,)), num, den, level) for row in rows]
    return dot(head, h+[level])


@lru_cache(maxsize=32)
def jumps(num, den, level):
    """First argument reaching each output level on the certified range."""
    ends = set()
    radius = 32*den//num
    for target in range(-level+1, level+1):
        a, b = -radius, radius+1
        while a < b:
            mid = (a+b)//2
            if activation(mid, num, den, level) >= target:
                b = mid
            else:
                a = mid+1
        if a <= radius:
            ends.add(a)
    return sorted(ends)


@lru_cache(maxsize=65536)
def line(lo, hi, num, den, level):
    """Affine minorant on every integer argument from lo to hi."""
    def f(t):
        return activation(t, num, den, level)
    if f(lo) == f(hi):
        return f(lo), 0
    d, n = hi-lo, f(hi)-f(lo)
    cuts = jumps(num, den, level)
    ends = [hi]+[t-1 for t in cuts[bisect_right(cuts, lo):bisect_right(cuts, hi)]]
    return F(min(d*f(t)-n*t for t in ends), d), F(n, d)


def lower(net, bits, level, domain):
    """Two lower bounds in signed integer score units."""
    rows, head, num, den = net
    y = bits[0]*bits[1]
    direct = affine = y*head[-1]*level
    grad = [F(0)]*6
    for row, w in zip(rows, head[:-1], strict=True):
        if not w:
            continue
        orient = 1 if y*w > 0 else -1
        fixed = orient*level*(dot(row[:4], bits)+row[-1])
        vec = [orient*t for t in row[4:-1]]
        left = fixed+sum(v*(lo if v >= 0 else hi) for v, (lo, hi) in zip(vec, domain))
        direct += abs(w)*activation(left, num, den, level)
        right = fixed+sum(v*(hi if v >= 0 else lo) for v, (lo, hi) in zip(vec, domain))
        intercept, slope = line(left, right, num, den, level)
        affine += abs(w)*(intercept+slope*fixed)
        for i, v in enumerate(vec):
            grad[i] += abs(w)*v*slope
    affine += sum(v*(lo if v >= 0 else hi) for v, (lo, hi) in zip(grad, domain))
    return max(direct, affine)


def check(net, bits, level, cap=8192):
    target = bits[0]*bits[1]
    prefix = tuple(t*level for t in bits)
    def wrong(z):
        value = score(net, prefix+z, level)
        return (value >= 0) != (target == 1)
    for corner in product((-level, level), repeat=6):
        if wrong(corner):
            return "wrong", 0, corner
    rows, head, _, _ = net
    priority = [sum(abs(w*r[i+4]) for w, r in zip(head, rows)) for i in range(6)]
    todo = [((-level, level),)*6]
    for count in range(1, cap+1):
        domain = todo.pop()
        mid = tuple((lo+hi)//2 for lo, hi in domain)
        if wrong(mid):
            return "wrong", count, mid
        bound = lower(net, bits, level, domain)
        # Scores are integers. The positive class wins ties.
        if bound <= (-1 if target == 1 else 0):
            j = max(range(6), key=lambda i: priority[i]*(domain[i][1]-domain[i][0]))
            lo, hi = domain[j]
            assert lo < hi  # direct bound is exact on a singleton
            for half in ((lo, mid[j]), (mid[j]+1, hi)):
                todo.append(domain[:j]+(half,)+domain[j+1:])
        if not todo:
            return "proved", count, None
    return "unknown", cap, None


def main():
    models = json.loads((HERE/"weights.json").read_text())
    assert len(models) == 12
    for width in (4, 5, 6, 8):
        level = 2**(width-1)-1
        totals = dict(proved=0, wrong=0, unknown=0)
        perfect = nodes = 0
        for seed, model in enumerate(models, 200):
            net = quantize(model, level)
            good = 0
            for bits in product((-1, 1), repeat=4):
                result, count, witness = check(net, bits, level)
                nodes += count
                totals[result] += 1
                good += result == "proved"
                if witness is not None:
                    x = tuple(t*level for t in bits)+witness
                    print(width, seed, result, *bits, "|", *witness, "score", score(net, x, level))
                elif result == "unknown":
                    print(width, seed, result, *bits)
            perfect += good == 16
        print(width, totals, "perfect networks", perfect, "nodes", nodes, flush=True)


if __name__ == "__main__":
    main()
