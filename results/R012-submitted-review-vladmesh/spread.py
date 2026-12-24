# SPDX-License-Identifier: Apache-2.0
"""Spread of the original D20 total across whole reruns, per pool, and the share inside the
reporting window [0.4816, 0.4826] of joint.md#decision-rule."""
import glob, json, statistics
from collections import defaultdict
by = defaultdict(list)
for f in sorted(glob.glob('mc/*.json')):
    m = json.load(open(f))
    by[m['pool']] += [e['Y'] for e in m['exps']]
for k, ys in sorted(by.items()):
    inside = sum(4816000 <= y <= 4826000 for y in ys)
    print(f"{k:28s} reruns {len(ys)}  mean {statistics.mean(ys):,.0f}  sd {statistics.stdev(ys):,.0f}  inside window {inside}/{len(ys)}")
