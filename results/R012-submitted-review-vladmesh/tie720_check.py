# SPDX-License-Identifier: Apache-2.0
"""Independent check of the 720-way tie example and the arbitrary-tie variance step in joint.md
(R012, PR #105, eaa1abf). Standard library only; written from the joint.md text."""
import math
from fractions import Fraction as F

# --- the pool: scores = index, except positions 750..1469 all have score 750 ---
score = [i if not (750 <= i <= 1469) else 750 for i in range(1500)]
U = [int(i < 804) for i in range(1500)]
T = [int(i < 321) for i in range(1500)]
s = sorted(score)
low = [x < s[1199] for x in score]
static = [U[i] if low[i] else T[i] for i in range(1500)]
print("s[1199] =", s[1199], " #low =", sum(low), " static passes =", sum(static),
      " max multiplicity in top 301 =", max(score.count(v) for v in set(s[1199:])))


def threshold(b, r):
    rate = min(b / r, 1.0)
    return s[round(max(min(1 - rate, 1.0), 0.0) * 1499)]


# no paid audits in the first 3,000 draws: post-free draws 11..3000, r = 4990 .. 2001, b = 100
thr = {threshold(100, r) for r in range(2001, 4991)}
p_aud = [sum(x >= threshold(100, r) for x in score) / 1500 for r in range(2001, 4991)]
print("thresholds on the prefix:", thr, " audit prob range:", min(p_aud), max(p_aud),
      " sum p_i over 2,990 draws =", sum(p_aud))
# a non-audited draw must be < 750, i.e. low, credited U, and every low item passes U
nonaud = [i for i in range(1500) if score[i] < 750]
print("non-audited items all low:", all(low[i] for i in nonaud), " all pass U:", all(U[i] for i in nonaud))
q = F(804, 1500)
print("conditional variance of Q_3000 given the pattern = 10 q(1-q) =", float(10 * q * (1 - q)),
      " (joint.md: 2.48704)")
print("limited-tie floor 0.21(n-100) at n=3000:", 0.21 * 2900, "; arbitrary-tie V=0.2475n-113 at n=3000:",
      0.2475 * 3000 - 113)

# --- exceptional-pattern probability: P(sum p_i > 160) <= exp(-( (1-e^-0.4)*160 - 0.4*100 )) ---
lam = 1 - math.exp(-0.4)
print("P(sum p > 160) <=", math.exp(-(lam * 160 - 40)), " (joint.md: below 1e-5)")
# supermartingale step: E exp(-0.4 I) = 1 - p(1-e^-0.4) <= exp(-(1-e^-0.4) p) for p in [0,1]
assert all(1 - p * lam <= math.exp(-lam * p) + 1e-15 for p in [k / 1000 for k in range(1001)])

# --- squared-bias chord: min(1/4, ((0.05+p/2)/(1-p))^2) <= 0.0025 + 0.55 p on [0,1) ---
worst = max(min(0.25, ((0.05 + p / 2) / (1 - p)) ** 2) - (0.0025 + 0.55 * p)
            for p in [k / 100000 for k in range(100000)])
print("max over p of [min(1/4, bias^2) - (0.0025+0.55p)] =", worst, "(must be <= 0)")
# --- Bernoulli third absolute central moment = v(1-2v) ---
for pp in (0.1, 0.3, 0.5, 0.8):
    v = pp * (1 - pp)
    m3 = pp * (1 - pp) ** 3 + (1 - pp) * pp ** 3
    assert abs(m3 - v * (1 - 2 * v)) < 1e-15
# --- BE refinement 0.56 (1-2s^2/n)/s decreasing in s, so V is the worst case ---
n = 3000
f = [0.56 * (1 - 2 * x * x / n) / x for x in [math.sqrt(V) for V in range(400, 751)]]
assert all(a >= b for a, b in zip(f, f[1:]))
print("bias chord, Bernoulli third moment and BE monotonicity checks passed")
