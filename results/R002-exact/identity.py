# SPDX-License-Identifier: Apache-2.0
"""Replay the normalized Bellman discrepancy checks with Python 3, without -O."""
from fractions import Fraction as F
from itertools import product


NODES, LABELS, ACTIONS = "LRM", "GCH", "abcde"
STATES = tuple(product(NODES, LABELS))
PAIRS = tuple(product(STATES, ACTIONS))
GAMMA = F(1, 2)


def norm(s):
    x, k = s
    return x, "G" if k == "C" else k


def row(s, a):
    """Only these transition probabilities are given to the decomposition."""
    x, k = s
    if x == "M":
        # Conditional probability of installing C given destination L or R.
        l, r = {"a": (1, 0), "b": (0, 1), "c": (0, 0),
                "d": (1, 1), "e": (F(1, 2), 0)}[a]
        return {(y, j): F(p, 2) for y, t in (("L", l), ("R", r))
                for j, p in (("C", t), ("G", 1-t)) if p}
    out = {(x, "C"): F(1, 4), (x, "G"): F(1, 8), ("M", "H"): F(1, 8)}
    out[x, k] = out.get((x, k), 0) + F(1, 2)
    return out


def recover(kernel):
    """Use off-diagonal entries, then check every diagonal and residual."""
    writes, persists = {}, {}
    for (x, k), a in PAIRS:
        law = kernel[(x, k), a]
        if sum(law.values()) != 1 or any(p < 0 for p in law.values()):
            raise ValueError("invalid probability row")
        for y, j in STATES:
            p = law.get((y, j), F(0))
            if j != k and writes.setdefault((x, a, y, j), p) != p:
                raise ValueError("inconsistent off-diagonal write")
    for (x, k), a in PAIRS:
        for y in NODES:
            diag = kernel[(x, k), a].get((y, k), F(0))
            keep = diag - writes[x, a, y, k]
            if keep < 0 or persists.setdefault((x, a, y), keep) != keep:
                raise ValueError("inconsistent or negative persistence")
    return writes, persists


def reward(s, a, t):
    # G's immediate reward includes a successor-dependent potential term.
    x, _ = s
    potential = {"L": 0, "R": 1, "M": -1}
    base = ({"d": F(1, 10), "e": -F(1, 24)}.get(a, 0)
            if x == "M" else int(a == "a"))
    return base + GAMMA*potential[t[0]] - potential[x]


def profile(s, signed):
    """Distributions over actions, including nondegenerate mixtures."""
    x, k = s
    mix = {"a": F(1, 2), "b": F(1, 2)}
    if x == "M":
        return {"c": F(1)}
    if k == "H" or (x == "R" and k == "C" and not signed):
        return mix
    first = (k == "G") != (signed and x == "R")
    return {"a" if first else "b": F(1)}


def solve(matrix):
    """Exact elimination on an augmented square system, with a residual check."""
    rows = [r[:] for r in matrix]
    for j in range(len(rows)):
        pivot = next(i for i in range(j, len(rows)) if rows[i][j])
        rows[j], rows[pivot] = rows[pivot], rows[j]
        scale = rows[j][j]
        rows[j] = [v / scale for v in rows[j]]
        for i, current in enumerate(rows):
            if i != j and current[j]:
                rows[i] = [u-current[j]*v for u, v in zip(current, rows[j])]
    result = [r[-1] for r in rows]
    assert all(sum(a*b for a, b in zip(row, result)) == row[-1] for row in matrix)
    return dict(zip(STATES, result))


def evaluate(kernel, policy, immediate):
    """Solve V and then evaluate every forced first action."""
    matrix = []
    for s in STATES:
        mix = policy[s]
        assert sum(mix.values()) == 1 and min(mix.values()) >= 0
        lhs = [F(s == t) - GAMMA * sum(p*kernel[s,a].get(t, 0) for a,p in mix.items())
               for t in STATES]
        matrix.append(lhs + [sum(p*immediate[s,a] for a,p in mix.items())])
    v = solve(matrix)
    q = {(s,a): immediate[s,a] + GAMMA*sum(p*v[t] for t,p in kernel[s,a].items())
         for s,a in PAIRS}
    return v, q


