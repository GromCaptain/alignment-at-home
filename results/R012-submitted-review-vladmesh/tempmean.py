# SPDX-License-Identifier: Apache-2.0
"""Exact expected temporary-alarm fraction for a hypothetical low item (proof.md 'To bound a')."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import math
from sim import JAL, kcut, norm_ppf_0005

def binom_cdf(k, n, p):
    # P(X <= k), log-space summation
    if k < 0: return 0.0
    if k >= n: return 1.0
    lp = [math.lgamma(n+1)-math.lgamma(j+1)-math.lgamma(n-j+1)+j*math.log(p)+(n-j)*math.log1p(-p) for j in range(0, k+1)]
    mx = max(lp); return min(1.0, math.exp(mx)*sum(math.exp(x-mx) for x in lp))

def run(u, base_rate, z):
    q = u/1500; p = (u-2)/1500
    sb = sc = sboth = 0.0
    for n in range(10, 5000):
        k = kcut(n, p, z)
        pc = binom_cdf(k-1, n, q)                 # P(count < k)
        pb = 1 - binom_cdf(int(JAL[n])-1, n, base_rate)  # P(flags >= jal)
        sc += pc; sb += pb
    return sc/5000, sb/5000

z = norm_ppf_0005()
for u in (804, 807, 810, 813, 816):
    for z_ in (z, 2.57):
        c, b = run(u, 0.02, z_)
        print(f"u={u} z={z_:.4f}: correctness {c:.5f} + base(rate 0.02) {b:.5f} = {c+b:.5f}")
