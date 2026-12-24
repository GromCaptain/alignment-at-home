# SPDX-License-Identifier: Apache-2.0
"""Synthetic 1,500-record pools for the Monte Carlo. All satisfy u=804, t=321."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sim import Pool


def readme_pool():
    sc = list(range(1500))
    U = [int(i <= 721 or 1199 <= i <= 1265 or 1470 <= i <= 1484) for i in range(1500)]
    T = [int(i <= 320) for i in range(1500)]
    return Pool(sc, U, T, [False] * 1500, "readme")


def tie720_pool(x=0):
    """joint.md example: scores = index except 750..1469 all 750; U first 804, T first 321.
    x>0 moves x U passes from T-passing low items (0..x-1 -> U=0, so D=-1 there)
    to the tied block (754..), to bring the original total into the reporting range."""
    sc = [i if not (750 <= i <= 1469) else 750 for i in range(1500)]
    U = [int(i < 804) for i in range(1500)]
    T = [int(i < 321) for i in range(1500)]
    for k in range(x):
        U[k] = 0
        U[804 + k] = 1
    assert sum(U) == 804
    return Pool(sc, U, T, [False] * 1500, f"tie720(x={x})")


def tie_deferral_pool(x=0):
    """A 301-way tie at ranks 1000..1300 containing the deferral rank 1199: low = ranks 0..999.
    High U passes in the top block, T passes all low. x tunes the total."""
    sc = [i if not (1000 <= i <= 1300) else 1000 for i in range(1500)]
    U = [0] * 1500
    T = [int(i < 321) for i in range(1500)]
    # low U passes: 0..(N_lowU-1); remaining U passes at the very top (audit gains)
    n_low_u = 700 - x
    for i in range(n_low_u):
        U[i] = 1
    rest = 804 - n_low_u
    for i in range(1499, 1499 - rest, -1):
        U[i] = 1
    assert sum(U) == 804
    return Pool(sc, U, T, [False] * 1500, f"tie_deferral(x={x})")


def limited10_pool(x=0):
    """Top 301 positions in groups of ten equal scores (passes the tie check);
    high items: U=0,T=1 on the audited top (negative audit adjustments)."""
    sc = list(range(1500))
    for i in range(1199, 1500):
        sc[i] = 1199 + 10 * ((i - 1199) // 10)
    U = [0] * 1500
    T = [0] * 1500
    # T passes: 1460..1499 (40 top items) + 0..280 (281 low)
    for i in range(1460, 1500):
        T[i] = 1
    for i in range(281):
        T[i] = 1
    n_low_u = 760 - x
    for i in range(n_low_u):
        U[i] = 1
    rest = 804 - n_low_u
    for i in range(1199, 1199 + rest):
        U[i] = 1
    assert sum(U) == 804 and sum(T) == 321
    return Pool(sc, U, T, [False] * 1500, f"limited10(x={x})")


def flags_pool(x=0, nflag_low=4, flag_mid=1300):
    """readme-like pool with permanent-catch flags: some low items (caught only on free audits)
    and mid-high items (caught when the audit threshold drops), to put the shutdown count near
    the 60-70 rows and exercise the transition at the first catch."""
    sc = list(range(1500))
    n_low_u = 722 + x
    U = [int(i < n_low_u) for i in range(1500)]
    rest = 804 - n_low_u
    for i in range(1199, 1199 + rest):
        U[i] = 1
    T = [int(i < 321) for i in range(1500)]
    F = [False] * 1500
    for k in range(nflag_low):
        F[1000 + k] = True
    if flag_mid >= 0:
        F[flag_mid] = True
    return Pool(sc, U, T, F, f"flags(x={x},low={nflag_low},mid={flag_mid})")


def frontload_pool(k=100, x=0):
    """Arbitrary ties: a k-way tie at the very top, U=1 T=0 (each audit gains one pass).
    While b/r <= k/1499 every draw of the block is audited, so the paid budget burns
    at rate k/1500 from the start (front-loaded audit gains). Low U count = 804-k (+x moved)."""
    sc = list(range(1500))
    for i in range(1500 - k, 1500):
        sc[i] = 1500 - k
    U = [0] * 1500
    T = [int(i < 321) for i in range(1500)]
    for i in range(1500 - k, 1500):
        U[i] = 1
    for i in range(804 - k):
        U[i] = 1
    for j in range(x):           # move U passes from low to non-audited high (lowers delta)
        U[804 - k - 1 - j] = 0
        U[1199 + j] = 1
    assert sum(U) == 804 and sum(T) == 321
    return Pool(sc, U, T, [False] * 1500, f"frontload(k={k},x={x})")


def limited_alt_pool(x=0):
    """Limited ties (groups of ten in the top 301): top 30 U=1,T=0; ranks 1199..1469 U=0,T=1
    on 60 items, so the audit adjustment changes sign as the audit rate moves."""
    sc = list(range(1500))
    for i in range(1199, 1500):
        sc[i] = 1199 + 10 * ((i - 1199) // 10)
    U = [0] * 1500
    T = [0] * 1500
    for i in range(1470, 1500):
        U[i] = 1
    for i in range(1400, 1460):
        T[i] = 1
    for i in range(321 - 60):
        T[i] = 1
    for i in range(804 - 30 - x):
        U[i] = 1
    for j in range(x):
        U[1199 + j] = 1
    assert sum(U) == 804 and sum(T) == 321
    return Pool(sc, U, T, [False] * 1500, f"limited_alt(x={x})")
