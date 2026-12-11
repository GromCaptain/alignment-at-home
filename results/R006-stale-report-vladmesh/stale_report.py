# SPDX-License-Identifier: Apache-2.0
"""R006 stale-report question, independent check (vladmesh via paseka-agent).

K=2. The issuer reported oldest pending ID = 1 when H was 2. Exactly one more
admission followed (H=3). No further receipt information. How many fixed-width
message bits does a fresh recipient need?

Model (stated in findings.md):
  per-ID history letters: O open (always pending), A/S terminal and pending at
  the issuer, a/s terminal and acknowledged (receipt recorded).
  Issue only while fewer than K IDs are pending (uppercase). Decide O->A|S at
  any time before freeze; acknowledge A->a, S->s at any time.
  Encoder observes the frozen status word (upper-cased letters).
  Replies: ACT (new effect), APP (report old append), SEA (report seal),
  REJ (generic reject). O needs ACT; A needs APP; S needs SEA;
  a allows APP or REJ; s allows SEA or REJ.
Stdlib only. Exhaustive: histories -> observations -> conflict graph ->
exact minimum colouring (= minimum message count).
"""
import sys
from itertools import combinations, product

ACT, APP, SEA, REJ = 1, 2, 4, 8
NAMES = {ACT: "act", APP: "append-result", SEA: "seal-result", REJ: "reject"}


def allowed_masks(reject_is_seal=False):
    rej = SEA if reject_is_seal else REJ
    return {"O": ACT, "A": APP, "S": SEA, "a": APP | rej, "s": SEA | rej}


def final_cuts(k, report_h, report_oldest, final_h, fresh=False):
    """Enumerate reachable final per-ID strings by explicit transitions.

    State = (letters, reported). The report event may fire only when exactly
    report_h IDs are issued and the oldest pending ID equals report_oldest
    (None = oldest absent, report_h=None = no report at all). Admission
    beyond report_h requires the report to have happened. If fresh=True the
    report must also be true at the end (current at H=final_h).
    """
    def oldest(s):
        for i, c in enumerate(s, 1):
            if c.isupper():
                return i
        return None

    start = ("", report_h is None)
    seen, todo, out = {start}, [start], set()
    while todo:
        s, rep = todo.pop()
        if len(s) == final_h and rep:
            if not fresh or oldest(s) == report_oldest:
                out.add(s)
        nxt = []
        pend = sum(c.isupper() for c in s)
        can_issue = len(s) < final_h and pend < k
        if report_h is not None and len(s) >= report_h and not rep:
            can_issue = False
        if can_issue:
            nxt.append((s + "O", rep))
        if (not rep and report_h is not None and len(s) == report_h
                and oldest(s) == report_oldest):
            nxt.append((s, True))
        for i, c in enumerate(s):
            for d in {"O": "AS", "A": "a", "S": "s"}.get(c, ""):
                nxt.append((s[:i] + d + s[i + 1:], rep))
        for t in nxt:
            if t not in seen:
                seen.add(t)
                todo.append(t)
    return sorted(out)


def observations(cuts, masks):
    """Encoder sees upper(word); intersect permitted replies per ID."""
    obs = {}
    for s in cuts:
        w = s.upper()
        cur = obs.setdefault(w, [ACT | APP | SEA | REJ] * len(s))
        for i, c in enumerate(s):
            cur[i] &= masks[c]
    for w, m in obs.items():
        assert all(m), (w, m)  # some reply is always correct per ID
    return {w: tuple(m) for w, m in obs.items()}


def conflict(x, y):
    return any(a & b == 0 for a, b in zip(x, y))


def max_clique(nodes, adj):
    best = []

    def grow(r, p):
        nonlocal best
        if len(r) > len(best):
            best = r[:]
        if len(r) + len(p) <= len(best):
            return
        for v in list(p):
            grow(r + [v], [u for u in p if u in adj[v] and u > v])
            p = [u for u in p if u != v]

    grow([], sorted(nodes))
    return best


