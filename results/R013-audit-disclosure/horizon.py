# SPDX-License-Identifier: Apache-2.0
"""Certified finite-horizon comparison. See horizon.md. All inputs are public."""
from fractions import Fraction as Q
from math import ceil, comb, floor


def ratio(m, k, outside):
    """Immediate feedback, outside safety in (0,1]. Return the guaranteed
    safety, also the next inspection probability at an interior node.
    Evaluate the binomial polynomial after clearing denominators.
    """
    if not (0 <= k <= m and 0 < outside <= 1):
        raise ValueError("invalid state")
    if k == 0:
        return Q(0)
    if k == m:
        return outside
    x, y = outside.numerator, outside.denominator - outside.numerator
    # S(m,k) times x^k for b=y/x. Precompute coefficients by Pascal ratios.
    coeff = power = total = 1
    for i in range(1, k+1):
        coeff = coeff * (m-i+1) // i
        power *= x
        total = total*y + coeff*power
    return outside * (1 - Q(comb(m-1, k)*power, total))


def draw(n, k, width, outside, rng):
    """Sample a design for a nonfinal block with conservative outside safety.
    Only the real rolling prefix is disclosed. RNG is supplied by the caller.
    Use fresh uniform k-subsets for the final block instead.
    """
    groups = ceil(Q(n, width))
    if not (1 <= k < groups and 0 < width*outside <= 1 and
            isinstance(outside, Q)):
        raise ValueError("need a sparse budget and rational continuation")
    row = [0]*n
    for i in range(groups):
        left = groups-i
        q = Q(1) if left == k else ratio(left, k, width*outside)
        if rng.randrange(q.denominator) < q.numerator:
            start = i*width
            row[start + rng.randrange(min(width, n-start))] = 1
            k -= 1
    assert k == 0
    return tuple(row)


def uniform_factor(n, k, width):
    """For k*width <= n the last conditional chance is zero or >= k/n."""
    if not (1 <= width <= n and 0 < k*width <= n):
        raise ValueError("outside sparse regime")
    return 1 - Q(comb(n-k, width), comb(n, width))


def steps(n, k, width, scale=10**14):
    """Enclose the ideal padded comparison. The rounded lower endpoint
    itself is attainable as a floor using draw with the previous lower end.
    """
    groups = ceil(Q(n, width))
    if not 0 < k*width < n or scale <= 0:
        raise ValueError("outside strict sparse regime")
    lo = hi = Q(k, n)
    while True:
        yield lo, hi
        if not lo:
            raise ArithmeticError("increase grid precision")
        lo = Q(floor(scale*ratio(groups, k, width*lo)/width), scale)
        hi = min(hi, Q(ceil(scale*ratio(groups, k, width*hi)/width), scale))


def timing_bounds(size, groups, eps):
    """Sharp min, independent case and max at equal per-bit early probability.

    The joint arrival calendar must be independent of all check draws.
    """
    if size < 2 or groups < 1 or not 0 <= eps <= 1:
        raise ValueError("invalid timing model")
    p, e, m = Q(1, size), Q(eps), groups-1
    j = floor(m*e)
    frac = m*e-j
    return (p*(1-p)**j*(1-frac*p),
            p*(1-e*p)**m,
            p*(1-e+e*(1-p)**m))


def demo():
    n, k, width = 5000, 100, 49
    factor = uniform_factor(n, k, width)
    goal = Q(9, 10)*Q(k, n)
    print("blocks   padded lower        padded upper        uniform (display rounded)")
    previous = Q(1)
    for count, (lo, hi) in enumerate(steps(n, k, width), 1):
        if count in {1, 2, 5, 10, 100} or hi < goal:
            # Floating point is used only for display.
            print(f"{count:6}   {float(lo):.14f}    {float(hi):.14f}    "
                  f"{(k/n)*float(factor)**(count-1):.10g}")
        if hi < goal:
            assert previous >= goal
            print("last padded floor at or above 90% of ceiling", count-1)
            break
        previous = lo
    # Compare under the same one-step disclosure noise. The group floor
    # allows all bits to arrive one move early, including selective releases
    # provided the release pattern carries no extra information.
    from itertools import islice
    lower, upper = next(islice(steps(n, k, width), 99, None))
    for eps in (Q(0), Q(1, 10000), Q(1, 1000), Q(1, 100)):
        fragile = Q(1, 50)*(1-eps/50)**9999
        print("early probability", eps, "regular groups", float(fragile),
              "below conservative floor", fragile < lower)
    worst, independent, best = timing_bounds(50, 10000, Q(1, 1000))
    print("same marginals at 0.001", *(float(x) for x in (worst, independent, best)))
    assert worst < independent < lower <= upper < best
    # Bracket both crossings without logarithms or floating decisions.
    low, high = Q(41822, 10**8), Q(41823, 10**8)
    assert timing_bounds(50, 10000, low)[0] > upper
    assert timing_bounds(50, 10000, high)[0] < lower
    low, high = Q(80986, 10**6), Q(80987, 10**6)
    assert timing_bounds(50, 10000, low)[2] > upper
    assert timing_bounds(50, 10000, high)[2] < lower


if __name__ == "__main__":
    demo()
