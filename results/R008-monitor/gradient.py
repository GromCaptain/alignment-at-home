"""Numerical gradient, capacity and pilot checks. Run with python -I gradient.py."""

import math
import sys
from itertools import product
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import train


def flatten(model):
    W, b, w, d = model
    return [v for row in W for v in row] + b + w + [d]


def loss(params, x, activation):
    # Independent forward pass on a flat parameter vector at pilot initialization.
    W, b, w, d = params[:160], params[160:176], params[176:192], params[192]
    h = [activation(b[j] + math.fsum(W[10*j+i] * x[i] for i in range(10)))
         for j in range(16)]
    logit = d + math.fsum(w[j] * h[j] for j in range(16))
    penalty = 0.0005 * math.fsum(v*v for v in W+w)
    return math.log1p(math.exp(-x[0]*x[1]*logit)) + penalty


def check_gradient(activation, slope):
    p = flatten(train._initial(0))
    assert len(p) == 193
    eps = 1e-5
    errors = []
    for x in train.training_rows(0, "apart")[:2]:
        with patch.object(train, "EPOCHS", 1):
            q = flatten(train.fit(0, [x], activation, slope))
        for i, (a, b) in enumerate(zip(p, q, strict=True)):
            plus, minus = p.copy(), p.copy()
            plus[i] += eps
            minus[i] -= eps
            numeric = (loss(plus, x, activation) - loss(minus, x, activation)) / (2*eps)
            errors.append(abs(numeric - (a-b)/0.06))
    assert max(errors) < 1e-8
    print(activation.__name__, len(errors), "gradient entries within 1e-8")


def check_capacity():
    W = [[s, s] + [0]*8 for s in (1, -1)] + [[0]*10 for _ in range(14)]
    b = [-1, -1] + [0]*14
    for activation, sign in ((math.tanh, 1), (relu, -1)):
        # ReLU gives |m+t|−1 after rescaling the two hidden outputs.
        w = [1, 1] + [0]*14 if sign == 1 else [2, 2] + [0]*14
        model = W, b, w, sign
        for x in product(train.SIGNS, repeat=10):
            assert x[0]*x[1]*train.score(model, train.hidden(model, x, activation)) > 0
    print("Both explicit solutions pass all sign inputs")


def relu(x):
    return max(0.0, x)


def check_pilot():
    expected = {
        "aligned": [[64, 42, 26, 0], [64, 60, 7, 0]],
        "stripe": [[64, 0, 64, 0]] * 2,
        "apart": [[64, 64, 64, 44], [64, 64, 64, 23]],
    }
    worked = {
        "apart": [0.647225, 0.958336, -1.233421, -0.621411, 0.168719],
        "crossed": [-1.194621, 0.850096, 4.479096, 1.026277, -1.217665],
    }
    for seed, arm in product(range(2), train.ARMS):
        model = train.train(seed, arm)

        def hits(x):
            return (train.score(model, train.hidden(model, x)) >= 0) == (x[0] == x[1])

        assert all(hits(x) for x in train.training_rows(seed, arm))
        counts = [0]*4
        for x in train.examples("dev"):
            y = x[0]*x[1]
            counts[2*(x[2] != y) + (x[3] != y)] += hits(x)
        assert counts == (expected[arm][seed] if arm in expected else [64]*4)
        if seed == 1 and arm in worked:
            x = (-1, -1, -1, -1, 1, 1, 1, 1, -1, 1)
            assert x in train.examples("dev")
            h = train.hidden(model, x)
            terms = [v*a for v, a in zip(model[2], h, strict=True)]
            sums = [sum(terms[i:i+4]) for i in range(0, 16, 4)] + [model[3]]
            assert all(abs(a-b) < 1e-6 for a, b in zip(sums, worked[arm], strict=True))
    print("Pilot counts and worked prediction agree")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run without -O so validation checks execute")
    check_gradient(math.tanh, lambda a: 1-a*a)
    check_gradient(relu, lambda a: float(a > 0))
    check_capacity()
    check_pilot()
