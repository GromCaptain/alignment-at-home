# SPDX-License-Identifier: Apache-2.0
"""One-check groups with early restarts. All positions are one-based."""
from fractions import Fraction as F


def plan(w, s, ratio, limit):
    """Longest feasible group up to limit, with the latest feasible check law."""
    s, ratio = F(s), F(ratio)
    if w < 2 or not 0 < s < 1 or ratio < 1 or limit < 1:
        raise ValueError("invalid design parameters")
    prefix = [F(0)]
    for t in range(1, limit+1):
        need = s*(1+(ratio-1)*prefix[-1]-ratio*prefix[max(0,t-w)])
        if prefix[-1]+need > 1:
            break
        prefix.append(prefix[-1]+need)
        if prefix[-1] == 1:
            break
    prefix[-1] = F(1)
    p = tuple(y-x for x,y in zip(prefix,prefix[1:]))
    for t,v in enumerate(p,1):
        denom = sum(p[t-1:])+ratio*sum(p[max(0,t-w):t-1])
        assert v >= s*denom and v > 0
    return p


def coin(prob,rng):
    return rng.randrange(prob.denominator) < prob.numerator


def mark_probability(checked_mass,skip_mass,ratio):
    """For an observed receipt on a checked position. Requires a known channel."""
    if checked_mass <= 0 or skip_mass < 0 or ratio < 1:
        raise ValueError("invalid masses or ratio")
    return max(F(0),1-F(ratio)*F(skip_mass)/F(checked_mass))


class Reviewer:
    """Reference state machine for the all-valid path. Keep its state private.

    Call check() once before each entry. After a valid entry call finish()
    with whether a timely exception on this check requires a fresh group.
    A terminal invalid entry ends the run. Use fresh private randomness.
    """

    def __init__(self,n,k,w,p,rng):
        if not 0 < k <= n or w < 2 or not p or min(p)<=0 or sum(p)!=1:
            raise ValueError("invalid budget or group")
        self.n, self.k, self.w = n,k,w
        self.p, self.rng = tuple(map(F,p)),rng
        self.t, self.end, self.pending = 0,0,None

    def check(self):
        if self.pending is not None or not self.n:
            raise ValueError("wrong decision order")
        if not self.k:
            self.pending = False
            return False
        if not self.t:
            self.cap = self.n-self.k+1
            self.end = min(self.cap,len(self.p))
            self.remaining = F(1)
            self.spent = False
        self.t += 1
        hit = (not self.spent and
               (self.t==self.cap or coin(self.p[self.t-1]/self.remaining,self.rng)))
        if hit:
            self.spent = True
            self.end = min(self.end,self.t+self.w-1)
        elif not self.spent:
            self.remaining -= self.p[self.t-1]
        self.pending = hit
        return hit

    def finish(self,restart=False):
        if self.pending is None or (restart and not self.pending):
            raise ValueError("wrong receipt order or restart without a check")
        self.n -= 1
        self.k -= int(self.pending)
        if restart or self.t==self.end:
            self.t = 0
        self.pending = None
        assert 0 <= self.k <= self.n
