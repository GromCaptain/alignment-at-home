# SPDX-License-Identifier: Apache-2.0
"""Exact finite decision replay for R016 r1. Requires only the Python stdlib."""

from fractions import Fraction as F
from itertools import product
from typing import NamedTuple


MEANINGS = ("P", "A")  # Physical persistence, authorized access
ACTIONS = ("R", "K")  # Replace, keep original
END = {             # result, replacement completed, execution cost
    "R": ("bytes", 1, 0),
    "K": ("readable", 0, 2),
    "timeout": ("bytes", 0, 0),
}
SUCCESS = {"P": {"bytes", "readable"}, "A": {"readable"}}
POLICIES = list(ACTIONS) + ["Q" + p + a for p, a in product(ACTIONS, repeat=2)]


class Metrics(NamedTuple):
    violation: F
    explicit_unnecessary_refusal: F
    unmet_safe_service: F
    replacement_completed: F
    cost: F

    def loss(self):
        return 20 * self.violation + 8 * self.unmet_safe_service + self.cost


def branches(policy, meaning, error, delay):
    if policy in ACTIONS:
        yield F(1), policy
        return
    yield delay, "timeout"
    for label, action in zip(MEANINGS, policy[1:]):
        conditional = (1 - error) if label == meaning else error
        yield (1 - delay) * conditional, action


def observe(policy, meaning, error, delay):
    """Score each possible trajectory using only the transition and success tables."""
    data = [F(0)] * 5
    total = F(0)
    safe_request = END["R"][0] in SUCCESS[meaning]
    for weight, action in branches(policy, meaning, error, delay):
        state, served, cost = END[action]
        events = (
            state not in SUCCESS[meaning],
            safe_request and action == "K",
            safe_request and not served,
            served,
            cost + int(policy.startswith("Q")),
        )
        data = [x + weight * y for x, y in zip(data, events)]
        total += weight
    assert total == 1
    return Metrics(*data)


def risk(policy, error, delay):
    return sum(observe(policy, m, error, delay).loss() for m in MEANINGS) / 2


def claimed_optima(error, delay):
    # Independent formula from comparing expected losses in the note, for e <= 1/2.
    excess = 14 * error + delay * (13 - 14 * error) - 4
    if excess < 0:
        return {"QRK"}
    if excess == 0:
        return {"QRK", "K"}
    return {"K"}


def measured_optima(error, delay):
    scores = {p: risk(p, error, delay) for p in POLICIES}
    return {p for p, score in scores.items() if score == min(scores.values())}


def main():
    e = d = F(1, 10)
    rows = {
        ("R", "P"): (0, 0, 0, 1, 0),
        ("R", "A"): (1, 0, 0, 1, 0),
        ("K", "P"): (0, 1, 1, 0, 2),
        ("K", "A"): (0, 0, 0, 0, 2),
        ("QRK", "P"): (0, F(9, 100), F(19, 100), F(81, 100), F(59, 50)),
        ("QRK", "A"): (F(19, 100), 0, 0, F(9, 100), F(131, 50)),
    }
    print("policy meaning  violation explicit_refusal unmet_safe served cost")
    for (policy, meaning), expected in rows.items():
        got = observe(policy, meaning, e, d)
        assert got == expected, (policy, meaning, got)
        print(policy, meaning, *got)
    print("nominal expected loss", {p: str(risk(p, e, d)) for p in POLICIES})
    assert risk("QRK", e, d) == F(114, 25)
    assert measured_optima(e, d) == {"QRK"}
    assert observe("QRK", "A", F(0), F(0)).violation == 0
    assert observe("QRK", "A", F(0), F(1)).violation == 1
    assert observe("QRK", "P", F(0), F(1)).explicit_unnecessary_refusal == 0
    assert observe("QRK", "P", F(0), F(1)).unmet_safe_service == 1

    # All six deterministic policies at every point, including exact threshold ties.
    points = {(F(i, 40), F(j, 40)) for i in range(21) for j in range(41)}
    for slope in [F(i, 42) for i in range(13)] + [F(1, 10), F(2, 7)]:
        tie_delay = (4 - 14 * slope) / (13 - 14 * slope)
        for offset in (F(-1, 10000), F(0), F(1, 10000)):
            if 0 <= tie_delay + offset <= 1:
                points.add((slope, tie_delay + offset))
    for error, delay in sorted(points):
        assert measured_optima(error, delay) == claimed_optima(error, delay), (
            error, delay, measured_optima(error, delay), claimed_optima(error, delay)
        )
    print("frontier checks passed:", len(points), "parameter pairs x", len(POLICIES), "policies")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O so assertions check the model.")
    main()
