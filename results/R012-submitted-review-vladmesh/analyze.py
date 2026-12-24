# SPDX-License-Identifier: Apache-2.0
"""Analyse mc/*.json|npz: step-level checks of the joint rule and its coverage."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import glob, json, math
from collections import defaultdict
import numpy as np
import table_check as tc
import pools
from sim import rule, candidates, Pool

H = 5000
WIN = range(2200, 4920)


def load(d):
    by = defaultdict(lambda: [None, []])
    for jf in sorted(glob.glob(os.path.join(d, '*.json'))):
        meta = json.load(open(jf))
        rec = np.load(jf[:-5] + '.npz')
        key = meta['pool']
        if by[key][0] is None:
            by[key][0] = {k: rec[k].astype(np.float64) for k in rec.files}
            by[key].append(meta)
        else:
            for k in rec.files:
                by[key][0][k] = by[key][0][k] + rec[k]
        by[key][1].extend(meta['exps'])
    return by


def main(d):
    by = load(d)
    tot_exp = 0
    fails = defaultdict(int)
    for name, (rec, exps, meta) in sorted(by.items()):
        pool = getattr(pools, meta['family'])(*meta['args'])
        nc = rec['ncamp']
        g = rec['EQ'][H] / (nc * H)
        delta = pool.delta
        print(f"\n=== {name}: {len(exps)} experiments x 2000 campaigns; limited_ties={pool.limited_ties} "
              f"(max multiplicity in top 301 = {pool.maxmult_top}); delta={delta:.4f} w={pool.w:.4f} g_hat={g:.5f}")
        # ---- prefix mean (population) ----
        EQ = rec['EQ'][:H] / nc
        for lab, lim in (("any-ties (budget-only)", False), ("limited-ties (tight)", True)):
            ex = max(EQ[n] - tc.m_n(n, g, lim) for n in WIN)
            n_at = max(WIN, key=lambda n: EQ[n] - tc.m_n(n, g, lim))
            tag = "" if (lim <= pool.limited_ties) else "   [bound not claimed for this pool: planted-error control]"
            print(f"  prefix mean: max_n E[Q_n]-m_n = {ex:+.2f} passes at n={n_at} under {lab}{tag}")
        ex0 = max(EQ[n] - ((n - 10) / 4990 * H * g + (1 - (n - 10) / 4990) * 10 * tc.q) for n in WIN)
        print(f"  planted control: drop timing excess entirely -> max_n E[Q_n]-m_n = {ex0:+.2f}")
        # ---- closure probabilities ----
        PQ = rec['Qlt'][:H] / nc
        PS = rec['ns_closed'][:H] / nc
        se = lambda p_: math.sqrt(max(p_ * (1 - p_), 1e-12) / nc)
        for lab, lim in (("any-ties", False), ("limited", True)):
            bnd = [tc.prob_closed(n, g, lim) for n in WIN]
            dq = [(PQ[n] - b) / max(se(PQ[n]), 1e-9) for n, b in zip(WIN, bnd)]
            ds = [(PS[n] - b) for n, b in zip(WIN, bnd)]
            zb = sum(bnd) / H
            zq = sum(PQ[n] for n in WIN) / H
            zs = sum(PS[n] for n in WIN) / H
            tag = "" if (lim <= pool.limited_ties) else " [not claimed: control]"
            print(f"  closure ({lab}{tag}): Z(g_hat) bound {zb:.4f}; empirical P(Q_n<k) window {zq:.4f};"
                  f" SUBNS closed window {zs:.4f}; min_n (P(Q_n<k)-bound)/SE = {min(dq):+.1f}; "
                  f"min_n P(SUBNS closed)-bound = {min(ds):+.4f}")
        # ---- per-experiment events and coverage ----
        cnt = defaultdict(int)
        ratios = []
        reports = defaultdict(int)
        srcs = defaultdict(lambda: [0, 0])
        for e in exps:
            tot_exp += 1
            NH = e['N'] * H
            y, ys, y0 = e['Y'] / NH, e['Ys'] / NH, e['Y0'] / NH
            c = e['shut'] / e['N']
            loss = e['Y'] - e['Ys']
            ev = {
                'E1 temp<=0.042': e['temp'] <= 0.042,
                'E2 a<=0.042+c': e['a'] <= 0.042 + c,
                'E3 d<=0.02c': e['d'] <= 0.02 * c + 1e-12,
                'E4 y>=g-delta*a-0.678d-0.0015': y >= g - delta * e['a'] - 0.678 * e['d'] - 0.0015,
                'E6 y-ys>=delta(s0-a)-0.0015': (y - ys) >= delta * (e['s0'] - e['a']) - 0.0015,
                'sum p_i<=160': e['sump_max'] <= 160,
            }
            # E5 for the row that would be used
            for cap, la, ll in tc_rows():
                if e['shut'] <= cap:
                    G, A = tc.G_of(cap / 2000)
                    ev['E5 window>=Z_any(G)-0.02'] = e['wnd'] >= tc.Z(tc.ceil5(G), False) - 0.02
                    if pool.limited_ties:
                        ev['E5 window>=Z_lim(G)-0.02'] = e['wnd'] >= tc.Z(tc.ceil5(G), True) - 0.02
                    break
            for k, v in ev.items():
                cnt[k] += bool(v)
                if not v:
                    fails[(name, k)] += 1
            for cb, cs in candidates(e, pool):
                k = cs.split(' cap')[0]
                srcs[k][0] += 1
                srcs[k][1] += cb <= loss
            b, src = rule(e, pool)
            reports[src.split(' cap')[0]] += 1
            if b:
                ratios.append(loss / b)
                if b > loss:
                    fails[(name, 'COVERAGE')] += 1
        print("  events held:", ", ".join(f"{k} {v}/{len(exps)}" for k, v in cnt.items()))
        print("  rule outcomes:", dict(reports), "| each applicable source (covered/applicable):",
              {k: f"{v[1]}/{v[0]}" for k, v in srcs.items()})
        losses = [e['Y'] - e['Ys'] for e in exps]
        shuts = [e['shut'] for e in exps]
        ys_ = [e['Y'] / 1e7 for e in exps]
        print(f"  realised loss min {min(losses):,} median {int(np.median(losses)):,}; shutdowns {min(shuts)}-{max(shuts)};"
              f" orig D20 credit {min(ys_):.5f}-{max(ys_):.5f}; D0 credit {min(e['Y0'] for e in exps)/1e7:.5f}-{max(e['Y0'] for e in exps)/1e7:.5f}")
        if ratios:
            print(f"  coverage: {sum(r >= 1 for r in ratios)}/{len(ratios)} reports below realised loss;"
                  f" min realised/reported = {min(ratios):.2f}")
    print(f"\nTOTAL experiments {tot_exp}; failures: {dict(fails) if fails else 'none'}")


def tc_rows():
    return [(0, 550000, 750000), (20, 410000, 600000), (42, 250000, 400000), (60, 110000, 220000), (70, 35000, 118000)]


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else 'mc')