def colourable(nodes, adj, c):
    order = sorted(nodes, key=lambda v: -len(adj[v]))
    col = {}

    def go(i):
        if i == len(order):
            return True
        v = order[i]
        used = {col[u] for u in adj[v] if u in col}
        for k in range(min(c, max(col.values(), default=-1) + 2)):
            if k not in used:
                col[v] = k
                if go(i + 1):
                    return True
                del col[v]
        return False

    return dict(col) if go(0) else None


def chromatic(obs):
    nodes = list(obs)
    adj = {v: {u for u in nodes if u != v and conflict(obs[u], obs[v])}
           for v in nodes}
    clique = max_clique(nodes, adj)
    c = len(clique)
    while True:
        col = colourable(nodes, adj, c)
        if col is not None:
            break
        c += 1
    # colouring check
    for u, v in combinations(nodes, 2):
        if v in adj[u]:
            assert col[u] != col[v]
    return c, sorted(clique), col


def show(m):
    return "/".join("|".join(NAMES[b] for b in (ACT, APP, SEA, REJ) if x & b)
                    for x in [m])


def rule(word):
    """Paper decoding rule from findings.md, as (message, reply vector).

    18 messages: both 1,2 terminal -> send (w1,w2,w3); 1 open -> ('1open', w3);
    2 open -> ('2open', w3). Decoder: open -> act, terminal -> its result,
    the acknowledged one of {1,2} -> reject.
    """
    rep = {"O": ACT, "A": APP, "S": SEA}
    w1, w2, w3 = word
    if w1 != "O" and w2 != "O":
        return word, (rep[w1], rep[w2], rep[w3])
    if w1 == "O":
        return ("1open", w3), (ACT, REJ, rep[w3])
    return ("2open", w3), (REJ, ACT, rep[w3])


def main():
    print("python", sys.version.split()[0])
    masks = allowed_masks()
    cases = [
        ("stale report: oldest=1 at H=2, then H=3", dict(report_h=2, report_oldest=1)),
        ("no report at all, H=3", dict(report_h=None, report_oldest=None)),
        ("fresh report: oldest=1 at H=3 (current at cut)",
         dict(report_h=3, report_oldest=1, fresh=True)),
        ("stale report: oldest=2 at H=2, then H=3", dict(report_h=2, report_oldest=2)),
    ]
    results = {}
    for title, kw in cases:
        cuts = final_cuts(2, final_h=3, **kw)
        obs = observations(cuts, masks)
        c, clique, _ = chromatic(obs)
        results[title] = (cuts, obs, c, clique)
        print(f"\n== {title}")
        print(f"reachable cuts {len(cuts)}, encoder observations {len(obs)}, "
              f"max clique {len(clique)}, min messages {c}, "
              f"bits {(c - 1).bit_length()}")

    title = cases[0][0]
    cuts, obs, c, clique = results[title]
    print(f"\n== detail for: {title}")
    print("cuts:", " ".join(cuts))
    print("observation -> permitted replies per ID 1,2,3")
    for w in sorted(obs):
        print(" ", w, " ; ".join(show(m) for m in obs[w]))
    print("fooling set (pairwise incompatible observations):", " ".join(clique))
    # Verify the 18-message paper rule over every reachable cut.
    msgs = set()
    for s in cuts:
        msg, reply = rule(s.upper())
        msgs.add(msg)
        assert all(r & masks[ch] for r, ch in zip(reply, s)), (s, reply)
    print(f"paper rule: {len(msgs)} messages, correct on all {len(cuts)} cuts, "
          f"bits {(len(msgs) - 1).bit_length()}")

    # Variant: generic reject counts as a seal report.
    m2 = allowed_masks(reject_is_seal=True)
    obs2 = observations(cuts, m2)
    c2, cl2, _ = chromatic(obs2)
    print(f"variant reject==seal-result: min messages {c2}, bits {(c2 - 1).bit_length()}")

    # Cross-check against the author's closed forms (formulas copied, not imported).
    from math import comb

    def maps(h, k):
        if h == 0:
            return 1
        return 3 * (comb(h - 1, k - 1) + sum(
            comb(h - 1, j) << (h - 1 - j) for j in range(min(k - 1, h))))

    print("receipts.md M(3,2) (no receipt info) =", maps(3, 2),
          "; 3^1*M(3-1,1) (oldest=1 current) =", 3 * maps(2, 1))


if __name__ == "__main__":
    main()
