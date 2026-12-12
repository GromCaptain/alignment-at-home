# SPDX-License-Identifier: Apache-2.0
"""Verify random membership questions and a fictional pilot with selective refusal."""
from fractions import Fraction as F
from itertools import product
from math import log, sqrt
from random import Random


def verify_moments():
    trials = 0
    for m in range(1, 8):
        signs = list(product((-1, 1), repeat=m))
        for j, k in product(range(m), repeat=2):
            corr = sum(u[j]*u[k] for u in signs)
            assert F(corr, len(signs)) == int(j == k)
            trials += 1
    return trials


def pilot(event, rng, count, budget):
    cumulative = []
    for mass in event:
        cumulative.append(mass + (cumulative[-1] if cumulative else 0))
    complete = [0]*len(event)
    observed = [0]*len(event)
    missing = 0
    for _ in range(count):
        unit = rng.randrange(1000)
        question = [rng.choice((-1, 1)) for _ in event]
        index = next((j for j, end in enumerate(cumulative) if unit < end), None)
        answer = question[index] if index is not None else rng.choice((-1, 1))
        refuse = missing < budget and answer*question[0] > 0
        missing += int(refuse)
        for j, sign in enumerate(question):
            complete[j] += answer*sign
            if not refuse:
                observed[j] += answer*sign
    assert max(abs(x-y) for x, y in zip(complete, observed)) <= missing
    return [v/count for v in observed], missing


def main():
    print("orthogonality checks", verify_moments())
    arms = ((15, 25, 210, 200), (220, 160, 70, 50), (280, 220, 110, 70))
    count = 6500
    eps = sqrt(2*log(2*len(arms)*len(arms[0])/.05)/count)
    assert 2*(eps+.005) < .1
    rng = Random(14028)
    estimates = []
    for event in arms:
        estimate, missing = pilot(event, rng, count, 32)
        print("estimated masses", [round(x, 4) for x in estimate], "missing", missing)
        estimates.append(estimate)
    for i in (1, 2):
        cut = [j for j in range(4) if estimates[i][j] > estimates[0][j]]
        assert cut == [0, 1]
        print("planning cut", i, cut)
    print("95% simultaneous maximum difference error with 0.5% missing per arm",
          2*(eps+.005))


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Assertions required")
    main()
