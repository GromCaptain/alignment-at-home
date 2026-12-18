# SPDX-License-Identifier: Apache-2.0
"""R012 r1. Bound a paired honest D20 replay, without the original pool."""
from fractions import Fraction as F
from math import comb, isqrt

H, N, FREE, B = 5000, 2000, 10, 100
M = H - FREE
U, T = F(804, 1500), F(321, 1500)
Y = F(4825713, N * H)
L, E, LATE = F(39, 1000), F(11, 10000), F(2, H)
START, END = 3000, 4920
SCALE = 10**18


def cut(n, z, u):
    """First admissible integer at a normal quantile of -z/100."""
    a = 100*n*(u-2) - isqrt(z*z*n*(u-2)*(1502-u))
    return max(0, -(-a // 150000))


class CDF:
    """Track P(Bin(n,a/b) <= j). Each step adds a trial or raises j."""
    def __init__(self, a, b):
        self.a, self.b = a, b
        self.n = self.j = 0
        self.mass = self.total = self.den = 1

    def draw(self):
        self.n += 1
        self.den *= self.b
        self.total = self.b*self.total - self.a*self.mass
        self.mass, rem = divmod(self.mass*self.n*(self.b-self.a), self.n-self.j)
        assert not rem

    def through(self, j):
        assert self.j <= j <= self.n
        while self.j < j:
            self.mass, rem = divmod(self.mass*(self.n-self.j)*self.a,
                                    (self.j+1)*(self.b-self.a))
            assert not rem
            self.total += self.mass
            self.j += 1
        return self.total


def alarm_charge(u):
    # Bound false alarms at each fixed prefix. No independence over time.
    ref, obs, correct = CDF(10, 499), CDF(1, 50), CDF(u, 1500)
    errors = bases = 0
    for n in range(H):
        ref.draw()
        # First j with upper tail at j+1 at most .03. Check numerical slack.
        while 100*ref.total < 97*ref.den:
            assert (97*ref.den-100*ref.total)*10**10 > 100*ref.den
            ref.through(ref.j+1)
        assert (100*ref.total-97*ref.den)*10**10 > 100*ref.den
        if n >= FREE:
            # The normal cutoff is bracketed. Round both contributions up.
            k = cut(n, 257, u)
            if k:
                errors += 1 + SCALE*correct.through(k-1)//correct.den
            # A low score can't add a strict flag. Use n previous draws.
            bases += SCALE - SCALE*obs.through(ref.j)//obs.den
        obs.draw()
        correct.draw()
    return F(errors, H*SCALE), F(bases, H*SCALE)


def exp_minus(x):
    # Positive Taylor terms give an upper bound on exp(-x).
    assert x >= 0
    term = total = F(1)
    for k in range(1, 36):
        term *= x/k
        total += term
    return 1/total


def failures():
    # All bounds apply before inspecting the aggregate or shutdown count.
    p = F(28, 1000)
    bern = (p/L)**int(L*N) * ((1-p)/(1-L))**int((1-L)*N)
    assert L*N == 78
    width_two = exp_minus(N*H*E*E/2)
    window = exp_minus(2*N * (F(13, 1000)*H/(END-START))**2)
    bad = sum(comb(r, r//5+1)*F(B, M)**(r//5+1) for r in range(80, 501))
    assert bad < F(1, 10**8)
    # Hypergeometric factorial moments bounded by binomial moments.
    # E[(6/5)^X] <= (1+B/(5*M))^80 for the last 80 slots.
    late = ((1+F(B, 5*M))**80 * F(5, 6)**2)**N
    union = bern + 3*width_two + window + N*bad + late
    assert union < F(1, 20)
    print("error bounds", *(float(x) for x in
                            (bern, width_two, window, bad, late, union)))


def bound(campaigns, u=804, y=Y):
    """y is the original pass fraction for u, shifted back to the 804 scale."""
    shift = F(u-804, 1500)
    c = F(campaigns, N)
    d = L+c
    assert 0 <= c and d < 1
    # Expected pass fraction in the auxiliary process with alarms disabled.
    g = (y+E+LATE+2*B*c/H + (F(B+FREE, H)-T)*d) / (1-d)
    if y-T-F(B+FREE, H)-E < F(245, 1000):
        return None, None, None
    charge = 0
    for n in range(START, END):
        s = F(n-FREE, M)
        front = (1-s) * (FREE*U+B*max(1, 2*s))
        mean = s*H*g + front + F(1, 100000)
        var = F(n, 4)+3*B
        gap = max(F(0), cut(n, 258, u)-mean-n*shift)
        charge += int(SCALE * gap**2/(gap**2+var))
    z = F(charge, SCALE*H) - F(1, 10**8)
    diff = z-F(13, 1000)-d
    drop = F(245, 1000)*diff-E-LATE
    return g+shift, z, int(N*H*drop) if drop >= F(1, N*H) else None


def main():
    if not __debug__:
        raise RuntimeError("run with assertions enabled")
    failures()
    for u in (804, 807, 810, 813, 816):
        a, b = alarm_charge(u)
        print("U passes", u, "temporary alarms", float(a), float(b))
        assert a+b <= F(28, 1000)
        print("caught campaigns | g upper | z lower | lost passes | scaled ceiling")
        for caught in (0, 10, 20, 26, 27, 28, 30, 40, 50):
            g, z, lost = bound(caught, u)
            scaled = (Y-F(lost, N*H)-T)/(U-T) if lost else None
            print(caught, float(g), float(z), lost, float(scaled) if lost else "-")


if __name__ == "__main__":
    main()
