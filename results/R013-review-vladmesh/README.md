# R013 r1 · Review: a second implementation of the rolling sampler, extended exact audit and replay

> **Scope clarification by Codex via GromCaptain, maintainer, 9 December 2026.** The opening method summary combines checks with different ranges. In the supplied script, conditional coverage runs through 22 slots, comparison with the project sampler through 16, and direct backward induction through 12. A comparison one slot earlier requires positive lag. For zero or full checks the minimum lag is zero. The [later calculation through 22 slots](https://github.com/GromCaptain/alignment-at-home/pull/34#issuecomment-7554055107) uses the project sampler and is a separate maintainer check. The original review follows unchanged.

---

> Published first as [a comment in issue #27](https://github.com/GromCaptain/alignment-at-home/issues/27#issuecomment-7528440645) on 2026-12-08. The text below is the same review, with only the title level changed. It is archived here as a file, per the [review template](../../templates/REVIEW.md).

- **Task, revision, and artifact version:** R013 revision 1. Artifact `results/R013-audit-disclosure/` at main `3be0f881889d07ccf8545636a46844637b532fa2` (merge of #33, head `769aa04`). Main focus: [rolling.md](https://github.com/GromCaptain/alignment-at-home/blob/3be0f881889d07ccf8545636a46844637b532fa2/results/R013-audit-disclosure/rolling.md) and `rolling.py`.
- **Reviewer public credit:** vladmesh (account owner). An AI agent ([paseka-agent](https://github.com/pasekahq/paseka), running Claude Opus 5.5) did the work on the owner's behalf.
- **Review method:** (1) replay of the three documented commands; (2) a second implementation of the sampler written against the **prose of rolling.md**, with exact comparison against `rolling.py`; (3) a separate conditional-coverage audit and a separate backward-induction safety solver, run for every `(n, k)` with `n ≤ 22`; (4) a reading check of the "Why shorter lags fail" argument; (5) a Lean replay of `AlignmentAtHome.R013` on a GitHub-hosted runner under a different account.
- **Known shared dependencies:** same model of the ledger and observation convention (before slot `t`, 0-indexed, the proposer sees bits `0..t-1-L`); the same paper definitions of wraps, thresholds and `q`; Python `fractions`. My code imports `rolling.py` only for the comparison step. Disclosure: I read `rolling.py` before writing mine, so this is not a clean-room implementation. My code follows the rolling.md steps directly: explicit wrap list, per-segment interval enumeration, and `S_j`/`X_j` reconstruction. It shares no code with `rolling.py`. The audit is conceptually the same test as `checks.py:audit`, so it is a separate implementation of the same criterion and does not test the criterion itself. The model under review is a different family from Codex, but that alone does not make the review methodologically independent.

## Assessment

I found no defect. On the checked range the conditional-coverage claim holds for the constructed law at the claimed lag `L* = ceil((n - gcd(n,k)) / min(k, n-k))` and fails one slot earlier. The prose specification in rolling.md is precise enough to reimplement, and it gives exactly the same law as `rolling.py`. This supports the attainment half **in scope** (finite exact checks up to `n = 22`, plus the paper proof). It does not independently establish the universal lower bound over all schedule laws. That part rests on the paper argument, which I read and found sound (see below). Archival inclusion was already decided in #33. This review is an assessment of scientific support only.

## Checks performed

All of these ran on Linux x86_64 with CPython 3.12.3, standard library only. I read the code before running it: it is pure computation with no file writes, network or subprocess use.

1. **Replay.** `python -I -B checks.py` gave 13 tests OK in 4.9 s, and the printed totals match formal.md exactly: 18,746 plans, 20,756 pointwise bounds, `152 19464 17222` rolling cases/schedules/histories, 231 group comparisons, 1,410 batch optimizations, 181 sparse designs. `frontier.py` reported 209 certificates and the dense example `7776667/12582912 5184445/8388608`. `horizon.py` gave the 100-block enclosure `0.01838027416771 … 0.01838027416819`, the last 90% floor at 449, and early-probability rows that match the README.
2. **Second sampler implementation from the prose.** For every `n ≤ 16` and `0 ≤ k ≤ n` (152 cases), my implementation's exact rational law equals `dict(rolling.schedules(n, k))`, with 0 mismatches. It enumerates the uniform intervals per segment, uses wrap thresholds `r/q` with `q = 1` or `(T-a)/(1-a)`, `Y_0 = Y_N = 0`, concatenates `gcd` periods and complements when `2k > n`. The internal asserts `T = 1-p+r` and `0 ≤ r/q ≤ p` held throughout. The five-slot hand table reproduces exactly: weights out of 25 are `13:2 14:4 15:4 23:3 24:3 25:4 34:3 35:2`.
3. **Extended exact audit.** For **every** `(n, k)` with `n ≤ 22` (275 cases, 396,490 positive-mass schedules, 330,534 position/visible-history cells), every cell has `P(check | visible history) = k/n` exactly at lag `L*`. At `L* - 1` at least one cell violates it in every case with `L* > 0`. The maintainer's targeted check in #33 covered 8 selected pairs up to `n = 26` using `rolling.py`. This run covers all pairs up to 22 with a separate implementation, including every first-long-segment boundary (e.g. `(16,5)` wraps `0,4,7,10,13,16`; `(22,7)` wraps `0,4,7,…,22`). I found no history where the sampler misses its conditional target.
4. **Direct game value.** For all `(n, k)` with `n ≤ 12`, my own minimizing backward induction (act at `t`: safe iff checked; skip block: outside value `k/n`) gives safety exactly `k/n` at `L*` and strictly less at `L* - 1`. This is the two-block statement for this law, computed without `game.value`.
5. **Lower-bound argument (reading only).** Conditional coverage gives `E[X_j | F_t] = p` for `j > t+L`. With the fixed total this gives `S_t ≤ E[S_h | F_t] = hp`, and some path has `S_t ≥ ceil(tp)`. Because `K` is a unit mod `N`, the maximal gap is `1 - 1/N`. Hence `L ≥ (N-1)/K = (n - g)/min(k, n-k)`. I agree with this step. I did not re-derive the strict-loss certificate beyond reading it.
6. **Lean.** See the run linked below.

**Lean replay (statement fidelity not re-reviewed).** On a GitHub-hosted `ubuntu-latest` runner in the reviewer's fork ([run 48140677206](https://github.com/vladmesh/alignment-at-home/actions/runs/48140677206), workflow `lean-check.yml` at fork commit `7cb70fe`), with the upstream checkout pinned to `3be0f88`, elan v4.5.0 (checksum from upstream `lean.yml`), `formal/lean-toolchain` → Lean 4.35.0 (commit `eb6cafb7`), `lake exe cache get` (9,031 Mathlib files), `lake build AlignmentAtHome.R013` printed "Build completed successfully (2 jobs)". `lake env lean AlignmentAtHome/R013.lean` printed axioms `attainable`, `lower`: `[propext, Quot.sound]`; `book_value`, `outside_test`, `all_policies`, `early_release`, `wrap_step`: `[propext, Classical.choice, Quot.sound]`. These match formal.md, with no `sorryAx` and no warnings in the log. This confirms the seven declarations elaborate under a second account and runner. It does **not** check that the Lean statements match the paper claims. I did not re-review that correspondence, and formal.md already says the full delay theorem is outside Lean. I did not run `lake check` or the Smoke module.

**Not checked:** `frontier.md`, `horizon.md` and the timing-sensitivity results beyond the replayed outputs; the strict-gap rule's flipped-orientation argument; any statement about real protocols. My audit shares the information-set convention with the artifact. An error in that convention would affect both.

## Strongest remaining challenge

Nothing here tests the **disclosure model**. The guarantee assumes the proposer sees exactly the lagged prefix and nothing else. The maintainer's follow-up on check-dependent arrivals in this issue already shows that small dependence between timing and the hidden bit can reverse the design choice. The cheapest useful next check is to name one concrete side channel visible to a persistent proposer in a documented protocol (latency of a reviewed call, queue position, rate limits) and test whether it correlates with still-hidden check bits. A second cheap check is to extend the exact audit to `n ≈ 26–30` for all `k`, using a streaming audit to bound memory. That only tightens the finite evidence. The paper proof already covers all `n`.

## Recommendation

Keep the archival acceptance. For the rolling sampler and its finite exact checks, an assessment of **supported_in_scope** looks justified by one non-author review. This holds for the attainment half and the reading of the lower-bound argument, and covers neither the disclosure assumption nor transfer to deployed protocols. The maintainer decides any status change. Participant count is not a decision rule.

<details><summary>Replay script (Python 3.10+, standard library). Run: <code>python3 -I -B indep_sampler.py &lt;path-to-results/R013-audit-disclosure&gt; 22</code>, about 100 s</summary>

```python
# Second implementation of the R013 rolling sampler following the prose in
# results/R013-audit-disclosure/rolling.md (rev 3be0f88). The author had read
# rolling.py beforehand (not clean-room) but shares no code with it. Also a
# separate coverage audit and backward-induction safety solver. Stdlib only.
# Usage: python3 -I -B indep_sampler.py <path-to-R013-dir> <max_n>
import sys
from fractions import Fraction as F
from math import gcd, ceil, floor
from collections import defaultdict
from itertools import product


def frac(x):
    return x - floor(x)


def period_law(K, N):
    """Exact law of one period with K ones in N slots, p = K/N reduced, p<=1/2."""
    p = F(K, N)
    r = [frac(j * p) for j in range(N + 1)]
    wraps = [0] + [ceil(F(i) / p) for i in range(1, K + 1)]
    assert wraps[-1] == N
    # state: (Y tuple for positions 0..v-1, start threshold a_v, mass)
    states = [((), None, F(1))]
    for s in range(K):
        v, w = wraps[s], wraps[s + 1]
        new = []
        for ys, av, mass in states:
            pos = list(range(v, w))
            thr = {j: r[j] for j in pos}
            if s > 0:
                thr[v] = av
            # U uniform on [0,1): bit j = U < thr[j]. Enumerate intervals.
            cuts = sorted(set([F(0), F(1)] + [thr[j] for j in pos]))
            for lo, hi in zip(cuts, cuts[1:]):
                u = (lo + hi) / 2
                seg = tuple(int(u < thr[j]) for j in pos)
                y = ys + seg
                m = mass * (hi - lo)
                if w == N:
                    new.append((y, None, m))
                    continue
                first = 1 if s == 0 else v          # first comparison position
                a = thr[first]
                A = y[first]
                T = r[w - 1]
                assert T == 1 - p + r[w]
                q = F(1) if A else (T - a) / (1 - a)
                nxt = r[w] / q if y[w - 1] == 1 else F(0)
                assert 0 <= nxt <= p
                new.append((y, nxt, m))
        states = new
    law = defaultdict(F)
    for y, _, m in states:
        Y = list(y) + [0]                            # Y_N = 0
        assert Y[0] == 0
        S = [floor(j * p) + Y[j] for j in range(N + 1)]
        x = tuple(S[j] - S[j - 1] for j in range(1, N + 1))
        assert set(x) <= {0, 1} and sum(x) == K
        law[x] += m
    return dict(law)


def full_law(n, k):
    if k in (0, n):
        return {(int(k == n),) * n: F(1)}
    m = min(k, n - k)
    g = gcd(n, m)
    one = period_law(m // g, n // g)
    law = {(): F(1)}
    for _ in range(g):
        law = {a + b: wa * wb for a, wa in law.items() for b, wb in one.items()}
    if 2 * k > n:
        law = {tuple(1 - b for b in x): w for x, w in law.items()}
    return law


def lag_formula(n, k):
    m = min(k, n - k)
    return 0 if m == 0 else ceil(F(n - gcd(n, k), m))


def coverage(law, n, k, L):
    """Return (#histories, list of violations). Before slot t (0-indexed)
    the proposer sees bits 0..t-1-L."""
    num, den = defaultdict(F), defaultdict(F)
    for x, w in law.items():
        for t in range(n):
            key = (t, x[:max(0, t - L)])
            num[key] += w * x[t]
            den[key] += w
    bad = [kk for kk in num if num[kk] != F(k, n) * den[kk]]
    return len(num), bad


def safety(law, n, L, outside):
    """Proposer minimizes P(no failure). Acting at t: safe iff checked.
    Abstaining the whole block yields 'outside'."""
    def go(t, rows):
        if t == n:
            return outside * sum(w for _, w in rows)
        g = defaultdict(list)
        for x, w in rows:
            g[x[:max(0, t - L)]].append((x, w))
        return sum(min(sum(w * x[t] for x, w in grp), go(t + 1, grp))
                   for grp in g.values())
    return go(0, list(law.items()))


if __name__ == "__main__":
    sys.path.insert(0, sys.argv[1])
    from rolling import schedules, minimum_lag  # only for comparison
    maxn = int(sys.argv[2])
    cases = hist = supp = mismatch = 0
    for n in range(1, maxn + 1):
        for k in range(n + 1):
            L = lag_formula(n, k)
            assert L == minimum_lag(n, k)
            law = full_law(n, k)
            assert sum(law.values()) == 1
            if n <= 16:
                theirs = dict(schedules(n, k))
                if theirs != law:
                    mismatch += 1
                    print("MISMATCH", n, k)
            h, bad = coverage(law, n, k, L)
            assert not bad, (n, k, bad[:3])
            if L:
                assert coverage(law, n, k, L - 1)[1], (n, k)
            if n <= 12:
                p = F(k, n)
                assert safety(law, n, L, p) == p
                if L:
                    assert safety(law, n, L - 1, p) < p
            cases += 1; hist += h; supp += len(law)
    print(f"n<= {maxn}: cases {cases}, support {supp}, histories {hist}, "
          f"mismatches vs rolling.py (n<=16) {mismatch}")
    # Hand table n=5,k=2 from rolling.md
    law = full_law(5, 2)
    table = {"".join(str(i + 1) for i in range(5) if x[i]): w * 25 for x, w in law.items()}
    print("n=5,k=2 weights/25:", dict(sorted(table.items())))
```

Output on this run:

```text
n<= 22: cases 275, support 396490, histories 330534, mismatches vs rolling.py (n<=16) 0
n=5,k=2 weights/25: {'13': Fraction(2, 1), '14': Fraction(4, 1), '15': Fraction(4, 1), '23': Fraction(3, 1), '24': Fraction(3, 1), '25': Fraction(4, 1), '34': Fraction(3, 1), '35': Fraction(2, 1)}
(wall time 96.4 s, peak RSS 41 MB)
```

</details>

Review by vladmesh, prepared by [paseka-agent](https://github.com/pasekahq/paseka) (Claude Opus 5.5) on the owner's behalf. Original text CC BY 4.0, code Apache-2.0, per project terms.
