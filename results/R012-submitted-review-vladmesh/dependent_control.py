# SPDX-License-Identifier: Apache-2.0
"""Negative control: the dependent-draw realisations in companion.md / README.md.
The rule should report a positive bound while the realised paired loss is zero."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from sim import experiment, rule
from pools import readme_pool

pool = readme_pool()


def streams(rows):
    out = []
    for n, segs in rows:
        s = []
        for rank, length in segs:
            s += [rank] * length
        assert len(s) == 5000
        out += [s] * n
    a = np.array(out, dtype=np.int64)
    assert a.shape == (2000, 5000)
    return a


companion = [(962, [(0, 5000)]), (946, [(900, 5000)]), (90, [(1200, 5000)]),
             (1, [(1200, 911), (0, 4089)]), (1, [(0, 1714), (900, 3286)])]
readme = [(962, [(0, 5000)]), (110, [(1200, 5000)]), (927, [(900, 5000)]), (1, [(0, 3613), (900, 1387)])]
for name, rows in (("companion.md two-row example", companion), ("README.md one-row example", readme)):
    out, _ = experiment(pool, None, draws=streams(rows))
    rep = rule(out, pool)
    print(f"{name}: D0={out['Y0']:,} D20 orig={out['Y']:,} D20 submitted={out['Ys']:,} shutdowns={out['shut']}"
          f" realised loss={out['Y']-out['Ys']:,} rule reports {rep} -> "
          f"{'COVERAGE FAILURE (expected: iid assumption broken)' if rep[0] and rep[0] > out['Y']-out['Ys'] else 'no failure'}")
