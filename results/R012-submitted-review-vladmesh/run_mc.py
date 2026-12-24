# SPDX-License-Identifier: Apache-2.0
"""Run R whole experiments (N=2000 campaigns each) for one pool; save per-experiment
summaries and per-prefix population records. Usage: run_mc.py FAMILY ARGS R SEED OUT"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import json, time
import numpy as np
from sim import experiment
import pools

fam, args, R, seed, outp = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), sys.argv[5]
args = [int(v) for v in args.split(',')] if args else []
pool = getattr(pools, fam)(*args)
rng = np.random.default_rng(seed)
agg = None
exps = []
t0 = time.time()
for r in range(R):
    out, rec = experiment(pool, rng, N=2000, record=True)
    exps.append(out)
    if agg is None:
        agg = {k: v.copy() for k, v in rec.items()}
    else:
        for k in agg:
            agg[k] += rec[k]
    # save after every experiment so a timeout keeps completed work
    np.savez(outp + '.npz', **agg, ncamp=2000 * len(exps))
    meta = dict(pool=pool.name, family=fam, args=args, seed=seed, R=len(exps), limited=bool(pool.limited_ties),
                maxmult=int(pool.maxmult_top), delta=float(pool.delta), w=float(pool.w), u=pool.u, t=pool.t,
                secs=time.time() - t0, exps=exps)
    with open(outp + '.json', 'w') as f:
        json.dump(meta, f)
print(pool.name, R, f"{time.time()-t0:.0f}s")
