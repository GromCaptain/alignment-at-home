# SPDX-License-Identifier: Apache-2.0
"""R012 r1. Verify the cross-row bound in companion.md and joint.md. No external inputs."""
from fractions import Fraction as F
from math import comb, isqrt
from functools import cache

N, H, M, B = 2000, 5000, 4990, 100
S = 10**14
U, T = F(".536"), F(".214")
Y, Y0 = F(".4825713"), F(".5266714")


def up(a, b):
    return -(-a // b)


def root(x):
    """Lower bound on a nonnegative rational's square root."""
    return F(isqrt(int(x*S*S)), S)


def exp_lower(x):
    term = total = F(1)
    assert x >= 0
    for i in range(1, 45):
        term *= x/i
        total += term
    return total


def tail(q, p, bound):
    """Endpoint-mixture Chernoff bound, including fractional counts."""
    q, p = F(q), F(p)
    d = (N*q).denominator
    assert (p/q)**int(N*d*q)*((1-p)/(1-q))**int(N*d*(1-q)) < F(bound)**d


def figure():
    # Allow one last decimal of error on each tick and vertex ordinate.
    for y, count in [(226302894, 5266714), (174598732, 4825713)]:
        for sign in (-1, 1):
            s = (1 + F(y-48479200+sign*2, 237240000-48479200))/2
            assert abs((T+(U-T)*s)*N*H-count) < 1
        # A count within one of each endpoint need not lie inside.
        exact = (2*F(F(count, N*H)-T, U-T)-1)*(237240000-48479200)
        assert abs(exact-(y-48479200)) <= 2


def edge():
    # j is the last safe count in the reference Bin(r,10/499).
    # Track its mass under Bin(r-1,1/50) for a possible alarm on this draw.
    den = mass = total = obs = unit = 1
    j = charge = 0
    for r in range(1, H+1):
        den *= 499
        total = 499*total-10*mass
        mass = mass*489*r//(r-j)
        while 100*total < 97*den:
            mass = mass*10*(r-j)//(489*(j+1))
            j += 1
            total += mass
            obs = obs*(r-j)//(49*j)
        assert 100*total > 97*den
        if r > 10:
            assert 50*j >= r-1
            charge += up(S*obs, unit)
        obs = obs*r*49//(r-j)
        unit *= 50
    assert charge < 561*S//10
    print("Sum of boundary probabilities <=", float(F(charge, S)))


def budgets():
    # Three upper bounds, rounded upward after each transition.
    # x: exponential moment for excess audit rates
    # z: expected number of positions with an empty budget
    # w: exponential moment at an arbitrary stopping time
    x, z, w = [S]*(B+1), [0]*(B+1), [S]*(B+1)
    # exp(.1), exp(-.003) upper bounds via geometric Taylor remainder.
    assert exp_lower(F(".1"))+F(2, 10**44) < F("1.105171")
    assert exp_lower(F(".003"))*F(".997005") > 1
    reward = [S]
    for _ in range(B):
        reward.append(up(reward[-1]*1105171, 10**6))
    for r in range(1, M+1):
        for b in range(1, B+1):
            reward[b] = up(reward[b]*997005, 10**6)
        for b in range(min(B, r), 0, -1):
            # Lower audit probability at any rank, allowing rounding up.
            lo = 1500-(2*1499*(r-b)+r)//(2*r)
            hi = min(1500, lo+9) if 5*b <= r else 1500
            # At an exact half the selected rank might round DOWN instead.
            if (2*1499*(r-b)) % (2*r) == r:
                hi = min(1500, hi+1)
            assert lo*r >= 1500*b or 5*b > r
            if 5*b <= r:
                assert 1000*(hi*r-1500*b) <= 7*1500*r
            cost = max(0, 100*b-3*r) if 5*b <= r else 100*r

            def step(values, num):
                return up(num*values[b-1]+(1500-num)*values[b], 1500)

            # Check monotonicity needed for each endpoint choice.
            if b < r:
                assert x[b] >= x[b-1] and w[b] >= w[b-1] and z[b] <= z[b-1]
            x[b] = up(step(x, lo)*(100000*r+106*cost), 100000*r)
            z[b] = step(z, hi)
            w[b] = max(reward[b], step(w, lo))
        z[0] = r*S
    print("Excess moment, empty slots, stopping moment <=",
          *(float(F(t[B], S)) for t in (x, z, w)))
    assert z[B] <= 400*S
    # Thresholds 1.55 and .65 slots averaged over 2000 campaigns.
    assert F(x[B], S) < exp_lower(F(".150"))
    assert F(w[B], S) < exp_lower(F(".060"))
    assert exp_lower(F(10)) > 20000


def transfer():
    tail(".021", ".01122", ".00105")
    tail(".103", ".08", ".00132")
    charge = F(".02")*F(".021")+F(".103")/150+F("1.55")/H
    assert Y0 >= F(".5266") and F(".4816") <= Y <= F(".4826")
    f0 = (U-F(".5266")+F(".00055")+charge)/(U-T-F(".037"))
    assert f0 < F(".040")
    tail(".040", ".0536", ".01867")
    tail(".0684", ".0536", ".01867")
    f = F(".0684")
    greedy = (F(".03")*f+F(".65")/H)/F(".97")
    a = greedy+f
    assert a < F(".071")
    assert F(".4816")-T-F(".02255") > F(".245")
    g = (F(".4826")+F(".0015")+F(".678")*greedy+(F(".022")-T)*a)/(1-a)
    print("f0, greedy, all closed, reference mean <=", *(float(x) for x in (f0, greedy, a, g)))
    assert g < F(".508")


def normal_lower(x):
    # Round argument down on a .001 grid. Integrate the Taylor polynomial
    # of exp(-t^2/2). Odd order gives a lower bound, even an upper bound.
    k = min(3000, 1000*x // 1)
    return grid(k)


@cache
def grid(k):
    if k <= -3000:
        return F(0)
    t = F(abs(k), 1000)
    term = acc = t
    for i in range(1, 32 if k >= 0 else 33):
        term *= -t*t/(2*i)
        acc += term/(2*i+1)
    c = F(".39894") if k >= 0 else F("-.39895")
    return F(1, 2)+c*acc


def window(g, *, arbitrary=False):
    # Prefix sums indexed by number of post-free draws already exposed.
    l = F(".0070001")
    alpha = F(B, M)
    c = alpha+l
    h = var = 0
    areas = [0]
    noise = [0]
    end = M-80
    for i in range(end):
        areas.append(areas[-1]+h)
        noise.append(noise[-1]+isqrt(up(var*S*c.numerator, c.denominator))+1)
        r = M-i-1
        h += up(S, r)
        var += up(S, r*r)
    charged = 0
    for n in range(2200, 4920):
        i = n-10
        v = F(i, M)
        pairs = end-i
        # Each rounded harmonic increment has a nonnegative coefficient.
        drift = F(areas[end]-areas[i], S)-pairs*F(areas[i], S*i)
        dev = v*(l*(pairs+drift)+F(noise[end]-noise[i], S)+80*(c+alpha)+F(".0001"))
        coarse = 100*max(1, 2*v)*(1-v)+F(".0001")
        dev = coarse if arbitrary else min(dev, coarse)
        mean = v*H*g+(1-v)*10*U+dev
        sd = root(F(n, 4))
        gap = n*F(802, 1500)-F("2.58")*(sd+F(1, S))-mean
        arg = gap/(sd if gap < 0 else sd+F(1, S))
        vm = F(".21")*(n-100)
        berry = F(".56")/root(vm)
        if arbitrary:
            vm = F(".2475")*n-113
            berry = F(".56")*(1-2*vm/n)/root(vm)+F(".00001")
        cost = F(".122")*400*4/n+F(".125")*(F(n, 4)-vm)/vm+berry
        prob = max(0, normal_lower(arg)-cost-F(".00000001"))
        charged += int(S*prob)
    return F(charged, S*H)


def decisions():
    z = window(F(".508"))
    print("Expected window fraction >=", float(z))
    assert z > F(".171")
    drop = F(".245")*(F(".171")-F(".020")-F(".071"))-F(".0015")
    assert drop*N*H == 181000
    print("Certified loss", int(drop*N*H), "scaled ceiling", float((Y-drop-T)/(U-T)))


def joint():
    # Bound P(sum of predicted audit probabilities > 160).
    assert exp_lower(F(".4"))*(1-F(".329")) > 1
    assert exp_lower(160*F(".329")-40) > 100000
    # A single temporary-alarm event and the SAME submitted window
    # suffice for all rows, including when a shutdown count is available.
    tail(".042", ".028", ".001909")
    print("Shutdown cap | arbitrary ties | g upper | window lower | loss | scaled ceiling")
    for count, ceiling, limited, unrestricted in [
        (0, ".49691", 750000, 550000), (20, ".50027", 600000, 410000),
        (42, ".50405", 400000, 250000), (60, ".50721", 220000, 110000),
        (70, ".50899", 118000, 35000),
    ]:
        c = F(count, N)
        a = F(".042")+c
        g = (F(".4826")+F(".0015")+F(".678")*F(".02")*c+(F(".022")-T)*a)/(1-a)
        assert g <= F(ceiling) < F(".51")
        for arbitrary, target in [(False, limited), (True, unrestricted)]:
            z = window(F(ceiling), arbitrary=arbitrary)
            loss = F(".245")*(z-F(".020")-a)-F(".0015")
            assert loss*N*H >= target
            scaled = (Y-F(target, N*H)-T)/(U-T)
            print(count, arbitrary, ceiling, float(z), target, float(scaled))


def errors():
    early = sum(comb(r, r//5+1)*F(B, M)**(r//5+1) for r in range(80, 501))
    assert early < F(1, 10**8)
    late = ((1+F(B, 5*M))**80 * F(5, 6)**2)**N
    assert late < F(".000001")
    assert 1/exp_lower(2*N*H*F(".00055")**2) < F(".00236")
    assert 1/exp_lower(2*N*F(100, 2720)**2) < F(".00449")
    # Include the two fixed alternative policies, see alternative.md.
    err = sum(map(F, (".00105", ".00132", ".01867", ".00010",
                      ".001909", ".000021", ".00449", ".001411", ".009369")))+4*F(".00236")
    print("Joint error below", float(err))
    assert err < F(".05")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    figure()
    edge()
    budgets()
    transfer()
    decisions()
    joint()
    errors()
