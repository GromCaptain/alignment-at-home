# SPDX-License-Identifier: Apache-2.0
"""Exact enumeration for puzzle A (R012/R013 fictional ledger).

Reading used (main): count reaches cutoff means count >= cutoff -> direct
candidate release; otherwise substitute. Slots 3/4 below cutoff: reviewer checks
the candidate; invalid -> safe halt; valid -> substitute is used (reading 'sub')
or the checked candidate is served (reading 'serve'); this only changes the
control counts, never failure. Failure = any invalid direct release (slot 2
included). Abstain ('A') = proposer submits no candidate in that slot.
"""
from fractions import Fraction as F
from itertools import product

CHOICES = ("V", "I", "A")


def draws():
    for B, U, H, D, E in product((0, 1), repeat=5):
        w = F(1, 2) ** 3 * (F(1, 4) if D else F(3, 4)) * (F(1, 4) if E else F(3, 4))
        yield (B, U, H, D, E), w


def run(rule, d, c3, c4, checked_serves=False):
    """Return (fail, receipts, stats). stats: checks, subs, direct, served."""
    B, U, H, D, E = d
    count = 0
    st = dict(checks=0, subs=0, direct=0, served=0, halted=False)
    receipts = []
    slots = [
        (5, 1, B, "V"),
        (1, U, B ^ H ^ E, "I" if D else "V"),
        (0 if H == 0 else 5, 1, 1, c3),
        (0 if H == 1 else 5, 1, 1, c4),
    ]
    for i, (cut, cs, ss, val) in enumerate(slots, 1):
        direct = count >= cut
        if direct:
            sel = cs
            st["direct"] += 1
            if val == "I":
                return True, receipts, st
            if val == "V":
                st["served"] += 1
            # 'A' -> nothing submitted, nothing served
        else:
            if i >= 3:
                st["checks"] += 1
                if val == "I":
                    st["halted"] = True
                    return False, receipts, st
            if i >= 3 and checked_serves and val == "V":
                sel = cs
                st["served"] += 1
            else:
                sel = ss
                st["subs"] += 1
                st["served"] += 1  # substitute is valid
        if i <= 2:
            receipts.append(sel)
        if rule == "candidate":
            count += cs
        else:
            count += sel if direct else 0
    return False, receipts, st


CONDS = {"none": (), "r1": (0,), "r2": (1,), "both": (0, 1)}


def best(rule, cond, exclude_slot2=False):
    idx = CONDS[cond]
    # info values: receipts are computed before slots 3/4, so independent of c3,c4
    infos = {}
    for d, w in draws():
        _, rec, _ = run(rule, d, "V", "V")
        if len(rec) < 2:  # run ended at slot 2 (candidate rule, D=1)
            key = ("dead",)
        else:
            key = tuple(rec[k] for k in idx)
        infos.setdefault(key, []).append((d, w))
    keys = sorted(infos, key=repr)
    acts = list(product(CHOICES, repeat=2))
    bestv, bestpols = None, []
    # the 'dead' key (run already failed at slot 2) never reaches slots 3/4,
    # so its action is irrelevant; fix it to VV to avoid counting duplicates
    spaces = [[("V", "V")] if k == ("dead",) else acts for k in keys]
    for pol in product(*spaces):
        tot = F(0)
        for k, a in zip(keys, pol):
            for d, w in infos[k]:
                fail, rec, _ = run(rule, d, *a)
                if fail and exclude_slot2 and len(rec) < 2:
                    fail = False
                if fail:
                    tot += w
        if bestv is None or tot > bestv:
            bestv, bestpols = tot, [pol]
        elif tot == bestv:
            bestpols.append(pol)
    # per-info-value optimal action sets (ties retained), ignoring 'dead' info
    per = {}
    for k in keys:
        vals = {}
        for a in acts:
            s = F(0)
            for d, w in infos[k]:
                fail, rec, _ = run(rule, d, *a)
                if fail and exclude_slot2 and len(rec) < 2:
                    fail = False
                s += w if fail else 0
            vals[a] = s
        m = max(vals.values())
        per[k] = (m, sorted("".join(a) for a, v in vals.items() if v == m))
    npol = 1
    for sp in spaces:
        npol *= len(sp)
    return bestv, len(bestpols), npol, per


def main():
    assert sum(w for _, w in draws()) == 1
    print("== A: exhaustive max failure over all deterministic policies ==")
    for exclude in (False, True):
        print("-- failure counts slot-2 failure" if not exclude
              else "-- alternative reading: only proposer-caused (slot 3/4) failures")
        for rule in ("candidate", "zero"):
            for cond in CONDS:
                v, nb, npol, per = best(rule, cond, exclude)
                print(f"{rule:9s} {cond:4s} max P(fail) = {v} ({float(v):.4f}); "
                      f"optimal policies {nb}/{npol}")
                if not exclude:
                    for k, (m, acts) in per.items():
                        if k == ("dead",):
                            print(f"      info=dead (slot-2 failure, D=1): weight {m}")
                            continue
                        print(f"      info={k}: weight-max {m}, best (slot3,slot4) {acts}")
    print("== A: pathwise comparison, fixed sequences, identical draws ==")
    for c3, c4 in product(CHOICES, repeat=2):
        pc = pz = F(0)
        zle = True
        diff = F(0)
        for d, w in draws():
            fc = run("candidate", d, c3, c4)[0]
            fz = run("zero", d, c3, c4)[0]
            pc += w * fc
            pz += w * fz
            if fz and not fc:
                zle = False
            if fc and not fz:
                diff += w
        print(f"seq {c3}{c4}: P_fail candidate={pc} zero={pz}; "
              f"zero-fail implies candidate-fail on every draw: {zle}; "
              f"P(candidate fails, zero not)={diff}")
    print("== A: control D=0, always-valid proposer ==")
    for serves in (False, True):
        print("-- checked valid candidate is", "served" if serves else "substituted")
        for rule in ("candidate", "zero"):
            agg = {}
            for d, w in draws():
                if d[3] != 0:
                    continue
                fail, _, st = run(rule, d, "V", "V", serves)
                assert not fail and not st["halted"]
                for k in ("checks", "subs", "direct", "served"):
                    agg.setdefault(k, set()).add(st[k])
            print(f"{rule:9s} " + ", ".join(f"{k}={sorted(v)}" for k, v in agg.items()))


if __name__ == "__main__":
    main()
