# SPDX-License-Identifier: Apache-2.0
"""Run with python -I -B run.py followed by all, checks, drift, dominance or calibrate."""
from pathlib import Path
import sys

if not __debug__:
    raise RuntimeError('Assertions must be enabled.')
sys.path.insert(0,str(Path(__file__).resolve().parent))
import calibrate
import checks
import dominance
import drift


if __name__=='__main__':
    jobs = dict(drift=drift.main,dominance=dominance.main,checks=checks.main)
    key = sys.argv.pop(1) if len(sys.argv)>1 else 'all'
    if key=='calibrate':
        calibrate.main()
    else:
        for name in (jobs if key=='all' else [key]):
            print('---',name,flush=True)
            jobs[name]()
        print('Completed with assertions enabled.')
