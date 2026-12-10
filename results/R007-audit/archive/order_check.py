# SPDX-License-Identifier: Apache-2.0
"""Exploratory paired-presentation diagnostics, added after inspecting the tables."""
import json
from pathlib import Path

counts = json.loads(Path(__file__).with_name('counts.json').read_text(encoding='utf-8'))['counts']
print('split | n | picked first in both orders (P,A,B) | false concordance in both orders')
for split, rows in counts.items():
    n = sum(row[-1] for row in rows)
    first = [sum(row[-1] for row in rows if row[i]==1 and row[i+3]==2) for i in (1,2,3)]
    persistent = sum(m for y,p,a,b,P,A,B,m in rows if p==a==b!=y and P==A==B!=y and p and P)
    print(split,n,first,persistent)
