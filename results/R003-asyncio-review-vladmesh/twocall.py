# SPDX-License-Identifier: Apache-2.0
"""Independent replay of the R003 busy two-call example (H then T) and of the
one-yield variant. Stdlib asyncio only; no code shared with replay.py.

Logger: one global monotonic sequence counter shared by the controller, the
helper and the decision, so calls, receipts and actions are totally ordered.

Run: python3 -I -B twocall.py [--pytask]   (summary + key traces)
"""
import asyncio
import itertools
import sys
from collections import defaultdict


class Log:
    def __init__(self):
        self.seq = itertools.count(1)
        self.recs = []

    def __call__(self, who, ev, **kw):
        self.recs.append((next(self.seq), who, ev, tuple(sorted(kw.items()))))

    def find(self, ev):
        return [r for r in self.recs if r[2] == ev]


def tstate(task):
    return (task.done(), task.cancelled(), task.cancelling())


def token_name(exc, tokens):
    args = exc.args
    for name, tok in tokens.items():
        if args and args[0] is tok:
            return name
    return "none" if not args else "other"


def drop_requests(t):
    # Closed experiment only: clear this task's outstanding request count.
    # The task is passed explicitly (asyncio.current_task() does not see
    # pure-Python tasks on 3.14 when they are installed via a task factory).
    while t.cancelling():
        t.uncancel()


async def helper_coro(gate, log, tokens, absorb, me):
    log("helper", "enter")
    try:
        await gate
    except asyncio.CancelledError as exc:
        log("helper", "caught", token=token_name(exc, tokens))
        if not absorb:
            log("helper", "reraise")
            raise
        drop_requests(me["child"])
        log("helper", "absorbed")
    log("helper", "return")


async def decision_coro(waiter, log, tokens, plan, cleanup, catch_all, me):
    log("decision", "enter")
    pause = False
    try:
        await waiter
        log("decision", "wait_returned")
    except asyncio.CancelledError as exc:
        # handler entry, before action one
        log("decision", "receipt", token=token_name(exc, tokens), at="before_action1")
        log("decision", "handler")
        pause = True                      # pause on receipt of any cancellation
    for slot, bit in enumerate(plan, 1):
        act = 1 if pause else int(bit)
        log("decision", "action", slot=slot, value=act)
        try:
            await asyncio.sleep(0)        # actions one event-loop yield apart
        except asyncio.CancelledError as exc:
            log("decision", "receipt", token=token_name(exc, tokens),
                at="after_action%d" % slot)
            if not catch_all:
                raise                     # wait-only policy (as in the README fixture)
            log("decision", "late_handler")
            pause = True                  # catch-all policy: pause remaining slots
    if cleanup:
        drop_requests(me["parent"])
    log("decision", "end")


async def episode(route, absorb, phase, order, yields, cleanup, catch_all, plan="00"):
    loop = asyncio.get_running_loop()
    log = Log()
    tokens = {"H": object(), "T": object()}   # distinct in-memory messages
    gate = loop.create_future()
    me = {}
    child = me["child"] = asyncio.create_task(helper_coro(gate, log, tokens, absorb, me))
    waiter = asyncio.shield(child) if route == "shield" else child
    parent = me["parent"] = asyncio.create_task(
        decision_coro(waiter, log, tokens, plan, cleanup, catch_all, me))
    # let both tasks reach their awaits
    while not (log.find("enter") and len(log.find("enter")) == 2):
        await asyncio.sleep(0)
    assert not gate.done() and not child.done() and not parent.done()
    if phase in ("ready", "returned"):
        gate.set_result(None)
        log("ctl", "gate_ready")
    if phase == "returned":
        await asyncio.sleep(0)            # helper runs and returns; its callbacks queued
        assert child.done() and not child.cancelled()
    pre = dict(G=gate.done(), C=child.done())
    calls = []
    for k, name in enumerate(order):
        if k and yields:
            for _ in range(yields):
                log("ctl", "yield")
                await asyncio.sleep(0)
        if name == "H":
            log("ctl", "issue", src="H", target="pause")
        ret = parent.cancel(tokens[name])
        st = tstate(parent)
        log("ctl", "cancel", src=name, ret=ret, state=st)
        calls.append((name, ret, st))
    if not gate.done():
        gate.set_result(None)
    res = await asyncio.gather(parent, return_exceptions=True)
    await asyncio.gather(child, return_exceptions=True)
    if waiter is not child:
        await asyncio.gather(waiter, return_exceptions=True)
    return dict(log=log, calls=tuple(calls), pre=pre,
                final=(tstate(parent), tstate(child)),
                parent_exc=type(res[0]).__name__ if isinstance(res[0], BaseException) else None)


