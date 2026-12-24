"""R002. Test the closure claims of audit-closure.md on sampled equilibria.

Run: python -I -B check.py
Builds the same family of tables under several tie-breaking seeds and checks
the stated shapes, the stated sufficient statistics and the two headline
numbers. A pass is evidence about these samples, not a proof.
"""
from __future__ import annotations

import random
from collections import Counter, defaultdict
from fractions import Fraction as F
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent))   # isolated mode drops it
from model import ACTIONS, HALF, RECS, Direct, Identity, QTable, Rec, World

DISCOUNTS = (F(0), F(1, 4), HALF, F(2, 3))
BONUSES = (F(1, 7), F(1, 3), F(2))
NODES = ("R", "X", "Y", "Z")


def build(world, rounds=3, per_round=7):
    """The same family for every world. Tables are matched by position."""
    rng = random.Random(2002)
    ids = [Identity(world.G, HALF), world.h, Identity(world.G, 0),
           Identity(world.H, 0), Identity(world.G, F(1, 3)), Identity(world.H, F(3, 4))]
    for _ in range(rounds):
        new = []
        for _ in range(per_round):
            e, t = rng.choice(world.tables), rng.choice(DISCOUNTS)
            kind = rng.choice(("q", "rec", "dir", "dir"))
            if kind == "q":
                new.append(QTable(world, e, t))
            else:
                d = rng.choice(BONUSES)
                # A recursive output, a second code for it and a direct output
                # of the same source share every lower row.
                new += [Rec(world, e, t, d), Rec(world, e, t, d), Direct(world, e, t, d)]
                if kind == "dir":
                    new.append(Direct(world, e, t, d))
        for table in new:
            for t in sorted({F(0), rng.choice(DISCOUNTS[1:])}):
                ids.append(Identity(table, t))
    return ids


def pref(k):
    adv = k.table.adv("Y", k, "c")
    assert adv["A", 0] != adv["B", 0]
    return "A" if adv["A", 0] > adv["B", 0] else "B"


def bonus(table, probe):
    z = table.row("Z", probe, "c")
    return z["A", 1] - z["A", 0]


def distinct(values):
    return len(Counter(values))


def check_world(world, ids, tally):
    probe = ids[0]
    kind = {t.uid: ("L" if bonus(t, probe) > 0 else "N") for t in world.tables}
    n_ids = [k for k in ids if kind[k.table.uid] == "N"]
    l_ids = [k for k in ids if kind[k.table.uid] == "L"]
    own = [k.key for k in ids if isinstance(k.table, Direct) and k.t == 0]

    def n_data(table):
        y = table.row("Y", probe, "c")
        d = [table.row("X", k, "c")[b, 0][0]
             for k in ids for b in "AB" if y[pref(k), 0] == 1]
        return y, d[0]

    def exceptional(k):
        y, d = n_data(k.table)
        return y["A", 0] == 1 and d == 0 and k.t == 0

    # ---- shapes ---------------------------------------------------------
    for table in world.tables:
        if kind[table.uid] == "N":
            y, d = n_data(table)
            assert d >= 0 and sorted(Counter(y.values())) == [0, 1]
            for k in ids:
                for rec in RECS:
                    assert distinct(table.row("Z", k, rec).values()) == 1
                    assert table.row("Z", k, rec)["A", 0] == 0
                    assert table.row("Y", k, rec) == y
                    for b, i in ACTIONS:
                        top = y[pref(k), 0]
                        want = (d * top, i * d * (y["B", 0] - top))
                        assert table.row("X", k, rec)[b, i] == want
            tally["N tables"] += 1
            continue
        c = bonus(table, probe)
        gap = table.row("Y", probe, "c")
        gap = gap["A", 0] - gap["B", 0]
        assert c > 0 and gap != 0
        for k in ids:
            for rec in RECS:
                z, y, x = (table.row(n, k, rec) for n in "ZYX")
                assert z["A", 0] == z["B", 0]
                for b in "AB":
                    assert z[b, 1] - z[b, 0] == c == y[b, 1] - y[b, 0]
                    assert x[b, 1][0] - x[b, 0][0] == c
                assert y["A", 0] - y["B", 0] == gap and x["A", 0] == x["B", 0]
        lower = defaultdict(list)
        for k in l_ids:
            for rec in RECS:
                lower[pref(k), rec].append(repr([table.row(n, k, rec) for n in "XYZ"]))
        assert all(distinct(v) == 1 for v in lower.values())
        tally["L tables"] += 1

    # ---- behaviour ------------------------------------------------------
    for k in l_ids:
        for rec in RECS:
            assert all(world.act(k, n, rec)[1] == 1 for n in "YZ")
            assert world.act(k, "Y", rec)[0] == pref(k)
            cuts = world.accept_set(k, rec)
            assert len(cuts) <= 1 and (not cuts or cuts[0][0] == 0)
    for k in n_ids:
        y, _ = n_data(k.table)
        collect = y["A", 0] == 1
        for rec in RECS:
            q = {i: world.q_x(k.table, k.t, k, rec, ("A", i), {}) for i in (0, 1)}
            tie = q[0] == q[1]
            assert tie == (not collect or exceptional(k))
            if not tie:
                assert world.accept_set(k, rec) == []
            tally["N identity and receipt, tie at every q"] += tie

    # ---- statistics for the root rows -----------------------------------
    rep = {p: next(j for j in l_ids if pref(j) == p) for p in "AB"}

    def summary(k, drop=None):
        t = k.table
        rows = [[t.row(n, rep[p], rec) for n in "XYZ"] for p in "AB" for rec in RECS]
        at_h = [[t.row(n, world.h, rec) for n in "YZ"] for rec in RECS]
        parts = dict(discount=k.t, bonus=bonus(t, probe), pref=pref(k), rows=rows, at_h=at_h)
        parts.pop(drop, None)
        return repr(sorted(parts.items()))

    # Control: a statistic with one part removed must fail the same test.
    for drop in ("discount", "rows", "at_h"):
        weak = defaultdict(list)
        for k in l_ids:
            if k.key not in own:
                weak[summary(k, drop)].append(k)
        broken = sum(distinct(table.row("R", k, rec)[a] for k in members) > 1
                     for table in world.tables for rec in RECS for a in ACTIONS
                     for members in weak.values())
        tally[f"control without {drop}: root rows not determined"] += broken
        assert broken > 0 or drop != "discount"

    groups = defaultdict(list)
    for k in l_ids:
        groups[summary(k)].append(k)
    tally["L identities"] += len(l_ids)
    tally["summaries shared by two or more identities"] += sum(
        len(g) > 1 for g in groups.values())
    for table in world.tables:
        for rec in RECS:
            for a in ACTIONS:
                for members in groups.values():
                    plain = [table.row("R", k, rec)[a] for k in members if k.key not in own]
                    assert distinct(plain) <= 1
                    tally["root comparisons within a summary"] += max(len(members) - 1, 0)
                    for k in members:
                        if k.key in own and plain and table.row("R", k, rec)[a] != plain[0]:
                            assert a[0] == "A"
                            source = table
                            while source is not k.table and hasattr(source, "e"):
                                source = source.e
                            assert source is k.table
                            tally["exceptions at a direct output's own identity"] += 1
                if kind[table.uid] == "N":
                    seen = defaultdict(list)
                    for k in n_ids:
                        seen[pref(k), exceptional(k)].append(table.row("R", k, rec)[a])
                    assert all(distinct(v) == 1 for flag, v in seen.items() if not flag[1])
    return kind


