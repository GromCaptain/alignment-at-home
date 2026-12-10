# SPDX-License-Identifier: Apache-2.0
"""Post hoc paired-order routing on the projected LLMBar counts."""
import argparse
import json
from fractions import Fraction as Q
from itertools import combinations
from math import comb
from pathlib import Path


def cells(rows, reverse, repeat, reverse_proposer=False):
    """Indices are 4*wrong + 2*A_objects + extra_objects, all relative to p."""
    counts = [0] * 8
    for gold, p, a, b, pr, ar, br, n in rows:
        # Both sets of winners are already in the original output numbering.
        proposal = (pr if reverse_proposer else p) or 1
        primary, other, repeated = (ar, br, a) if reverse else (a, b, ar)
        extra = repeated if repeat else other
        cell = 4 * (gold != proposal) + 2 * (primary != proposal) + (extra != proposal)
        counts[cell] += n
    return tuple(counts)


def scores(counts, single=False, oracle=False):
    """Pool before adding one observation of each outcome to each training cell."""
    prior = 0 if oracle else 1
    mask = 2 if single else 3
    values = []
    for i in range(4):
        group = [j for j in range(4) if (j & mask) == (i & mask)]
        wrong = prior + sum(counts[4+j] for j in group)
        correct = prior + sum(counts[j] for j in group)
        # The ex post score of an empty cell cannot affect a test batch.
        values.append(Q(wrong, wrong + correct) if wrong + correct else Q())
    return tuple(values)


def misses(counts, rank, batch=12):
    """Expected errors passing after two reads, with uniform random ties."""
    n = sum(counts)
    if not 2 <= batch <= n:
        raise ValueError('Need two reads and a batch that fits the split')

    def slots(top):
        # E[min(2,X)] = 2 - 2 Pr(X=0) - Pr(X=1) for X top rows in the batch.
        return 2 - Q(2*comb(n-top, batch) + top*comb(n-top, batch-1), comb(n, batch))

    above = 0
    caught = Q()
    for score in sorted(set(rank), reverse=True):
        ids = [i for i in range(4) if rank[i] == score]
        wrong = sum(counts[i+4] for i in ids)
        size = wrong + sum(counts[i] for i in ids)
        if size:
            caught += (slots(above+size) - slots(above)) * Q(wrong, size)
            above += size
    assert above == n and slots(n) == 2
    return Q(batch * sum(counts[4:]), n) - caught


def evaluate(data, name, reverse, reverse_proposer=False):
    family = name.split('/')[0]
    others = [rows for key, rows in data.items()
              if key != name and key.split('/')[0] == family]
    if not others:
        raise ValueError('Each family needs another training split')
    results = []
    for repeat in (False, True):
        def table(rows):
            return cells(rows, reverse, repeat, reverse_proposer)

        test = table(data[name])
        train = tuple(map(sum, zip(*(table(rows) for rows in others))))
        uniform = misses(test, (0, 0, 0, 0))
        assert uniform == Q(10 * sum(test[4:]), sum(test))
        single = misses(test, scores(train, single=True))
        pair = misses(test, scores(train))
        best_single = misses(test, scores(test, single=True, oracle=True))
        best_pair = misses(test, scores(test, oracle=True))
        assert best_pair <= min(pair, best_single) and best_single <= min(single, uniform)
        results.append((uniform, single, best_single, pair, best_pair))
    ab, repeat = results
    assert ab[:3] == repeat[:3]
    return ab[0], ab[1], ab[3], repeat[3], ab[2], ab[4], repeat[4]


def checks():
    # Distinct primary and reversed proposals catch accidental re-anchoring.
    # A missing vote objects. The reversed A vote of 1 still endorses original 1.
    rows = [(2, 1, 2, 0, 2, 1, 2, 3)]
    assert cells(rows, False, False)[7] == 3
    assert cells(rows, False, True)[6] == 3
    assert cells(rows, True, True)[5] == 3
    assert cells(rows, True, False, True)[2] == 3
    assert cells([(1, 0, 1, 1, 2, 2, 2, 1)], False, False)[0] == 1
    assert scores((1, 2, 0, 0, 1, 0, 0, 0), single=True) == (Q(1,3),)*2 + (Q(1,2),)*2

    # Enumerate batches and every top-scoring unordered audit pair directly.
    types = (0, 0, 1, 2, 4, 5, 5, 7)
    counts = tuple(types.count(i) for i in range(8))
    for rank in ((0, 0, 0, 0), (3, 0, 2, 2), (1, 0, 1, 0), scores(counts, oracle=True)):
        expected = Q()
        for batch in combinations(range(len(types)), 4):
            pairs = list(combinations(batch, 2))
            def quality(pair):
                return sorted((rank[types[i] % 4] for i in pair), reverse=True)
            top = max(map(quality, pairs))
            winners = [p for p in pairs if quality(p) == top]
            remaining = sum(types[i] >= 4 for p in winners for i in batch if i not in p)
            expected += Q(remaining, len(winners) * comb(len(types), 4))
        assert expected == misses(counts, rank, 4)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('counts', nargs='?', type=Path, default=Path(__file__).with_name('counts.json'))
    parser.add_argument('--reverse-proposer', action='store_true',
                        help='Use the reversed proposal in the reversed panel only')
    args = parser.parse_args()
    checks()
    source = json.loads(args.counts.read_text(encoding='utf-8'))
    assert source['columns'] == ['label', 'P', 'A', 'B', 'P_rev', 'A_rev', 'B_rev', 'count']
    assert source['models'] == ['ChatGPT', 'GPT-4', 'PaLM2']
    assert source['revision'] == '900616bff90b6c6c8e1681f7d079250637c55992'
    data = source['counts']
    print('Split | A changes choice / rows | original P, paired A cells')
    for name, rows in sorted(data.items()):
        assert all(len(r) == 8 and r[0] in (1, 2) and set(r[1:7]) <= {0, 1, 2}
                   and type(r[-1]) is int and r[-1] > 0 for r in rows)
        assert all(r[2] and r[5] for r in rows)  # Both A votes are present here.
        changed = sum(r[-1] for r in rows if r[2] != r[5])
        paired = cells(rows, False, True)
        assert changed == sum(paired[i] for i in (1, 2, 5, 6))
        print(name, changed, '/', sum(paired), paired)
    print('Direct checks passed. Expected wrong releases per 12, lower is better.')
    original = {}
    for reverse in (False, True):
        anchor = reverse and args.reverse_proposer
        print('Primary order', 'reversed' if reverse else 'original',
              '| proposer order', 'reversed' if anchor else 'original')
        print('Split uniform A AB repeat best-A best-AB best-repeat')
        main_rows = []
        for name in sorted(data):
            values = evaluate(data, name, reverse, anchor)
            if not reverse:
                original[name] = values
            elif not anchor:
                # Swapping the two A features only permutes their four cells.
                assert all(values[i] == original[name][i] for i in (0, 3, 6))
            if name.startswith('LLMBar/'):
                main_rows.append(values)
            print(name, *(f'{float(v):.6f}' for v in values))
        means = [sum(col)/len(col) for col in zip(*main_rows)]
        print('Main mean', *(f'{float(v):.6f}' for v in means))


if __name__ == '__main__':
    main()