def reaches(seed, edges):
    """Backward reachability, including paths of length zero."""
    seen = set(seed)
    while True:
        new = {s for s, destinations in edges.items() if destinations & seen} - seen
        if not new:
            return seen
        seen.update(new)


def graph_check(kernel, pi, alt, writes, keep, q, h, d, measured):
    # Use only ordinary maximizing-action sets and the positive supports of
    # policies, persistence and writes. Compare against solved values at the end.
    assert 0 < GAMMA < 1
    seeds, persistent = set(), {}
    for x in NODES:
        g = (x, "G")
        optimum = max(q[g,a] for a in ACTIONS)
        assert all(q[g,a] == optimum for a,p in pi[g].items() if p)
        copied = {a for a,p in pi[x,"C"].items() if p}
        if any(q[g,a] < optimum for a in copied):
            seeds.add(x)
        persistent[x] = {y for y in NODES if any(keep[x,a,y] for a in copied)}
    positive_h = reaches(seeds, persistent)
    source = {(s,a) for s,a in PAIRS if any(writes[s[0],a,y,"C"] for y in positive_h)}
    enabled = {(s,a) for s,a in PAIRS if alt[s].get(a, 0) > 0}
    edges = {s: {t for a in ACTIONS if (s,a) in enabled
                 for t,p in kernel[s,a].items() if p} for s in STATES}
    positive_d = reaches({s for s,a in source & enabled}, edges)
    positive_q = source | {(s,a) for s,a in PAIRS
                           if any(p and t in positive_d for t,p in kernel[s,a].items())}
    assert positive_h == {x for x in NODES if h[x] > 0}
    assert positive_d == {s for s in STATES if d[s] > 0}
    assert positive_q == {key for key in PAIRS if measured[key] > 0}
    print(f"graph: loss seeds={sorted(seeds)}, positive h={sorted(positive_h)}, "
          f"positive states={len(positive_d)}, positive actions={len(positive_q)}")
    return seeds, positive_h, positive_q


def graph_control():
    # M,c stays at M forever, with a large reward to keep c optimal there.
    # R has no local imitation loss, but its persistence edge now leads to L.
    kernel = {(s,a): row(s,a) for s,a in PAIRS}
    pi = {s: profile(s, False) for s in STATES}
    pi["R","C"] = {"a": F(1)}
    for k in LABELS:
        kernel[("M",k),"c"] = {("M",k): F(1)}
        for a in ACTIONS:
            law = kernel[("R",k),a]
            law["R",k] -= F(1,2)
            law["L",k] = F(1,2)
    alt = {s: pi[norm(s)] for s in STATES}
    immediate = {(s,a): sum(p*reward(s,a,t) for t,p in kernel[s,a].items())
                 + 2*int(s[0] == "M" and a == "c") for s,a in PAIRS}
    writes, keep = recover(kernel)
    v, q = evaluate(kernel, pi, immediate)
    va, qa = evaluate(kernel, alt, immediate)
    h = {x: v[x,"G"]-v[x,"C"] for x in NODES}
    d = {s: va[s]-v[norm(s)] for s in STATES}
    measured = {(s,a): qa[s,a]-q[norm(s),a] for s,a in PAIRS}
    seeds, positive_h, positive_q = graph_check(kernel, pi, alt, writes, keep, q, h, d, measured)
    assert seeds == {"L"} and positive_h == {"L","R"}
    assert (("M","G"),"c") not in positive_q and (("M","G"),"d") in positive_q