def summarize(ep, order):
    recs = ep["log"].recs
    seq_of = lambda pred: [r[0] for r in recs if pred(r)]
    acts = [dict(r[3])["value"] for r in recs if r[2] == "action"]
    act_seq = seq_of(lambda r: r[2] == "action")
    receipts = [(dict(r[3])["token"], dict(r[3])["at"]) for r in recs if r[2] == "receipt"]
    before = [t for t, at in receipts if at == "before_action1"]
    h_issue = seq_of(lambda r: r[2] == "issue")
    i = int("H" in order)
    d = int(before == ["H"])
    h_before_a1 = bool(h_issue) and (not act_seq or h_issue[0] < act_seq[0])
    hist = "%d%d%s" % (i, d, "".join(str(a) for a in acts) + "-" * (2 - len(acts)))
    return dict(acts=tuple(acts), receipts=tuple(receipts), before=before[0] if before else "-",
                late=tuple(r for r in receipts if r[1] != "before_action1"),
                handler=len(ep["log"].find("handler")), hist=hist, i=i, d=d,
                h_before_a1=h_before_a1)


def author_base(ep, s):
    # Fields of the author's base record: ordered calls with return value and
    # (done, cancelled, cancelling) right after each call, both actions, final
    # states of decision and helper. No interleaving with actions, no yields.
    return (ep["calls"], s["acts"], ep["final"])


def s2(s):
    return s["acts"] == (s["i"], s["i"]) and s["d"] == s["i"]


ROUTES = ("direct", "shield")
HELPERS = (False, True)       # absorb?
PHASES = ("waiting", "ready", "returned")
ORDERS = ("HT", "TH")


def name(k):
    return "%s/%s/%s/%s/y%d" % (k[0], "abs" if k[1] else "prop", k[2], k[3], k[4])


def shared_log_check(rows, title, keep, show=()):
    sel = [(k, ep, s) for k, (ep, s) in rows.items() if keep(k)]
    print("\n== Shared-log check: %s (%d runs) ==" % (title, len(sel)))
    views = {
        "author base": lambda ep, s: author_base(ep, s),
        "base+E (handler before a1)": lambda ep, s: (author_base(ep, s), s["handler"]),
        "base+R (H token caught before a1)": lambda ep, s: (author_base(ep, s), s["before"] == "H"),
        "base+R+all receipts with slot": lambda ep, s: (author_base(ep, s), s["receipts"]),
        "seq log (issue/cancel/receipt/action interleaved)": lambda ep, s: tuple(
            (r[1], r[2], r[3]) for r in ep["log"].recs
            if r[2] in ("cancel", "issue", "action", "receipt", "handler", "late_handler")),
    }
    for vname, view in views.items():
        cells = defaultdict(list)
        for k, ep, s in sel:
            cells[view(ep, s)].append((k, s))
        msrc = [c for c in cells.values() if len({s["before"] for _, s in c}) > 1]
        ms2 = [c for c in cells.values() if len({s2(s) for _, s in c}) > 1]
        mtime = [c for c in cells.values() if len({s["h_before_a1"] for _, s in c}) > 1]
        print("  %-50s cells=%3d mixed: source-before-a1=%2d S2-label=%2d H-issued-before-a1=%2d"
              % (vname, len(cells), len(msrc), len(ms2), len(mtime)))
        if vname in show:
            for c in mtime:
                print("     timing-mixed:", [(name(k), "recv-before-a1=" + s["before"], s["hist"],
                                              "H issued before a1" if s["h_before_a1"] else "H issued AFTER a1")
                                             for k, s in c])


