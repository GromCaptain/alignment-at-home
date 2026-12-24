# SPDX-License-Identifier: Apache-2.0
"""Independent recomputation of the joint.md decision table (R012, PR #105, eaa1abf).

Written from the formulas stated in joint.md and companion.md before reading
companion.py. Floating point (double) with math.erf; no shared code.
"""
import math, sys

H, M, B = 5000, 4990, 100
q, t = 804 / 1500, 321 / 1500
p = 802 / 1500
NWIN = range(2200, 4920)          # prior draws 2,200 .. 4,919
alpha = B / M
L = 0.0070001
C = alpha + L
m_idx = M - 80


def Phi(x):
    return 0.5 * math.erfc(-x / math.sqrt(2))


# prefix sums for the R_ij double sum of companion.md "A tighter prefix mean"
H1 = [0.0] * (M + 1)   # H1[x] = sum_{k=1}^{x} 1/(M-k)
H2 = [0.0] * (M + 1)   # H2[x] = sum_{k=1}^{x} 1/(M-k)^2
for k in range(1, M):
    H1[k] = H1[k - 1] + 1 / (M - k)
    H2[k] = H2[k - 1] + 1 / (M - k) ** 2
# s_j = sqrt(C * H2[j-1]),  h_j = H1[j-1]  for j = 1..m
cs = [0.0] * (m_idx + 2)   # cumulative of s_j
ch = [0.0] * (m_idx + 2)   # cumulative of H1[j-1]
for j in range(1, m_idx + 1):
    cs[j] = cs[j - 1] + math.sqrt(C * H2[j - 1])
    ch[j] = ch[j - 1] + H1[j - 1]


def double_sum(l):
    """sum_{i=1}^{l} sum_{j=l+1}^{m} R_ij."""
    if l >= m_idx:
        return 0.0
    nj = m_idx - l
    s = l * nj * L
    s += L * (l * (ch[m_idx] - ch[l]) - nj * ch[l])  # sum_i H1[i-1] = ch[l]
    s += l * (cs[m_idx] - cs[l])
    return s


def excess(n, limited):
    v = (n - 10) / M
    budget_only = 100 * (1 - v) * max(1.0, 2 * v) + 0.0001
    if not limited:
        return budget_only
    tight = double_sum(n - 10) / M + v * (80 * (C + alpha) + 0.0001)
    return min(budget_only, tight)


def m_n(n, g, limited):
    v = (n - 10) / M
    return v * H * g + (1 - v) * 10 * q + excess(n, limited)


def prob_closed(n, g, limited):
    W = n / 4
    K = n * p - 2.58 * math.sqrt(W)
    if limited:
        V = 0.21 * (n - 100)
        be = 0.56 / math.sqrt(V)
    else:
        V = 0.2475 * n - 113
        be = 0.56 * (1 - 2 * V / n) / math.sqrt(V) + 1e-5
    val = (Phi((K - m_n(n, g, limited)) / math.sqrt(W)) - be
           - 0.125 * (W - V) / V - 0.122 * 400 / W - 1e-8)
    return max(0.0, val)


def Z(g, limited):
    return sum(prob_closed(n, g, limited) for n in NWIN) / H


def G_of(c):
    A = 0.042 + c
    return (0.4826 + 0.0015 + 0.678 * 0.02 * c + (0.022 - 0.214) * A) / (1 - A), A


def ceil5(x):
    return math.ceil(x * 1e5 - 1e-9) / 1e5


def loss(Zv, A):
    return 1e7 * (0.245 * (Zv - 0.020 - A) - 0.0015)


def scaled(loss_passes, total=4825713):
    x = (total - loss_passes) / 1e7
    return (x - t) / (q - t)


if __name__ == "__main__":
    claimed = {0: (550000, 750000, 0.49691), 20: (410000, 600000, 0.50027),
               42: (250000, 400000, 0.50405), 60: (110000, 220000, 0.50721),
               70: (35000, 118000, 0.50899)}
    print("cap  G_exact   ceil5  | Z_any    loss_any   claim  | Z_lim    loss_lim   claim")
    ok = True
    for cap, (ca, cl, cg) in claimed.items():
        c = cap / 2000
        G, A = G_of(c)
        gu = ceil5(G)
        za = Z(gu, False)
        zl = Z(gu, True)
        la, ll = loss(za, A), loss(zl, A)
        za_exact = Z(G, False)
        flag = (la >= ca) and (ll >= cl) and abs(gu - cg) < 1e-9
        ok &= flag
        print(f"{cap:3d}  {G:.6f} {gu:.5f} | {za:.6f} {la:10.0f} {ca:7d} | {zl:.6f} {ll:10.0f} {cl:7d}  "
              f"{'OK' if flag else 'MISMATCH'}  (Z_any at exact G {za_exact:.6f})")
    # D0 companion entry, limited ties, g<0.508, a<0.070650
    zd = Z(0.508, True)
    ld = 1e7 * (0.245 * (zd - 0.020 - 0.070650) - 0.0015)
    print(f"D0 companion: Z_lim(0.508)={zd:.6f} loss={ld:.0f} claim 181000")
    print("scaled usefulness after 110,000 loss:", f"{scaled(110000):.6f}", "margin to 80%:",
          4825713 - 110000 - round(1e7 * (t + 0.8 * (q - t))))
    print("scaled after 410,000:", f"{scaled(410000):.6f}", " after 181,000:", f"{scaled(181000):.6f}",
          " original:", f"{scaled(0):.6f}")
    # sensitivity: smallest loss in each row if the ceiling were not rounded, and break-even caps
    for cap in range(0, 80, 2):
        G, A = G_of(cap / 2000)
        la = loss(Z(ceil5(G), False), A)
        ll = loss(Z(ceil5(G), True), A)
        print(f"  cap {cap:2d}: any {la:10.0f}  limited {ll:10.0f}")
    print("ALL TABLE ENTRIES REPRODUCED" if ok else "SOME ENTRY NOT REPRODUCED")
