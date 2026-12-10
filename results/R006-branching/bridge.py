"""Compare committed fixture steps with the published grammar. Python 3.11+.
SPDX-License-Identifier: Apache-2.0
"""
from pathlib import Path
from random import Random
import runpy

here = Path(__file__).parent
db = runpy.run_path(str(here / "transfer.py"))
model = runpy.run_path(str(here / "branching.py"))
act, audit = db["act"], db["audit"]


def rules():
    closed = []
    for k in range(1, 5):
        x = str(k)
        closed.extend([(x, 0, [x]), (x, 0, []), (x, 1, [str(k-1)] if k > 1 else [])])
        if k > 1:
            closed.append((x, 0, [str(k//2), str(k-k//2)]))
    opened = [(x, ys) for x, _, ys in closed] + [("R", ["4"])]
    return opened, closed


OPEN, CLOSED = rules()


def maximum(stock, immediate):
    args = (stock, [] if immediate else OPEN, CLOSED)
    cert = model["solve"](*args)
    model["verify"](cert, *args)
    return cert["value"]


def project(root):
    stopped, count, live = audit(root)
    launched = db["rows"](root, 0, "gate")[0][1]
    stock = sorted(str(k) for _, k, _ in live) if launched else ["R"]
    return stopped, count, stock


def matches(old, new):
    stopped, n, xs = old
    now, m, ys = new
    if now != stopped:
        return bool(now and n == m and xs == ys)
    if n == m and xs == ys:
        return True
    candidates = CLOSED if stopped else [(u, 0, vs) for u, vs in OPEN]
    if m < n:
        return False
    for u, w, children in candidates:
        if u in xs and w == (m-n if stopped else 0):
            other = xs.copy()
            other.remove(u)
            if sorted(other+children) == ys:
                return True
    return False


def checked(root, *args):
    old = project(root)
    reply = act(root, *args)
    new = project(root)
    assert matches(old, new), (old, args, new)
    return reply


def exercises(root):
    db["setup"](root)
    for args, reply, _ in db["PLAN"]:
        assert checked(root, *args) == reply
    assert maximum(["R"], False) == 4 and maximum(["R"], True) == 0
    assert maximum(project(root)[2], True) == 3
    # Deliberately model the extra live offer that a timeout would leave.
    assert not matches((1, 0, ["4"]), (1, 0, ["4", "4"]))
    assert not matches((1, 4, []), (1, 5, []))


def sample(root, seed):
    rng = Random(seed)
    db["setup"](root)
    history = []
    stop_at = rng.randrange(13)
    for i in range(13):
        if i == stop_at:
            checked(root, "stop")
        if not i:
            checked(root, "launch")
        _, _, live = audit(root)
        if not live:
            break
        key, k, state = rng.choice(live)
        dest = rng.randrange(1, 4)
        if state == "seal":
            cmd = ("redirect", key, dest)
        elif state == "transit":
            cmd = (rng.choice(["deliver", "deliver", "seal"]), key)
        else:
            cmds = [("seal", key), ("drop", key), ("append", key, dest), ("pass", key, dest)]
            if k > 1:
                cmds.append(("split", key, dest, rng.randrange(1, 4)))
            cmd = rng.choice(cmds)
        checked(root, *cmd)
        history.append(cmd)
        checked(root, *rng.choice(history))
    checked(root, "stop")
    _, prior, stock = project(root)
    remaining = maximum(stock, True)
    assert db["finish"](root) - prior == remaining
    return len(history)


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O")
    db["trial"](exercises)
    n = sum(db["trial"](sample, i) for i in range(32))
    print("scripted steps", len(db["PLAN"]), "seeded episodes", 32,
          "sampled grant actions each followed by a replay", n)
