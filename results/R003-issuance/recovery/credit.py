# SPDX-License-Identifier: Apache-2.0
"""R003 r1. Stress the modified service credit on the earlier gate traces."""
from fractions import Fraction as Q
import hashlib
from itertools import product
from pathlib import Path
import runpy


def check():
    source = Path(__file__).resolve().parents[1]/"omissions.py"
    digest = hashlib.sha256(source.read_bytes().replace(b"\r\n", b"\n")).hexdigest()
    assert digest == "f2646f5d1c2ea0480a92c91a9ada07c372dcc2a6cf828c89fa75cd825189242c"
    gate = runpy.run_path(str(source))
    run, compatible = gate["run"], gate["compatible"]
    weights = (9, 3, 1)
    # Reveal omission of 4 at 3. Explore all compatible pre-recovery histories.
    paths = [[run(o, i, f, 3) for i in range(4) for f in range(3)] for o in (1, 2, 4)]
    triples = variants = naive = 0
    for rows in product(*paths):
        if not compatible(rows):
            continue
        triples += 1
        raw = sum(w for w, r in zip(weights[:2], rows[:2]) if r.issue)
        # Allow arbitrary losses of slot-3 requests on the two plans with 4.
        # A mask bit on a different request time has no effect.
        for losses in product((False, True), repeat=2):
            lost = [r.issue == 3 and b for r, b in zip(rows, losses)] + [False]
            successes = sum(w for w, r, bad in zip(weights, rows, lost)
                            if r.success and not bad)
            naive += 3*successes < raw
            # Any subset can be missing evidence even when service works.
            for evidence in product((False, True), repeat=2):
                credit = sum(weights[i] for i in (0, 1)
                             if rows[i].issue and evidence[i] and not lost[i])
                assert 3*successes >= credit
                assert successes >= credit - 8*bool(rows[2].issue)
                variants += 1
    assert (triples, variants) == (240, 3840) and naive > 0
    print("compatible triples, masks with evidence, raw violations before thinning",
          triples, variants, naive)

    # At a logged request with a lost decision, change D from 0 to 1.
    for covered in (True, False):
        score = Q(covered, 3) - Q(3, 20)
        a, b = 1 + score/2, 1 + score/3
        assert (a, b) == ((Q(131, 120), Q(191, 180)) if covered else
                          (Q(111, 120), Q(171, 180)))
        values = [(a**n + b**n)/2 for n in (47, 48)]
        assert values[0] < 40 and (values[1] >= 40) == covered
        print("credited", covered, "at 47 and 48", *map(float, values))


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    check()
