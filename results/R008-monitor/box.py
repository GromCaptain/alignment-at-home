"""Verify signed margins on continuous context boxes. See box.md for proof."""

import argparse
import hashlib
import json
import math
import sys
from collections import Counter, deque
from fractions import Fraction as F
from itertools import product
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import train


S = 2**80
STEPS = 20
CAP = 4095


def tanh_bounds(x):
    """Return integer lower and upper bounds on S*tanh(x), x rational."""
    assert isinstance(x, F)
    if x < 0:
        lo, hi = tanh_bounds(-x)
        return -hi, -lo
    q = x / (2**STEPS)
    assert 0 <= q <= 1
    a = math.floor(S * (q - q**3 / 3))
    b = math.ceil(S * q)
    for _ in range(STEPS):
        a = (2*S*S*a) // (S*S + a*a)
        b = -((-2*S*S*b) // (S*S + b*b))
    assert 0 <= a <= b <= S
    return a, b


def terms(model, bits):
    W, b, w, d = model
    y = bits[0]*bits[1]
    units = []
    for row, bias, output in zip(W, b, w, strict=True):
        # Absorb the sign into the affine argument since tanh is odd.
        sign = 1 if y*output >= 0 else -1
        v = [sign*F(t) for t in row]
        base = sign*F(bias) + sum(v[i]*bits[i] for i in range(4))
        units.append((abs(F(output)), base, v[4:]))
    return y*F(d), units


def minorant(mid, radius, left, center):
    """Lower affine line (value at mid, slope), in units scaled by S."""
    if not radius:
        return left, 0
    if mid + radius <= 0:
        # Convex. Bound a tangent, allowing for the derivative enclosure.
        a, b = center
        slope = S - F(a*a, S)
        return a - radius*F(a*a-b*b, S), slope
    # Secant through lower endpoints. Subtract an interpolation error
    # only if the interval is not wholly in the concave half.
    right = tanh_bounds(mid+radius)[0]
    penalty = 0 if mid >= radius else F(2, 5)*S*radius**2
    return F(left+right, 2)-penalty, (right-left)/(2*radius)


def verify(model, bits, cap=CAP):
    bias, units = terms(model, bits)
    axes = range(6)
    importance = [sum(w*abs(v[i]) for w, _, v in units) for i in axes]
    queue = deque([((F(0),)*6, (F(1),)*6)])
    bound = None
    for count in range(1, cap+1):
        center, radii = queue.popleft()
        lo = hi_center = affine = S*bias
        gradient = [F(0)]*6
        for w, base, v in units:
            mid = base + sum(v[i]*center[i] for i in axes)
            radius = sum(abs(v[i])*radii[i] for i in axes)
            left = tanh_bounds(mid-radius)[0]
            at_center = tanh_bounds(mid)
            lo += w*left
            hi_center += w*at_center[1]
            intercept, slope = minorant(mid, radius, left, at_center)
            affine += w*intercept
            for i in axes:
                gradient[i] += w*slope*v[i]
        affine -= sum(abs(gradient[i])*radii[i] for i in axes)
        lo = max(lo, affine)
        if hi_center < 0:
            return "wrong", count, (center, hi_center/S)
        if lo > 0:
            bound = lo if bound is None else min(bound, lo)
        else:
            j = max(axes, key=lambda i: importance[i]*radii[i])
            r = radii[:j] + (radii[j]/2,) + radii[j+1:]
            for sign in (-1, 1):
                c = center[:j] + (center[j]+sign*r[j],) + center[j+1:]
                queue.append((c, r))
        if not queue:
            return "proved", count, bound/S
    return "unknown", cap, None


def encode(model):
    return json.dumps(model, separators=(",", ":"), allow_nan=False).encode("ascii")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--refit", action="store_true", help="also require identical refitted weights")
    args = parser.parse_args()
    if not __debug__:
        raise RuntimeError("Run without -O so validation checks execute")
    assert tanh_bounds(F(0)) == (0, 0)
    # Exercise all three verdicts, including equality at the decision boundary.
    for d, expected in [(1, "proved"), (-1, "wrong"), (0, "unknown")]:
        assert verify(([[0]*10], [0], [1], d), (1,)*4, 3)[0] == expected
    # Equal activations cancel. Check both the sign and the reported lower bound.
    row = [0]*4 + [1] + [0]*5
    toy = ([row, row], [0, 0], [1, -1], 0.125)
    verdict, nodes, lower = verify(toy, (1,)*4)
    assert verdict == "proved" and nodes > 1 and 0 < lower <= F(1, 8)
    assert verify(toy, (-1, 1, 1, 1))[0] == "wrong"
    print("seed proved wrong unknown nodes floor(1000000*lower_bound_on_proved) SHA256")
    models = json.loads((HERE / "weights.json").read_text(encoding="ascii"))
    for seed, model in zip(range(200, 212), models, strict=True):
        W, b, w, d = model
        assert len(W) == len(b) == len(w) == 16 and all(len(row) == 10 for row in W)
        data = encode(model)
        if args.refit:
            rows = train.assigned_rows(seed, lambda r: train.overlap_errors(r, 1))
            fit = train.fit(seed, rows, math.tanh, lambda a: 1-a*a)
            assert encode(fit) == data, f"refit differs at seed {seed}"
        counts = Counter()
        floors = []
        total = 0
        for bits in product(train.SIGNS, repeat=4):
            verdict, nodes, result = verify(model, bits)
            counts[verdict] += 1
            total += nodes
            if verdict == "proved":
                floors.append(math.floor(1000000*result))
            elif verdict == "wrong":
                center, upper = result
                print("wrong", seed, *bits, *center, "margin <=", upper)
            else:
                print("unknown", seed, *bits)
        print(seed, counts["proved"], counts["wrong"], counts["unknown"], total,
              min(floors, default="-"), hashlib.sha256(data).hexdigest(), flush=True)


if __name__ == "__main__":
    main()
