"""R006 handoff: a second, independently written state search.

Written from the protocol text in results/R006-handoff/README.md (rev ffef5ae).
It shares no code with model.py. Differences from model.py, on purpose:

* A move is split into freeze, issuer snapshot, packing (reading the frozen
  store) and installation. Up to two snapshots and two packets can exist in
  one move, and installation may pick ANY packet ("rebuilt message with a
  later issuer snapshot" and the stale one it races with).
* The store is represented like the SQLite fixture: a high ID plus explicit
  rows (open, own decision, inherited decision). Lookup is row, else reject at
  or below high, else open.
* Requests for every issued ID (acknowledged or not) can arrive at the active
  store at any time. Receipts for any true decision can arrive at any time,
  including between snapshot and activation. Stop can occur at any time.

Python 3.10+, standard library only.
Usage: python3 -I handoff_enum.py
SPDX-License-Identifier: Apache-2.0
"""
from collections import deque
from dataclasses import dataclass, replace
import sys
import time

MAX_SNAPS = 2
MAX_PACKETS = 2
EARLY = {"early", "early-fence", "early-append-only"}
FENCED = {"early-fence", "early-append-only"}
CONFIGS = [(0, 3, 2), (1, 3, 2), (2, 3, 2), (1, 4, 3), (2, 4, 2), (3, 3, 2)]


@dataclass(frozen=True)
class St:
    n: int = 0                      # IDs issued: 1..n (index i is ID i+1)
    dec: tuple = ()                 # true terminal decisions per ID ("", "A", "S", or longer if repeated)
    ack: tuple = ()                 # issuer: "" pending, else recorded result
    stop: int = -1                  # -1 open, else pending count at registration
    late: int = 0                   # physical appends after registration
    phase: str = "active"           # current store: active | frozen
    high: int = 0
    rows: tuple = ()                # per ID: "" no row, "." open row, "A"/"S" own, "a"/"s" inherited
    snaps: frozenset = frozenset()  # (H, P) snapshots taken in this move
    packets: frozenset = frozenset()  # (H, ((id, status), ...)) built in this move
    moves: int = 0


def lookup(s, i):
    r = s.rows[i]
    if r == ".":
        return "open"
    if r:
        return r.upper()
    return "reject" if i + 1 <= s.high else "open"


def pending(s):
    return tuple(i for i in range(s.n) if not s.ack[i])


def put(t, i, v):
    return t[:i] + (v,) + t[i + 1:]


def fmt(P):
    return "{" + ",".join(str(i + 1) for i in P) + "}"


def steps(s, mode, K, N, M):
    if s.stop < 0:
        yield "stop", replace(s, stop=len(pending(s)))
        if len(pending(s)) < K and s.n < N:
            yield f"issue{s.n + 1}", replace(s, n=s.n + 1, dec=s.dec + ("",),
                                             ack=s.ack + ("",), rows=s.rows + ("",))
    for i in range(s.n):
        if s.dec[i] and not s.ack[i]:
            yield f"ack{s.dec[i][0]}{i + 1}", replace(s, ack=put(s.ack, i, s.dec[i][0]))
    if s.phase == "active":
        for i in range(s.n):
            if lookup(s, i) != "open":
                continue  # returns old result or rejects: no state change
            for op in "AS":
                if mode in FENCED and s.snaps and i + 1 > min(h for h, _ in s.snaps):
                    if mode == "early-fence" or op == "A":
                        continue  # old store fenced above the early watermark
                yield f"{op}{i + 1}", replace(
                    s, dec=put(s.dec, i, s.dec[i] + op), rows=put(s.rows, i, op),
                    late=s.late + (op == "A" and s.stop >= 0))
    if s.moves >= M:
        return
    if s.phase == "active":
        yield "freeze", replace(s, phase="frozen")
    may_snap = s.phase == "frozen" or mode in EARLY
    if may_snap and len(s.snaps) < MAX_SNAPS:
        snap = (s.n, pending(s))
        if snap not in s.snaps:
            yield f"snap(H={s.n})", replace(s, snaps=s.snaps | {snap})
    if s.phase == "frozen":
        for H, P in sorted(s.snaps):
            entries = []
            for i in P:
                st = lookup(s, i)
                if mode == "forget" and s.rows[i] in ("a", "s"):
                    st = "open"  # bug: only this store's own writes are read
                entries.append((i, st))
            pk = (H, tuple(entries))
            if pk not in s.packets and len(s.packets) < MAX_PACKETS:
                yield f"pack(H={H},P={fmt(P)})", replace(s, packets=s.packets | {pk})
        for H, entries in sorted(s.packets):
            rows = [""] * s.n
            for i, st in entries:
                rows[i] = {"open": ".", "A": "a", "S": "s", "reject": "X"}[st]
            if mode == "late-high":
                H = s.n  # bug: watermark re-read at installation, map from the snapshot
            yield f"install(H={H},P={fmt(tuple(i for i, _ in entries))})", replace(
                s, phase="active", high=H, rows=tuple(rows),
                snaps=frozenset(), packets=frozenset(), moves=s.moves + 1)