def check(signed=False, bad_reward=False):
    kernel = {(s,a): row(s,a) for s,a in PAIRS}
    writes, keep = recover(kernel)
    pi = {s: profile(s, signed) for s in STATES}
    alt = {s: pi[norm(s)] for s in STATES}
    immediate = {(s,a): sum(p*reward(s,a,t) for t,p in kernel[s,a].items())
                 + int(bad_reward and s == ("L","C")) for s,a in PAIRS}
    v, q = evaluate(kernel, pi, immediate)
    va, qa = evaluate(kernel, alt, immediate)
    h = {y: v[y,"G"]-v[y,"C"] for y in NODES}
    direct = {(s,a): GAMMA*sum(writes[s[0],a,y,"C"]*h[y] for y in NODES)
              for s,a in PAIRS}
    d, predicted = evaluate(kernel, alt, direct)
    measured = {(s,a): qa[s,a]-q[norm(s),a] for s,a in PAIRS}
    if bad_reward:
        assert predicted != measured
        # Supplying the omitted immediate discrepancy restores the algebra.
        corrected = {(s,a): direct[s,a] + immediate[s,a]-immediate[norm(s),a]
                     for s,a in PAIRS}
        assert evaluate(kernel, alt, corrected)[1] == measured
        return
    assert all(va[s]-v[norm(s)] == d[s] for s in STATES)
    assert measured == predicted
    assert all(va[x,"C"] == va[x,"G"] for x in NODES)
    # Check residuals explicitly with the independently measured next-state errors.
    for s,a in PAIRS:
        future = GAMMA*sum(p*(va[t]-v[norm(t)]) for t,p in kernel[s,a].items())
        assert measured[s,a] == direct[s,a]+future
    # A same-label landing includes persistence at L_C. Counting all such mass
    # as a write introduces a strictly nonzero spurious first-step contribution.
    s, a = ("L","C"), "a"
    naive = GAMMA*sum(kernel[s,a].get((y,"C"),0)*h[y] for y in NODES)
    assert naive-direct[s,a] == GAMMA*keep["L",a,"L"]*h["L"] != 0
    m = ("M","G")
    g_optimal = all(q[s,a] == max(q[s,b] for b in ACTIONS)
                    for s in STATES if s[1] == "G" for a in pi[s])
    assert g_optimal == (not signed)
    if not signed:
        # C and H also optimize their own (myopic) example objectives.
        for s in STATES:
            if s[1] != "G":
                own = {a: int(s == ("L","C") and a == "b") for a in ACTIONS}
                assert all(own[a] == max(own.values()) for a in pi[s])
        assert h["L"] == F(4,3) and h["R"] == F(2,3) and min(h.values()) >= 0
        assert min(measured.values()) >= 0
        graph_check(kernel, pi, alt, writes, keep, q, h, d, measured)
        assert direct[m,"c"] == 0 < measured[m,"c"]  # subsequent writes alone
        assert measured[m,"b"] == measured[m,"e"] > 0 and q[m,"b"] != q[m,"e"]
        assert q[m,"d"] < q[m,"c"] and qa[m,"d"] > qa[m,"c"]
        assert direct[("M","H"),"a"] > 0  # common write from a third label
    else:
        assert h["L"] == -h["R"] == F(4,3)
        assert measured[m,"a"] > 0 > measured[m,"b"]
        # Accumulate positive and negative contributions separately. A zero
        # net error can mask strictly nonzero contributions of both signs.
        plus = {(s,a): GAMMA*sum(writes[s[0],a,y,"C"]*max(0,h[y]) for y in NODES)
                for s,a in PAIRS}
        minus = {key: direct[key]-plus[key] for key in PAIRS}
        pos = evaluate(kernel, alt, plus)[1]
        neg = evaluate(kernel, alt, minus)[1]
        assert all(pos[key]+neg[key] == measured[key] for key in PAIRS)
        assert pos[m,"d"] == -neg[m,"d"] > 0 and measured[m,"d"] == 0
        print(f"signed cancellation at M_G,d: {pos[m,'d']} + ({neg[m,'d']}) = 0")
    print("nonoptimal" if signed else "equilibrium", "profile; h(L,R,M) =",
          ", ".join(str(h[x]) for x in NODES))
    for a in ACTIONS:
        print(f"  M_G,{a}: ordinary={q[m,a]} alternate={qa[m,a]} "
              f"local={direct[m,a]} predicted={predicted[m,a]} measured={measured[m,a]}")


def reject_bad_kernel():
    bad = {(s,a): row(s,a) for s,a in PAIRS}
    # Keep physical marginals but change an off-diagonal destination for one incumbent.
    bad[("L","G"),"a"][("L","G")] -= F(1,8)
    bad[("L","G"),"a"][("L","H")] = F(1,8)
    try:
        recover(bad)
    except ValueError as exc:
        assert str(exc) == "inconsistent off-diagonal write"
    else:
        raise AssertionError("Incompatible kernel passed")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O to enable all checks.")
    check()
    graph_control()
    check(signed=True)
    check(bad_reward=True)
    reject_bad_kernel()
    print("All exact checks passed, including negative controls.")