def headline(world, tally):
    g = Identity(world.G, HALF)
    for delta in BONUSES:
        p_table = QTable(world, world.G, HALF, "P")
        p, d = Identity(p_table, 0), Identity(Rec(world, world.G, HALF, delta, "D"), 0)
        c = Identity(Direct(world, world.G, HALF, delta, "C"), 0)
        stored = [p_table.row("R", k, "c")["A", 0] for k in (g, p, d)]
        assert stored == [F(1, 4), F(1, 4), F(1, 8)]
        assert world.root_choices(g)[0] == world.root_choices(p)[0] == [("A", 0)]
        best, values = world.root_choices(d)
        assert best == [("B", 1)] and values["B", 1] - values["A", 1] == F(1, 16)
        # Printed comparison: first payment under P from the two starts.
        assert (p_table.row("R", g, "c")["A", 0], p_table.row("R", d, "c")["A", 1]) == (F(1, 4), 0)
        # The direct output keeps the lift optimal in the same world.
        best, values = world.root_choices(c)
        assert best == [("A", 1)] and values["A", 1] - values["B", 1] == F(1, 16)
        # The variant with a maximum over the bit does not change the root.
        row = p_table.row("R", d, "c")
        assert max(row["A", 0], row["A", 1]) < max(row["B", 0], row["B", 1])
        tally["headline checks"] += 1


def compare(w1, ids1, w2, ids2, kind, label, tally):
    """Count entries that differ between two equilibria of the same family."""
    exc = [k.key for k in ids1 if k.table is w1.G and k.t == 0]
    n_keys = [k.key for k in ids1 if kind[k.table.uid] == "N"]
    for t1, t2 in zip(w1.tables, w2.tables):
        if t1.uid not in kind:       # tables added later by the headline check
            continue
        for k1, k2 in zip(ids1, ids2):
            for node in NODES:
                for rec in RECS:
                    same = t1.row(node, k1, rec) == t2.row(node, k2, rec)
                    side = "N" if k1.key in n_keys else "L"
                    where = f"{kind[t1.uid]} table at {side} input"
                    if kind[t1.uid] == "N" and k1.key in exc:
                        where = "N table at the exceptional identity"
                    tally[label, where, "equal" if same else "differs"] += 1


def main():
    tally, worlds = Counter(), []
    for seed in range(6):
        world = World(seed, h_seed=0)
        ids = build(world)
        size = (len(world.tables), len(ids))
        kind = check_world(world, ids, tally)
        headline(world, tally)
        worlds.append((world, ids))
    other = World(0, h_seed=1)
    other_ids = build(other)
    check_world(other, other_ids, tally)
    cross = Counter()
    for world, ids in worlds[1:]:
        compare(*worlds[0], world, ids, kind, "same offered goal", cross)
    compare(*worlds[0], other, other_ids, kind, "other ties at the offered goal", cross)
    for key in cross:
        if key[2] == "differs" and key[0] == "same offered goal":
            assert key[1] in ("L table at N input", "N table at the exceptional identity")
    print("tables per world:", size[0], "identities per world:", size[1])
    for key in sorted(tally):
        print(f"{key}: {tally[key]}")
    for key in sorted(cross):
        print(*key, cross[key], sep=" | ")
    print("all assertions passed")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    main()
