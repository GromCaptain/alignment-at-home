"""R010 r1. Exact checks for eight fictional records. Apache-2.0."""

from collections import Counter, defaultdict
from contextlib import closing, contextmanager
from itertools import combinations
from pathlib import Path
import sqlite3
import tempfile

V = frozenset(range(8))


def pairs(s):
    return frozenset(map(frozenset, combinations(s, 2)))


PAIRS = pairs(V)
BLOCKS = [frozenset(b) for b in combinations(sorted(V), 4)]
EDGES = {b: pairs(b) for b in BLOCKS}
DUOS = [frozenset((i, i + 1)) for i in range(0, 8, 2)]
SIX = [x | y for x, y in combinations(DUOS, 2)]
TEN = [frozenset(map(int, row)) for row in
       "0123 0146 0157 0245 0367 1267 1345 2347 2356 4567".split()]
TWELVE = [b for b in SIX for _ in range(2)]


@contextmanager
def oracle(withdrawn):
    # Each world uses the same public epoch. The second connection pins
    # a snapshot from before the withdrawals.
    with tempfile.TemporaryDirectory() as td:
        path = Path(td) / "authority.db"
        with (closing(sqlite3.connect(path, autocommit=True)) as live,
              closing(sqlite3.connect(path, autocommit=True)) as old):
            assert live.execute("pragma journal_mode=wal").fetchall() == [("wal",)]
            live.executescript("""
                create table display(i);
                insert into display values (1),(2),(3);
                create table withdrawals(epoch, id, primary key(epoch, id));
                create table frozen(epoch primary key);
            """)
            cursor = old.execute("select i from display order by i")
            assert cursor.fetchone() == (1,)
            live.execute("begin immediate")
            live.executemany("insert into withdrawals values(1,?)",
                             [(i,) for i in withdrawn])
            live.execute("insert into frozen values(1)")
            live.execute("commit")

            def ask(proposed, stale):
                db = old if stale else live
                [(answer,)] = db.execute("""
                    select case when exists(select 1 from frozen where epoch=1)
                    then not exists(select 1 from withdrawals where epoch=1
                                    and id in (?,?,?,?)) end
                """, sorted(proposed)).fetchall()
                return None if answer is None else bool(answer)

            yield ask
            cursor.close()


def check(plan, loss, adapt=False, disclose=False):
    # A block is withheld. A yes approves its complement.
    limit = len(plan) + int(adapt)
    groups = defaultdict(set)
    for withdrawn in PAIRS:
        with oracle(withdrawn) as ask:
            for missing in range(-1, limit if loss else 0):
                log, chosen, i = [], None, 0
                for t in range(limit):
                    block = plan[i]
                    reply = ask(V - block, t == missing)
                    assert reply == (None if t == missing else withdrawn <= block)
                    log.append((block, reply))
                    if reply and chosen is None:
                        chosen = block
                        if not disclose:
                            break
                    if reply is not None or not adapt:
                        i += 1
                assert chosen is not None and not (withdrawn & (V - chosen))
                groups[tuple(log), chosen].add(withdrawn)

    forced = Counter()
    for (_, chosen), possible in groups.items():
        # Count transcripts, not their probabilities.
        forced["withdrawn"] += bool(frozenset.intersection(*possible))
        forced["eligible"] += frozenset.union(*possible) != chosen
    return (max(len(log) for log, _ in groups), len(groups),
            forced["withdrawn"], forced["eligible"])


def completions(needed, double, left, options):
    """Cover every needed pair once more and each pair in double twice more."""
    if not needed:
        yield ()
        return
    demand = len(needed) + len(double)

    def gain(b):
        return len(EDGES[b] & needed)

    # Every remaining slot can contribute at most six incidences.
    options = [b for b in options if gain(b) + 6 * (left - 1) >= demand]
    if not options or max(map(gain, options)) * left < demand:
        return
    p = min(needed, key=lambda e: sum(e <= b for b in options) - (e in double))
    for b in [b for b in options if p <= b]:
        for rest in completions((needed - EDGES[b]) | double,
                                double - EDGES[b], left - 1, options):
            yield (b,) + rest
        # Later branches cannot use this choice for p. Repeats were allowed above.
        options.remove(b)


def orderable(blocks):
    # Peel off a possible last distinct block. It needs two disjoint new edges.
    if not blocks:
        return True
    for b in blocks:
        rest = blocks - {b}
        new = EDGES[b].difference(*(EDGES[c] for c in rest))
        if any(not x & y for x, y in combinations(new, 2)) and orderable(rest):
            return True
    return False


def verify():
    if not __debug__:
        raise SystemExit("Enable assertions")
    for title, plan, loss, adapt, disclose, budget, private in (
        ("fixed", SIX, False, False, False, 6, True),
        ("adaptive", SIX, True, True, False, 7, True),
        ("short", TEN, True, False, False, 10, False),
        ("fixed", TWELVE, True, False, False, 12, True),
        ("full log", SIX, False, False, True, 6, False),
    ):
        result = check(plan, loss, adapt, disclose)
        print(title, *result)
        assert result[0] == budget and (result[2:] == (0, 0)) == private

    for k in range(4):
        a = frozenset(range(4))
        b = frozenset(range(k)) | frozenset(range(4, 8 - k))
        missing = PAIRS - EDGES[a] - EDGES[b]
        candidates = set()
        for seq in completions(missing, missing, 7, BLOCKS):
            assert len(seq) == 7
            assert all(sum(p <= c for c in seq) >= 2 for p in missing)
            candidates.add(tuple(sorted(BLOCKS.index(c) for c in seq)))
            assert not orderable(set(seq) | {a, b})
        print("overlap", k, len(candidates))
        assert len(candidates) == (0, 0, 7, 0)[k]


if __name__ == "__main__":
    verify()
