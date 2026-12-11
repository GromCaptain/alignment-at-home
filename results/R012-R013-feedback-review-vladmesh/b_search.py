# SPDX-License-Identifier: Apache-2.0
"""Exact checks for puzzle B (16 records, prefixes x4, eight ones, yes iff max correct > 10).

Abstract state: per prefix (r, s) = (records read, ones seen). Records inside a
prefix are exchangeable, so only which prefix is read next matters. Feasible
completions: counts c with s_i <= c_i <= s_i + 4 - r_i, sum c = 8 (any such c is
realised by some labelling of the unread records). Quantifiers:
  adaptive worst case = min over reader strategies (trees) of max over assignments
  = game value with an adversary answering consistently (any consistent answer
  path extends to an assignment), computed by memoised minimax.
Independent raw-record checks: part 1 by minimum hitting set over all 12870
labelings; part 2 by replaying the extracted strategy on all 12870 labelings.
"""
from functools import lru_cache
from itertools import combinations, product

P, N, TOT = 4, 4, 8


def yes(c):
    return sum(max(x, N - x) for x in c) > 10


ALLC = [c for c in product(range(N + 1), repeat=P) if sum(c) == TOT]


def feasible(state):
    return [c for c in ALLC
            if all(s <= ci <= s + N - r for (r, s), ci in zip(state, c))]


def verdict(state):
    v = {yes(c) for c in feasible(state)}
    return v.pop() if len(v) == 1 else None


def canon(state):
    return tuple(sorted(state))


@lru_cache(maxsize=None)
def adaptive(state):
    """Minimax number of further reads needed (state canonical)."""
    if not feasible(state):
        raise AssertionError("infeasible state reached")
    if verdict(state) is not None:
        return 0
    best = None
    for i, (r, s) in enumerate(state):
        if r == N:
            continue
        worst = -1
        for b in (0, 1):
            ns = list(state)
            ns[i] = (r + 1, s + b)
            ns = canon(ns)
            if feasible(ns):
                worst = max(worst, adaptive(ns))
        val = 1 + worst
        if best is None or val < best:
            best = val
    return best


def best_moves(state):
    out = []
    for i, (r, s) in enumerate(state):
        if r == N:
            continue
        worst = -1
        for b in (0, 1):
            ns = list(state)
            ns[i] = (r + 1, s + b)
            if feasible(canon(ns)):
                worst = max(worst, adaptive(canon(ns)))
        if 1 + worst == adaptive(canon(state)):
            out.append(i)
    return out


def nonadaptive():
    """For each read-count vector k, does it decide on every consistent outcome?"""
    res = {}
    for k in product(range(N + 1), repeat=P):
        if tuple(sorted(k)) != k:
            continue
        ok = True
        for svec in product(*[range(x + 1) for x in k]):
            st = tuple((ki, si) for ki, si in zip(k, svec))
            if feasible(st) and verdict(st) is None:
                ok = False
                break
        res[k] = ok
    m = min(sum(k) for k, ok in res.items() if ok)
    return m, sorted(k for k, ok in res.items() if ok and sum(k) == m), res


def certificate(c_true):
    """Min #revealed labels (z_i zeros, o_i ones per prefix, within truth) forcing the true verdict."""
    target = yes(c_true)
    best, arg = None, []
    for zo in product(*[[(z, o) for z in range(N - ci + 1) for o in range(ci + 1)]
                        for ci in c_true]):
        st = tuple((z + o, o) for z, o in zo)
        if verdict(st) == target:
            n = sum(z + o for z, o in zo)
            if best is None or n < best:
                best, arg = n, [zo]
            elif n == best:
                arg.append(zo)
    return best, arg


