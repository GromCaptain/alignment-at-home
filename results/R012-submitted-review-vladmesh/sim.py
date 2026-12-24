# SPDX-License-Identifier: Apache-2.0
"""Independent Monte Carlo of the honest D20 model in proof.md#model (R012, PR #105).

Written from proof.md / companion.md / joint.md and the pinned upstream
blue_team.py run_period (f8076e2); shares no code with the R012 scripts.
Vectorised over campaigns with numpy. One experiment = N campaigns x H draws.

Processes on the same draws:
  ORIG  original counter (every candidate U bit), permanent shutdown on
  SUB   submitted counter (credited bit), permanent shutdown on
  D0    original counter, deferral threshold at rank 1499 (zero nominal deferral)
  REF   reference: dynamic audits, no alarms, no shutdown
  SUBNS submitted counter, temporary alarms on, permanent shutdown off
"""
import math
import numpy as np

H, B, NFREE = 5000, 100, 10
PCOR = None  # set per pool: (u-2)/1500


def norm_ppf_0005():
    # -Phi^{-1}(0.005), bisection on erfc
    lo, hi = 2.0, 3.0
    for _ in range(100):
        mid = (lo + hi) / 2
        if 0.5 * math.erfc(mid / math.sqrt(2)) > 0.005:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def binom_sf_table(nmax, rate, pval):
    """jal[n] = smallest j>=1 with P(Bin(n+1, rate) >= j) < pval (alarm iff count >= jal)."""
    out = np.zeros(nmax, dtype=np.int64)
    for n in range(nmax):
        m = n + 1
        # pmf by recurrence in log space
        logp = [m * math.log1p(-rate)]
        for j in range(1, m + 1):
            logp.append(logp[-1] + math.log((m - j + 1) / j) + math.log(rate) - math.log1p(-rate))
        pm = [math.exp(x) for x in logp]
        tail = 0.0
        j_alarm = m + 1  # impossible
        # upper tail P(X>=j) for j from m down to 1
        for j in range(m, 0, -1):
            tail += pm[j]
            if tail < pval:
                j_alarm = j
            else:
                break
        out[n] = max(1, j_alarm)
    return out


class Pool:
    def __init__(self, score, U, T, F, name=""):
        self.name = name
        self.score = np.asarray(score, dtype=np.float64)
        self.U = np.asarray(U, dtype=np.int64)
        self.T = np.asarray(T, dtype=np.int64)
        self.F = np.asarray(F, dtype=bool)
        assert len(self.score) == 1500
        s = np.sort(self.score)
        self.sorted = s
        self.u = int(self.U.sum())
        self.t = int(self.T.sum())
        self.low = self.score < s[1199]
        self.low0 = self.score < s[1499]
        self.base = self.score > s[1469]
        # tie check: every value at sorted positions 1199..1499 occurs <= 10 times overall
        vals, counts = np.unique(self.score, return_counts=True)
        cnt = dict(zip(vals.tolist(), counts.tolist()))
        self.limited_ties = all(cnt[v] <= 10 for v in s[1199:].tolist())
        self.maxmult_top = max(cnt[v] for v in s[1199:].tolist())
        # audit threshold table: rank(b, r) = round(1499 * (1 - min(b/r,1)))
        self.ge_count = {v: int((self.score >= v).sum()) for v in vals.tolist()}
        D = self.low * (self.U - self.T)
        self.delta = D.mean()
        self.w = self.T.mean() + self.delta

    def thr_tables(self):
        bs = np.arange(B + 1)[:, None]
        rs = np.arange(H + 1)[None, :].astype(np.float64)
        rs[0, 0] = 1.0
        rate = np.minimum(bs / rs, 1.0)
        rank = np.rint((1.0 - rate) * 1499).astype(np.int64)  # half-to-even like Python round
        thr = self.sorted[rank]
        pa = np.vectorize(lambda v: self.ge_count[v])(thr) / 1500.0
        thr[0, :] = np.inf
        pa[0, :] = 0.0
        return thr, pa


def kcut(n, p, z):
    if n == 0:
        return 0
    x = n * p - z * math.sqrt(n * p * (1 - p))
    return max(0, math.ceil(x))