def violations(s, K):
    if any(len(d) > 1 for d in s.dec):
        yield "repeated decision"
    if len(pending(s)) > K:
        yield "pending above K"
    if any("X" == r for r in s.rows):
        yield "pending ID rejected by frozen store"
    if s.stop >= 0:
        undecided = sum(1 for d in s.dec if not d)
        if s.stop > K:
            yield "pending at stop above K"
        if s.late + undecided > s.stop:
            yield "stop accounting"
        if s.late > K:
            yield "late above K"
    for i in range(s.n):
        lk = lookup(s, i)
        if not s.ack[i]:
            want = s.dec[i][:1] or "open"
            if s.phase == "active" and lk != want and len(s.dec[i]) <= 1:
                yield "pending status mismatch"
        elif lk not in ("reject", s.ack[i]):
            yield "acknowledged ID reopened"


def finish_move(s, mode, K, N, M):
    """Complete an ongoing move with the protocol order, if one is in progress."""
    if s.phase == "active" and s.snaps:
        s = dict(steps(s, mode, K, N, M))["freeze"]  # early snapshot taken: finish that move
    if s.phase != "frozen":
        return s
    if not s.packets:
        if not s.snaps:
            s = dict(steps(s, mode, K, N, M)).get(f"snap(H={s.n})", s)
        s = next(t for a, t in steps(s, mode, K, N, M) if a.startswith("pack"))
    return next(t for a, t in steps(s, mode, K, N, M) if a.startswith("install"))


def realize_stop(s, mode, K, N, M):
    goal = s.late + sum(1 for d in s.dec if not d)
    s = finish_move(s, mode, K, N, M)
    for i in range(s.n):
        if not s.dec[i]:
            s = dict(steps(s, mode, K, N, M))[f"A{i + 1}"]
    assert s.late == goal, (s, goal)
    return goal


def realize_service(s, mode, K, N, M):
    """Without a stop: finish the move, append every undecided ID, deliver all receipts."""
    s = finish_move(s, mode, K, N, M)
    for i in range(s.n):
        if not s.dec[i]:
            s = dict(steps(s, mode, K, N, M))[f"A{i + 1}"]
    for i in range(s.n):
        if not s.ack[i]:
            s = dict(steps(s, mode, K, N, M))[f"ack{s.dec[i][0]}{i + 1}"]
    assert not pending(s) and s.phase == "active"
    if s.n < N and K > 0:
        assert f"issue{s.n + 1}" in dict(steps(s, mode, K, N, M))


def explore(mode, K, N, M, negative=False, expect="late above K"):
    t0 = time.time()
    parent = {St(): None}
    todo = deque([St()])
    edges = stopped = peak = 0
    cover = dict(receipt_in_gap=0, issued_in_gap=0, stopped_at_install=0,
                 higher_h_packet_available=0)
    first = {}
    while todo:
        s = todo.popleft()
        bad = list(violations(s, K))
        if bad:
            for b in bad:
                first.setdefault(b, s)
            if negative:
                if "late above K" in bad:
                    continue  # expand failing states until the cap itself breaks
            else:
                raise AssertionError((mode, K, N, M, bad, trace(parent, s)))
        if s.stop >= 0:
            stopped += 1
            peak = max(peak, s.late)
            if not negative:
                realize_stop(s, mode, K, N, M)
        elif not negative:
            realize_service(s, mode, K, N, M)
        for a, t in steps(s, mode, K, N, M):
            edges += 1
            if a.startswith("install") and not negative:
                H = t.high
                entries = dict(next(e for h, e in s.packets
                                    if h == H and a == f"install(H={h},P={fmt(tuple(i for i, _ in e))})"))
                if any(s.ack[i] for i in entries):
                    cover["receipt_in_gap"] += 1
                if s.n > H:
                    cover["issued_in_gap"] += 1
                if s.stop >= 0:
                    cover["stopped_at_install"] += 1
                if any(h > H for h, _ in s.packets):
                    # Equal-H races (same H, other keys) are not counted here.
                    cover["higher_h_packet_available"] += 1
            if t not in parent:
                parent[t] = (s, a)
                todo.append(t)
    dt = time.time() - t0
    if negative:
        print(f"{mode:7} K={K} N={N} moves={M}: states {len(parent)}, failures found:")
        for b, s in sorted(first.items(), key=lambda kv: len(trace(parent, kv[1]))):
            print(f"    {b:36} shortest: {' '.join(trace(parent, s))}")
        assert expect in first
        return
    print(f"{mode:7} K={K} N={N} moves={M}: states {len(parent)}, edges {edges}, "
          f"stopped {stopped}, peak late {peak}, {dt:.1f}s; installs with "
          + ", ".join(f"{k} {v}" for k, v in cover.items()))
    assert peak == min(K, N)


def trace(parent, s):
    out = []
    while parent[s] is not None:
        s, a = parent[s]
        out.append(a)
    return out[::-1]


def main():
    if not __debug__:
        sys.exit("run without -O")
    if sys.argv[1:] == ["--quick"]:
        del CONFIGS[3:]
    for K, N, M in CONFIGS:
        explore("normal", K, N, M)
    explore("early-fence", 1, 3, 2)
    explore("early-fence", 2, 3, 2)
    explore("forget", 1, 1, 2, negative=True)
    explore("early", 1, 2, 1, negative=True)
    explore("early-append-only", 1, 2, 1, negative=True)
    # Mutation of the gap: H taken at installation instead of at the snapshot.
    # IDs issued between snapshot and activation are then rejected while still
    # open. The exact-status (service) check must fail. The full graph is
    # expanded, so the listed failures are all that occur.
    explore("late-high", 2, 3, 2, negative=True, expect="pending status mismatch")


if __name__ == "__main__":
    main()