# ---------- raw-record checks (no exchangeability assumption) ----------
REC_PREFIX = [i // N for i in range(16)]
LABELINGS = [sum(1 << j for j in S) for S in combinations(range(16), TOT)]


def counts(mask):
    c = [0] * P
    for j in range(16):
        if mask >> j & 1:
            c[REC_PREFIX[j]] += 1
    return tuple(c)


ANS = {m: yes(counts(m)) for m in LABELINGS}


def raw_min_certificate(truth):
    full = (1 << 16) - 1
    diffs = {(m ^ truth) & full for m in LABELINGS if ANS[m] != ANS[truth]}
    # keep only minimal diff sets
    mins = [d for d in diffs if not any(e != d and e & d == e for e in diffs)]
    for k in range(17):
        hits = []
        for S in combinations(range(16), k):
            sm = sum(1 << j for j in S)
            if all(sm & d for d in mins):
                hits.append(S)
        if hits:
            return k, hits, len(mins)


def raw_replay():
    """Play the minimax strategy (first optimal prefix, next unread record) on every labeling."""
    maxreads, wrong = 0, 0
    hist = {}
    for m in LABELINGS:
        st = [(0, 0)] * P
        reads = 0
        while True:
            v = verdict(tuple(st))
            if v is not None:
                break
            # map canonical best move back to an actual prefix
            order = sorted(range(P), key=lambda i: st[i])
            cs = tuple(st[i] for i in order)
            i = order[best_moves(cs)[0]]
            r, s = st[i]
            rec = i * N + r
            st[i] = (r + 1, s + (m >> rec & 1))
            reads += 1
        if v != ANS[m]:
            wrong += 1
        maxreads = max(maxreads, reads)
        hist[reads] = hist.get(reads, 0) + 1
    return maxreads, wrong, dict(sorted(hist.items()))


def main():
    print("== B: setup ==")
    print("count vectors:", len(ALLC), " yes vectors:", sum(yes(c) for c in ALLC),
          " labelings:", len(LABELINGS), " yes labelings:", sum(ANS.values()))
    print("yes iff sum|c_i-2| >= 4 (parity: sum|c_i-2| is even):",
          all(yes(c) == (sum(abs(x - 2) for x in c) >= 4) for c in ALLC))
    print("== B1: holder certificate for counts (1,3,3,1) ==")
    n, arg = certificate((1, 3, 3, 1))
    print("min labels =", n, "; optimal (zeros,ones) per prefix:", arg)
    k, hits, nm = raw_min_certificate(sum(1 << j for j in (0, 4, 5, 6, 8, 9, 10, 12)))
    print(f"raw check, truth records 0|4,5,6|8,9,10|12 are ones: min hitting set {k}, "
          f"#optimal record sets {len(hits)}, e.g. {hits[:4]}, minimal no-diffs {nm}")
    print("certificate size per count vector (min #labels to force the true verdict):")
    cert = {c: certificate(c)[0] for c in ALLC if tuple(sorted(c)) == c}
    for c, v in sorted(cert.items()):
        print(f"   {c} {'yes' if yes(c) else 'no '} {v}")
    print("max over assignments of min certificate:", max(cert.values()))
    print("== B2: adaptive minimax from margins only ==")
    root = canon(((0, 0),) * P)
    a = adaptive(root)
    print("adaptive worst-case reads =", a, "; memo states:", adaptive.cache_info().currsize)
    mr, wrong, hist = raw_replay()
    print(f"raw replay of extracted strategy on all {len(LABELINGS)} labelings: "
          f"max reads {mr}, wrong verdicts {wrong}, reads histogram {hist}")
    print("lower bound: minimax value with consistent adversary =", a,
          "(exhaustive, so exact; gap 0)")
    m, ks, res = nonadaptive()
    print("== B2: non-adaptive (all reads fixed in advance) ==")
    print("min total reads =", m, "; minimal read vectors (sorted):", ks)
    for t in range(16, 10, -1):
        print(f"   any vector with {t} reads works: "
              f"{any(ok for k, ok in res.items() if sum(k) == t)}")


if __name__ == "__main__":
    main()