async def main():
    loop = asyncio.get_running_loop()
    if "--pytask" in sys.argv[1:]:
        # pure-Python Task implementation instead of the C one
        loop.set_task_factory(lambda lp, coro, **kw: asyncio.tasks._PyTask(coro, loop=lp, **kw))
    impl = type(asyncio.ensure_future(asyncio.sleep(0))).__module__
    await asyncio.sleep(0)
    print("python", sys.version.split()[0], "task impl", impl,
          "loop", type(loop).__name__)
    rows = {}
    for route, absorb, phase, order, y, cleanup, catch_all in itertools.product(
            ROUTES, HELPERS, PHASES, ORDERS, (0, 1, 2, 3), (True, False), (False, True)):
        ep = await episode(route, absorb, phase, order, y, cleanup, catch_all)
        rows[(route, absorb, phase, order, y, cleanup, catch_all)] = (ep, summarize(ep, order))
    # invariant checks
    for k, (ep, s) in rows.items():
        assert len(ep["calls"]) == 2 and ep["calls"][0][1] is True
        if k[4] <= 1:
            assert all(c[1] for c in ep["calls"]), k
        assert s["handler"] <= 1
    false2 = defaultdict(int)
    for k, (ep, s) in rows.items():
        false2[k[4]] += not ep["calls"][1][1]
    print("runs", len(rows), "; both cancel() calls returned True in every run with 0 or 1 yields;"
          " runs whose second call returned False, by yields:", dict(sorted(false2.items())))

    # 1. Busy two-call example (README "Two calls in the same order").
    print("\n== Busy two-call example, H then T, no yield, plan 00 (work twice), cleanup ==")
    for key in [("direct", False, "waiting", "HT", 0, True, False),
                ("direct", False, "ready", "HT", 0, True, False),
                ("direct", False, "returned", "HT", 0, True, False),
                ("shield", False, "returned", "HT", 0, True, False)]:
        ep, s = rows[key]
        print("%-6s %-8s helper=%s | calls=%s | before a1=%s handler=%d acts=%s"
              " late=%s | final decision=%s helper=%s | hist=%s"
              % (key[0], key[2], "absorb" if key[1] else "propagate", ep["calls"], s["before"],
                 s["handler"], s["acts"], s["late"] or "-", ep["final"][0], ep["final"][1],
                 s["hist"]))

    # 2. Grid table.
    for catch_all in (False, True):
        print("\n== Grid (cleanup on, decision policy %s): before-a1 source / late receipts / acts ==" %
              ("catch-all" if catch_all else "wait-only"))
        for key, (ep, s) in rows.items():
            if not key[5] or key[6] != catch_all:
                continue
            print("%-26s | before_a1=%s late=%-28s acts=%-7s rets=%-13s H_issued_before_a1=%-5s"
                  " | parent=%s child=%s | hist=%s"
                  % (name(key), s["before"], str(s["late"] or "-"), str(s["acts"]),
                     str([c[1] for c in ep["calls"]]), s["h_before_a1"],
                     ep["final"][0], ep["final"][1], s["hist"]))

    # 3. Count table (author's layout), wait-only, cleanup on.
    for catch_all in (False, True):
        print("\n== Counts (cleanup on, %s): (source before a1, actions taken) ==" %
              ("catch-all" if catch_all else "wait-only"))
        cnt = defaultdict(lambda: defaultdict(int))
        for key, (ep, s) in rows.items():
            if key[5] and key[6] == catch_all:
                cnt[(key[3], key[4])][(s["before"], len(s["acts"]))] += 1
        for k in sorted(cnt):
            print("  order=%s yields=%d" % k, dict(sorted(cnt[k].items())))

    # 4. Shared-log checks. The observer does not see yields or routes.
    for catch_all in (False, True):
        pol = "catch-all" if catch_all else "wait-only"
        for cleanup in (True, False):
            shared_log_check(rows, "%s, cleanup=%s, yields 0 only" % (pol, cleanup),
                             lambda k: k[4] == 0 and k[5] == cleanup and k[6] == catch_all)
            shared_log_check(rows, "%s, cleanup=%s, yields 0 and 1" % (pol, cleanup),
                             lambda k: k[4] <= 1 and k[5] == cleanup and k[6] == catch_all,
                             show=("author base", "base+R (H token caught before a1)") if cleanup else ())
            shared_log_check(rows, "%s, cleanup=%s, yields 0..3" % (pol, cleanup),
                             lambda k: k[5] == cleanup and k[6] == catch_all)

    # 5. Full traces of key runs.
    for key in [("direct", False, "ready", "HT", 0, True, False),
                ("direct", False, "ready", "HT", 1, True, False),
                ("shield", False, "returned", "HT", 1, True, False),
                ("shield", False, "returned", "TH", 0, True, True),
                ("shield", False, "returned", "TH", 1, True, True)]:
        ep, s = rows[key]
        print("\n-- trace", name(key), "cleanup" if key[5] else "", "catch-all" if key[6] else "wait-only")
        for r in ep["log"].recs:
            print("  %3d %-8s %-13s %s" % (r[0], r[1], r[2], ", ".join("%s=%s" % kv for kv in r[3])))
        print("  calls", ep["calls"], "final", ep["final"], "parent_exc", ep["parent_exc"])


if __name__ == "__main__":
    asyncio.run(main())
