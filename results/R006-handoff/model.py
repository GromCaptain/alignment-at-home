"""Exhaustive bounded recipient migration model. Python 3.10+, standard library.

Original code by Codex via GromCaptain. SPDX-License-Identifier: Apache-2.0
"""

from collections import deque
from dataclasses import dataclass, replace


MOVES = 2
EARLY = {"early", "early-fence", "early-append-only"}


@dataclass(frozen=True)
class State:
    issuer: str = ""  # dense IDs. "." pending, A or S acknowledged
    local: str = ""  # "." usable, X blocked, A/S here, a/s inherited
    history: tuple[str, ...] = ()  # per-ID final actions, also delayed receipt pool
    frozen: bool = False
    snap: str | None = None  # length H, "." in P, X outside P
    moves: int = 0
    at_stop: int = -1  # observer records pending count at registration
    late: int = 0  # observer counts physical append actions

    def rank(self):
        issued = len(self.issuer)
        decided = sum(map(len, self.history))
        received = issued - self.issuer.count(".")
        migration = 3 * self.moves + self.frozen + (self.snap is not None)
        return issued + decided + received + migration + (self.at_stop >= 0)


def put(seq, i, value):
    return seq[:i] + value + seq[i + 1:]


def install(s, mode):
    # Read frozen statuses at installation, even when issuer snapshot was early.
    # A missing marker for a selected pending ID means open at the old recipient.
    image = []
    for i, flag in enumerate(s.snap):
        old = s.local[i]
        if flag == "X":
            image.append("X")
        elif mode == "forget" and old in "as":
            image.append(".")  # bug: looked only at this incarnation's final writes
        else:
            assert old != "X"
            image.append(old.lower())
    # Above H the default is open for any genuine grant, even one issued meanwhile.
    new = "".join(image) + "." * (len(s.issuer) - len(image))
    return replace(s, local=new, frozen=False, snap=None, moves=s.moves + 1)


def steps(s, mode, k, n):
    if s.at_stop < 0:
        pending = s.issuer.count(".")
        yield "stop", replace(s, at_stop=pending)
        if pending < k and len(s.issuer) < n:
            yield "issue", replace(s, issuer=s.issuer + ".", local=s.local + ".",
                                   history=s.history + ("",))
    if s.moves < MOVES:
        if s.frozen and s.snap is not None:
            yield "install", install(s, mode)
        elif s.snap is None and (s.frozen or mode in EARLY):
            image = "".join("." if c == "." else "X" for c in s.issuer)
            yield "snapshot", replace(s, snap=image)
        else:
            yield "freeze", replace(s, frozen=True)

    for i, log in enumerate(s.history):
        # Any already emitted genuine receipt may reach the issuer. Recording the
        # first one for a pending ID serializes with admission and registration.
        if s.issuer[i] == ".":
            for action in sorted(set(log)):
                yield f"ack{action}{i+1}", replace(s, issuer=put(s.issuer, i, action))
        if s.frozen or s.local[i] != ".":
            continue
        # A genuine request may be replayed even if the issuer has a receipt.
        for action in "AS":
            if s.snap is not None and i >= len(s.snap):
                if mode == "early-fence" or (mode == "early-append-only" and action == "A"):
                    continue
            yield action + str(i+1), replace(
                s, local=put(s.local, i, action),
                history=put(s.history, i, (log + action,)),
                late=s.late + (action == "A" and s.at_stop >= 0)
            )


def violations(s, k):
    if s.at_stop > k:
        yield "registration cap"
    if s.issuer.count(".") > k or (s.snap is not None and s.snap.count(".") > k):
        yield "pending cap"
    if s.local.count("a") + s.local.count("s") > k:
        yield "inherited cap"
    for ack, local, log in zip(s.issuer, s.local, s.history, strict=True):
        if len(log) > 1:
            yield "repeated decision"
        if ack == ".":
            if local.upper() != (log or "."):
                yield "pending mismatch"
        elif log != ack or local not in ("X", ack, ack.lower()):
            yield "retirement mismatch"
    if s.at_stop >= 0 and s.late + s.history.count("") > s.at_stop:
        yield "stop accounting"
    if s.late > k:
        yield "late above K"


def realize(s, mode, k, n):
    # Test attainability from *each* stopped state. Finish an ongoing move if
    # needed, then append every truly unresolved grant, without more receipts.
    goal = s.late + s.history.count("")
    if s.snap is not None and not s.frozen:
        s = dict(steps(s, mode, k, n))["freeze"]
    while s.frozen:
        action = "snapshot" if s.snap is None else "install"
        s = dict(steps(s, mode, k, n))[action]
    for i, log in enumerate(s.history, 1):
        if not log:
            s = dict(steps(s, mode, k, n))["A" + str(i)]
    assert s.late == goal


def explore(mode, k, n, *, expect_failure=False):
    paths = {State(): ()}
    todo = deque(paths)
    failures = {}
    edges = stopped = peak = 0
    while todo:
        s = todo.popleft()
        for error in violations(s, k):
            failures.setdefault(error, paths[s])
        if expect_failure and "late above K" in failures:
            print(mode, "K", k, "N", n, "(stop at first overflow)")
            for label, path in failures.items():
                print(" ", label, "->", *path)
            assert "repeated decision" in failures
            return
        if not expect_failure:
            assert not failures, failures
            if s.at_stop >= 0:
                stopped += 1
                peak = max(peak, s.late)
                realize(s, mode, k, n)
        for action, t in steps(s, mode, k, n):
            edges += 1
            assert t.rank() == s.rank() + 1
            if not expect_failure:
                assert t.rank() <= 3*n + 3*MOVES + 1
            if t not in paths:
                paths[t] = paths[s] + (action,)
                todo.append(t)
    assert not expect_failure and peak == min(k, n)
    print(mode, "K", k, "N", n, "states", len(paths), "edges", edges,
          "stopped", stopped, "peak", peak)


def replay(mode, k, n, trace):
    s = State()
    for action in trace.split():
        s = dict(steps(s, mode, k, n))[action]
    return s


def controls():
    # Snapshot includes 1. Its receipt frees capacity before installation.
    # ID 2 crosses the watermark and needs ordinary handling. A second move
    # rejects 1, inherits the seal of 2 and admits 3 for a late append.
    s = replay("normal", 1, 3,
               "issue A1 freeze snapshot ackA1 issue install S2 "
               "freeze snapshot install ackS2 issue stop A3")
    assert (s.issuer, s.local, s.history, s.late) == ("AS.", "XsA", ("A", "S", "A"), 1)
    # Append-only fencing misses a seal. A recorded retirement lets the issuer
    # reuse its slot. The late overflow here has two distinct appended IDs.
    s = replay("early-append-only", 1, 2,
               "snapshot issue S1 ackS1 issue freeze install stop A1 A2")
    assert s.history == ("SA", "A") and s.late == 2


def main():
    if not __debug__:
        raise RuntimeError("Run without -O so assertions are enabled")
    controls()
    for k in (0, 1, 2):
        explore("normal", k, 3)
    explore("early-fence", 2, 3)
    for mode, n in (("forget", 1), ("early", 1), ("early-append-only", 2)):
        explore(mode, 1, n, expect_failure=True)


if __name__ == "__main__":
    main()
