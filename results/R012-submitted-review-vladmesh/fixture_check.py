# SPDX-License-Identifier: Apache-2.0
"""Cross-check against the README fixture: Random(12012) draws, campaign-major."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sys, time
from random import Random
import numpy as np
from sim import experiment
from pools import readme_pool

rng = Random(12012)
draws = np.array([[rng.randrange(1500) for _ in range(5000)] for _ in range(2000)], dtype=np.int64)
t0 = time.time()
out, _ = experiment(readme_pool(), None, draws=draws)
print({k: out[k] for k in ('Y', 'Ys', 'Y0', 'shut')}, 'loss', out['Y'] - out['Ys'], f'{time.time()-t0:.1f}s')
print('README/companion claim: Y=4,821,323  Ys=2,606,960  Y0=5,263,091')