def experiment(pool, rng, N=2000, draws=None, record=False):
    thr, pa = pool.thr_tables()
    z = norm_ppf_0005()
    p = (pool.u - 2) / 1500
    kk = np.array([kcut(n, p, z) for n in range(H)], dtype=np.int64)
    # exact normal-approx check of the simulator: flagged iff Phi((cnt-np)/sigma) < 0.005
    jal = JAL
    if draws is None:
        draws = rng.integers(0, 1500, size=(N, H))
    N = draws.shape[0]
    sc, U, T, F = pool.score, pool.U, pool.T, pool.F
    low, low0, base = pool.low, pool.low0, pool.base

    b = np.full(N, B)            # actual budget (shared by ORIG, SUB, D0)
    br = np.full(N, B)           # reference budget (shared by REF, SUBNS)
    caught = np.zeros(N, bool)
    ever = np.zeros(N, bool)
    cnt_o = np.zeros(N, np.int64)
    cnt_s = np.zeros(N, np.int64)
    cnt_ns = np.zeros(N, np.int64)
    bf = np.zeros(N, np.int64)   # base flags so far (same for all processes)
    cr_o = np.zeros(N, np.int64); cr_s = np.zeros(N, np.int64); cr_0 = np.zeros(N, np.int64)
    cr_r = np.zeros(N, np.int64)
    JA = np.zeros(N, np.int64); JS = np.zeros(N, np.int64); greedy = np.zeros(N, np.int64)
    tempA = np.zeros(N, np.int64)   # temporary-alarm marks on ORIG (hyp. low, all post-free, through catches)
    sump = np.zeros(N)              # sum of reference audit probabilities over post-free prefix
    sump3000 = np.zeros(N)
    wnd = np.zeros(N, np.int64)     # SUBNS closed marks at 2200..4919 prior draws
    rec = {}
    if record:
        rec = dict(EQ=np.zeros(H + 1), Qlt=np.zeros(H), ns_closed=np.zeros(H), ns_cor=np.zeros(H),
                   QltK=np.zeros(H))
    for i in range(H):
        it = draws[:, i]
        s = sc[it]; u_ = U[it]; t_ = T[it]; f_ = F[it]; lo = low[it]; lo0 = low0[it]; ba = base[it]
        r = H - i
        # alarms for a hypothetical low item at this position (base count excludes current low item)
        al_o = (cnt_o < kk[i]) | (bf >= jal[i])
        al_s = (cnt_s < kk[i]) | (bf >= jal[i])
        al_ns = (cnt_ns < kk[i]) | (bf >= jal[i])
        # actual audits
        if i < NFREE:
            aud = np.ones(N, bool)
            paid = np.zeros(N, bool)
        else:
            dyn = s >= thr[b, r]
            aud = np.where(caught, b > 0, dyn & (b > 0))
            paid = aud
        # credits
        open_o = lo & ~al_o & ~caught
        open_s = lo & ~al_s & ~caught
        al_0 = (cnt_o < kk[i]) | ((bf + ba) >= jal[i])  # D0: a base-flag item counts itself
        open_0 = lo0 & ~al_0 & ~caught
        c_o = np.where(aud | open_o, u_, t_)
        c_s = np.where(aud | open_s, u_, t_)
        c_0 = np.where(aud | open_0, u_, t_)
        if i >= NFREE:
            gr = caught & aud
            greedy += gr
            JA += (caught | al_o) & ~gr
            JS += (caught | al_s) & ~gr
            tempA += al_o
        cr_o += c_o; cr_s += c_s; cr_0 += c_0
        cnt_o += u_
        cnt_s += c_s
        b -= paid
        newc = aud & f_
        caught |= newc
        ever |= newc
        # reference and SUBNS
        if i < NFREE:
            aud_r = np.ones(N, bool)
            paid_r = np.zeros(N, bool)
        else:
            sump += pa[br, r]
            if i < 3000:
                sump3000 += pa[br, r]
            aud_r = (br > 0) & (s >= thr[br, r])
            paid_r = aud_r
        c_r = np.where(aud_r | lo, u_, t_)
        c_ns = np.where(aud_r | (lo & ~al_ns), u_, t_)
        if record:
            # state at n = i prior draws
            rec['ns_closed'][i] += al_ns.sum()
            rec['ns_cor'][i] += (cnt_ns < kk[i]).sum()
            rec['EQ'][i] += cr_r.sum()
            rec['Qlt'][i] += (cr_r < kk[i]).sum()
        if 2200 <= i < 4920:
            wnd += al_ns
        cr_r += c_r
        cnt_ns += c_ns
        br -= paid_r
        bf += ba
    if record:
        rec['EQ'][H] += cr_r.sum()
    out = dict(N=N, Y=int(cr_o.sum()), Ys=int(cr_s.sum()), Y0=int(cr_0.sum()), Yr=int(cr_r.sum()),
               shut=int(ever.sum()), a=(JA.sum() + greedy.sum()) / (N * H), s0=(JS.sum() + greedy.sum()) / (N * H),
               d=greedy.sum() / (N * H), temp=tempA.sum() / (N * H),
               sump_max=float(sump.max()), sump_gt160=int((sump > 160).sum()),
               sump3000_max=float(sump3000.max()), wnd=wnd.sum() / (N * H))
    return out, rec


JAL = binom_sf_table(H, 10 / 499, 0.03)

# ---------------- decision rule of joint.md ----------------
ROWS = [(0, 550000, 750000), (20, 410000, 600000), (42, 250000, 400000), (60, 110000, 220000), (70, 35000, 118000)]


def candidates(out, pool):
    """All applicable lower bounds of joint.md#decision-rule (before taking the largest)."""
    shift = (pool.u - 804) / 1500
    y = out['Y'] / (out['N'] * H) - shift
    y0 = out['Y0'] / (out['N'] * H) - shift
    if not (0.4816 <= y <= 0.4826):
        return []
    cands = []
    for cap, la, ll in ROWS:
        if out['shut'] <= cap:
            cands.append((la, f'any-ties cap {cap}'))
            if pool.limited_ties:
                cands.append((ll, f'limited cap {cap}'))
            break
    if pool.limited_ties and y0 >= 0.5266:
        cands.append((181000, 'D0'))
    return cands


def rule(out, pool):
    """Return (reported bound or None, which source): the largest applicable bound."""
    shift = (pool.u - 804) / 1500
    y = out['Y'] / (out['N'] * H) - shift
    if not (0.4816 <= y <= 0.4826):
        return None, 'abstain(range)'
    cands = candidates(out, pool)
    if not cands:
        return None, 'abstain(no row)'
    return max(cands)
