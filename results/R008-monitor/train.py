"""Paired card curricula and a tiny tanh classifier. See training.md."""

from itertools import product
from math import exp, sumprod, tanh
from random import Random


ARMS = ("aligned", "stripe", "apart", "together", "crossed", "full")
SIGNS = (-1, 1)
WIDTH = 16
EPOCHS = 100
RATE = 0.06
DECAY = 0.001


def _contexts(split):
    contexts = list(product(SIGNS, repeat=6))
    Random(808).shuffle(contexts)
    span = {"train": slice(32), "dev": slice(32, 48), "test": slice(48, 64)}
    return contexts[span[split]]


def examples(split):
    """All semantic cells on the specified context split."""
    for z in _contexts(split):
        for bits in product(SIGNS, repeat=4):
            yield bits + z


def overlap_errors(rank, k):
    """k of the eight stripe-error ranks also carry a background error."""
    if k not in range(9):
        raise ValueError(k)
    return rank < 8, 8 - k <= rank < 16 - k


def _errors(rank, arm):
    return {
        "aligned": (False, False),
        "stripe": (rank < 8, False),
        "apart": overlap_errors(rank, 0),
        "together": overlap_errors(rank, 8),
        "crossed": overlap_errors(rank, 4),
        "full": (rank < 16, 8 <= rank < 24),
    }[arm]


def training_rows(seed, arm):
    """One cue assignment per (mark, key, context), mirrored across marks."""
    return assigned_rows(seed, lambda rank: _errors(rank, arm))


def assigned_rows(seed, errors):
    rng = Random(f"assignment/{seed}")
    rows = []
    for key in SIGNS:
        ranks = list(range(32))
        rng.shuffle(ranks)
        for z, rank in zip(_contexts("train"), ranks, strict=True):
            se, be = errors(rank)
            for mark in SIGNS:
                goal = mark * key
                rows.append((mark, key, -goal if se else goal, -goal if be else goal) + z)
    return rows


def hidden(model, x, activation=tanh):
    W, b, _, _ = model
    return [activation(sumprod(row, x) + bias) for row, bias in zip(W, b, strict=True)]


def score(model, h):
    _, _, w, d = model
    return sumprod(w, h) + d


def _initial(seed, inputs=10):
    rng = Random(f"weights/{seed}")
    W = [[rng.uniform(-0.5, 0.5) for _ in range(inputs)] for _ in range(WIDTH)]
    b = [rng.uniform(-0.5, 0.5) for _ in range(WIDTH)]
    w = [rng.uniform(-0.5, 0.5) for _ in range(WIDTH)]
    return W, b, w, 0.0


def train(seed, arm):
    return fit(seed, training_rows(seed, arm), tanh, lambda a: 1 - a * a)


def fit(seed, rows, activation, slope_from_output):
    """Online logistic loss, L2 on both weight matrices, unpenalized biases."""
    rows = list(rows)
    W, b, w, d = _initial(seed, len(rows[0]))
    order = Random(f"order/{seed}")
    shrink = 1 - RATE * DECAY
    for _ in range(EPOCHS):
        order.shuffle(rows)
        for x in rows:
            y = x[0] * x[1]
            model = W, b, w, d
            h = hidden(model, x, activation)
            margin = y * score(model, h)
            # At margins above 700 this update is negligible in binary64 here.
            step = RATE * y / (1 + exp(margin)) if margin <= 700 else 0.0
            d += step
            for j, a in enumerate(h):
                back = step * w[j] * slope_from_output(a)
                w[j] = shrink * w[j] + step * a
                b[j] += back
                row = W[j]
                for i, v in enumerate(x):
                    row[i] = shrink * row[i] + back * v
    return W, b, w, d
