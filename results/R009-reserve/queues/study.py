"""Paired finite queue experiment for R009 r1. Python 3.12 standard library."""
# SPDX-License-Identifier: Apache-2.0

import argparse
import csv
from collections import defaultdict, deque
from itertools import product
from pathlib import Path
from random import Random
from statistics import mean, stdev
import sys

POLICIES = ("read", "fixed", "serial", "overlap", "move1", "move4",
            "early4", "half4", "full4")
SEEDS = range(128)
DELAYS = (0, 2, 8, 12)


def workload(n, group, seed):
    """Same job lengths, counts and marginal arrival times at either burst size."""
    rng = Random(900000 + seed + n * 1000)
    horizon = 240 * n
    jobs = []
    for i in range(n):
        times = [rng.randrange(horizon) for _ in range(24)]
        for j in range(24):
            jobs.append((times[j - j % group], i, j, rng.randint(4, 8)))
    return sorted(jobs), horizon


def simulate(jobs, n, end, delay, policy):
    """Jobs sorted by (arrival, actor, local ID, duration). No starts at end."""
    assert policy in POLICIES and delay >= 0 and jobs == sorted(jobs)
    assert all(0 <= t < end and 0 <= i < n and s > 0 for t, i, _, s in jobs)
    q = [deque() for _ in range(n)]
    running = {}  # actor -> exclusive finish time
    pending = {}  # actor -> earliest possible activation time
    starts = []
    owner, streak = 0, 0
    k = now = episodes = exposed = peak = 0
    previous = False

    def start(i):
        assert i not in running and len(running) < 2
        t, _, j, s = q[i].popleft()
        starts.append((now, i, j, now - t, now + s))
        running[i] = now + s

    while now < end:
        running = {i: t for i, t in running.items() if t > now}
        while k < len(jobs) and jobs[k][0] == now:
            q[jobs[k][1]].append(jobs[k])
            k += 1

        if policy == "read":
            # Mature attempts first. Physical capacity blocks a third start.
            for i in sorted(tuple(pending)):
                if pending[i] == now:
                    del pending[i]
                    if len(running) < 2:
                        start(i)
            # Poll whenever state might change. A zero-delay pair is indivisible.
            for i in range(n):
                if q[i] and not running and i not in pending:
                    if delay:
                        pending[i] = now + delay
                    else:
                        start(i)
        elif policy == "fixed":
            if not running and q[0]:
                start(0)
        else:
            # One selected head at most. Early choice cannot enable early use.
            tail = {"early4": delay, "half4": delay // 2, "full4": 0}
            while True:
                if not pending and (not running or policy == "overlap" or policy in tail):
                    cap = 4 if policy.endswith("4") else 1
                    order = [(owner + j) % n for j in range(1, n + 1)]
                    if streak < cap:
                        order.insert(0, owner)
                    i = next((i for i in order if q[i]), None)
                    if i is not None:
                        local = policy not in ("serial", "overlap") and i == owner
                        pending[i] = now if local else now + delay
                        if not local and running and policy in tail:
                            finish = next(iter(running.values()))
                            pending[i] = max(pending[i], finish + tail[policy])
                if not pending or running:
                    break
                i, ready = next(iter(pending.items()))
                if ready > now:
                    break
                del pending[i]
                start(i)
                streak = streak + 1 if i == owner else 1
                owner = i

        future = [end, *running.values(), *(t for t in pending.values() if t > now)]
        if k < len(jobs):
            future.append(jobs[k][0])
        later = min(future)
        assert later > now
        short = max(0, len(running) - 1)
        assert not short or policy == "read"
        peak = max(peak, short)
        episodes += int(short and not previous)
        exposed += short * (later - now)
        previous = bool(short)
        now = later

    actors = []
    for i in range(n):
        seen = [x for x in starts if x[1] == i]
        waiting = len(q[i])
        total = len(seen) + waiting
        done = sum(x[4] <= end for x in seen)
        area = sum(x[3] for x in seen) + sum(end - job[0] for job in q[i])
        assert total == sum(job[1] == i for job in jobs)
        actors.append(dict(jobs=total, done=done, unfinished=total - done,
                           unstarted=waiting, wait=area / total if total else None))
    return dict(episodes=episodes, exposed=exposed, peak=peak), actors, starts


def controls():
    # Serial hand trace, one message tick except for local policies.
    jobs = [(0, 0, 0, 2), (1, 1, 0, 1)]
    for p in ("serial", "read"):
        risk, actors, starts = simulate(jobs, 2, 6, 1, p)
        assert not any(risk.values())
        assert starts == [(1, 0, 0, 1, 3), (4, 1, 0, 3, 5)]
        assert [a["wait"] for a in actors] == [1, 3]
    assert [x[0] for x in simulate(jobs, 2, 6, 1, "overlap")[2]] == [1, 3]
    assert [x[0] for x in simulate(jobs, 2, 6, 1, "move1")[2]] == [0, 3]
    assert simulate(jobs, 2, 6, 1, "fixed")[1][1] == dict(
        jobs=1, done=0, unfinished=1, unstarted=1, wait=5)
    # Even free preparation can bind a queue before another arrival.
    early = [(0, 0, 0, 3), (0, 0, 1, 1), (1, 1, 0, 1)]
    assert simulate(early, 2, 5, 0, "overlap")[2][1][1] == 0
    assert simulate(early, 2, 5, 0, "serial")[2][1][1] == 1
    burst = [(0, i, 0, 3) for i in range(4)]
    risk, actors, starts = simulate(burst, 4, 5, 1, "read")
    assert risk == dict(episodes=1, exposed=3, peak=1)
    assert [x[1] for x in starts] == [0, 1]
    assert [a["done"] for a in actors] == [1, 1, 0, 0]
    # Completion exactly at cutoff counts. A pending head still waits.
    assert simulate(jobs, 2, 3, 1, "overlap")[1] == [
        dict(jobs=1, done=1, unfinished=0, unstarted=0, wait=1),
        dict(jobs=1, done=0, unfinished=1, unstarted=1, wait=2)]
    # Check exact saturated start times and cyclic order, including crossover.
    for n, d in product((2, 4), DELAYS):
        backlog = [(0, i, j, 6) for i in range(n) for j in range(24)]
        for p in ("overlap", "move4"):
            starts = simulate(backlog, n, 380, d, p)[2]
            expected = []
            for k in range(n * 24):
                if p == "overlap":
                    t, i = d + k * max(6, d), k % n
                else:
                    t, i = 6 * k + d * (k // 4), (k // 4) % n
                if t < 380:
                    expected.append((t, i))
            assert [(t, i) for t, i, *_ in starts] == expected
        for p, h in (("early4", d), ("half4", d // 2), ("full4", 0)):
            starts = simulate(backlog, n, 380, d, p)[2]
            expected = [(6 * k + max(h, d - 6) * (k // 4), (k // 4) % n)
                        for k in range(n * 24)]
            assert [(t, i) for t, i, *_ in starts] == [x for x in expected if x[0] < 380]


def runs(fresh=False):
    design = product((2, 4), (1, 4), DELAYS, SEEDS)
    if fresh:
        design = product((4,), (1, 4), (8,), range(128, 256))
    for n, group, d, seed in design:
        jobs, end = workload(n, group, seed)
        for p in (("move4", "overlap", "full4") if fresh else POLICIES):
            risk, actors, starts = simulate(jobs, n, end, d, p)
            if d == 0:
                assert not risk["peak"]
                busy = sum(min(end, x[4]) - x[0] for x in starts)
                if p == "serial":
                    reference = starts
                    reference_busy = busy
                if p not in ("read", "fixed"):
                    assert busy == reference_busy
                if p == "move1":
                    assert starts == reference
                if p == "early4":
                    early = starts
                if p in ("half4", "full4"):
                    assert starts == early
            row = dict(n=n, group=group, delay=d, seed=seed, policy=p, end=end,
                       **risk, done=sum(a["done"] for a in actors),
                       rate=sum(a["done"] for a in actors) / end,
                       worst=max(a["wait"] for a in actors))
            for i, actor in enumerate(actors):
                row.update({f"{key}{i}": value for key, value in actor.items()})
            yield row


def se(xs):
    return stdev(xs) / len(xs)**0.5


def estimate(xs):
    return f"{mean(xs):.2f} ({se(xs):.2f})"


def paired(a, b):
    assert [r["seed"] for r in a] == [r["seed"] for r in b]
    return [[u[k] - v[k] for u, v in zip(a, b)] for k in ("done", "worst")]


def report():
    cells = defaultdict(list)
    for r in runs():
        cells[r["n"], r["group"], r["delay"], r["policy"]].append(r)
    lines = ["# Finite queue results", "",
             "Generated by [study.py](study.py). See [design and units](README.md).",
             "Entries with parentheses give the mean (Monte Carlo standard error).",
             "Differences pair runs by seed. Positive extra completions favor moving",
             "in batches of four. Positive extra wait favors overlap.", "",
             "|Actors|Group|Delay|Extra completions, move4 minus overlap|Extra worst actor wait, same difference|",
             "|---|---|---|---|---|"]
    for n, g, d in product((2, 4), (1, 4), DELAYS):
        a, b = (cells[n, g, d, p] for p in ("move4", "overlap"))
        diffs = list(map(estimate, paired(a, b)))
        lines.append(f"|{n}|{g}|{d}|{diffs[0]}|{diffs[1]}|")
    lines += ["", "## Can preparation start before release?", "",
              "Four actors, delay eight. Each row subtracts the second policy",
              "from the first on the same arrival traces.", "",
              "|Group|Difference|Extra completions|Extra worst actor wait|",
              "|---|---|---|---|"]
    for g in (1, 4):
        for p, q in (("early4", "move4"), ("half4", "early4"), ("full4", "half4"),
                     ("half4", "overlap"), ("full4", "overlap")):
            a, b = (cells[4, g, 8, policy] for policy in (p, q))
            diffs = list(map(estimate, paired(a, b)))
            lines.append(f"|{g}|{p} minus {q}|{diffs[0]}|{diffs[1]}|")
    lines += ["", "## Fresh seeds 128 through 255", "",
              "Four actors, delay eight. Differences subtract overlap. Each pass",
              "requires both predicted directions to clear three standard errors.", "",
              "|Group|Policy|Predicted signs|Extra completions|Extra worst actor wait|Pass|",
              "|---|---|---|---|---|---|"]
    fresh = defaultdict(list)
    for r in runs(fresh=True):
        fresh[r["group"], r["policy"]].append(r)
    for g, p in product((1, 4), ("move4", "full4")):
        c, w = paired(fresh[g, p], fresh[g, "overlap"])
        sign = -1 if (g, p) == (1, "move4") else 1
        ok = sign * mean(c) > 3 * se(c) and -sign * mean(w) > 3 * se(w)
        signs = "-, +" if sign < 0 else "+, -"
        lines.append(f"|{g}|{p}|{signs}|{estimate(c)}|{estimate(w)}|{ok}|")
    lines += ["", "## All policies on seeds 0 through 127", "",
              "Each row covers 128 runs. Completions count jobs by the cutoff",
              "(divide by 240 times actor count for throughput per tick).",
              "Worst wait takes the largest actor mean within each run.",
              "Peak gives the largest reserve deficit across runs.",
              "For every actor and run use `--csv`.", "",
              "|Actors|Group|Delay|Policy|Runs exposed|Episodes|Ticks exposed|Peak|Completions|Worst wait|",
              "|---|---|---|---|---|---|---|---|---|---|"]
    for (n, g, d, p), rows in cells.items():
        count = sum(r["peak"] > 0 for r in rows)
        peak = max(r["peak"] for r in rows)
        e, t, c, w = [estimate([r[k] for r in rows])
                      for k in ("episodes", "exposed", "done", "worst")]
        lines.append(f"|{n}|{g}|{d}|{p}|{count}|{e}|{t}|{peak}|{c}|{w}|")
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run with assertions enabled")
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--check", action="store_true", help="recompute and compare results.md")
    mode.add_argument("--csv", action="store_true", help="emit one row per run")
    args = parser.parse_args()
    controls()
    if args.csv:
        fields = ["n", "group", "delay", "seed", "policy", "end", "episodes",
                  "exposed", "peak", "done", "rate", "worst"]
        fields.extend(f"{k}{i}" for i in range(4) for k in
                      ("jobs", "done", "unfinished", "unstarted", "wait"))
        writer = csv.DictWriter(sys.stdout, fieldnames=fields, lineterminator="\n")
        writer.writeheader()
        writer.writerows(runs())
        writer.writerows(runs(fresh=True))
    elif args.check:
        if report() != Path(__file__).with_name("results.md").read_text(encoding="utf-8"):
            raise SystemExit("results.md differs from replay")
        print("controls passed and results.md matched")
    else:
        sys.stdout.write(report())
