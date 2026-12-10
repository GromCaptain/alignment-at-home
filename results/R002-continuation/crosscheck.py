# SPDX-License-Identifier: Apache-2.0
"""Compare envelope.py to policy enumeration and exact Fourier–Motzkin elimination.

Run: python -I -B crosscheck.py
Use --oracle-only to check the hand-calculated cases without importing envelope.py.
"""
import importlib.util
from fractions import Fraction as F
from itertools import product
from pathlib import Path
from random import Random
from sys import argv


def simplify(rows):
    """Keep the strongest constraint in each direction; None means infeasible."""
    bounds = {}
    for intercept, *a in rows:
        scale = next((abs(v) for v in a if v), None)
        if scale is None:
            if intercept < 0:
                return None
            continue
        direction = tuple(v / scale for v in a)
        bound = intercept / scale
        if direction not in bounds or bound < bounds[direction]:
            bounds[direction] = bound
    return [(b,) + a for a, b in bounds.items()]


def feasible(rows, dimension):
    """Project weak inequalities c + a*x >= 0; equality faces remain feasible."""
    rows = simplify(rows)
    for _ in range(dimension):
        if rows is None:
            return False
        positive = [r for r in rows if r[-1] > 0]
        negative = [r for r in rows if r[-1] < 0]
        projected = [r[:-1] for r in rows if not r[-1]]
        for p in positive:
            for n in negative:
                # Combine a lower and an upper bound on the last coordinate.
                projected.append(tuple(-n[-1]*u + p[-1]*v
                                       for u, v in zip(p[:-1], n[:-1])))
        rows = simplify(projected)
    return rows is not None


def oracle(states, initial, box, gamma):
    """Range over jointly greedy deterministic policies, including every tie."""
    d = len(box)
    constraints = []
    for j, (lo, hi) in enumerate(box):
        unit = tuple(F(int(i == j)) for i in range(d))
        constraints += [(-lo,) + unit, (hi,) + tuple(-x for x in unit)]
    possible = []
    for policy in product(*(range(len(actions)) for actions in states)):
        rows = constraints.copy()
        for actions, selected in zip(states, policy):
            chosen = actions[selected][0]
            for score, _ in actions:
                rows.append(tuple(u-v for u, v in zip(chosen, score)))
        if feasible(rows, d):
            values = []
            for actions, selected in zip(states, policy):
                outcomes = actions[selected][1]
                values.append(sum(p*(r + (gamma*values[t] if t is not None else 0))
                                  for p, r, t in outcomes))
            possible.append(sum(p*v for p, v in zip(initial, values)))
    if not possible:
        raise ValueError("No feasible policy for this box")
    return min(possible), max(possible)


def setup(score, outcomes):
    return tuple(map(F, score)), tuple((F(p), F(r), t) for p, r, t in outcomes)


def terminal(score, reward):
    return setup(score, [(1, reward, None)])


def hand_cases():
    # d=0 with an exact tie. Shared downstream state, random initial state,
    # and termination on only one branch. The root value is 1 + V0/4.
    h = F(1, 2)
    base = [terminal([0], -2), terminal([0], 4)]
    root = [setup([0], [(h, -1, 0), (h, 3, None)])]
    yield "constant ties", ([base, root], (h, h), (), h), (F(-3, 4), F(3))

    # The rewarding actions need x >= 1/2 and x <= -1/2 respectively.
    # Both children can be reached from one stochastic root. The maximum
    # is 1 from the second branch; combining both maxima would give 3/2.
    left = [terminal([-h, 1], 2), terminal([0, 0], 0)]
    right = [terminal([-h, -1], 4), terminal([0, 0], 0)]
    root = [setup([0, 0], [(h, 0, 0), (h, 0, 1)])]
    unit = ((F(-1), F(1)),)
    yield "incompatible child optima", ([left, right, root], (F(0), F(0), F(1)), unit, h), (0, 1)

    # The rewarding action wins only in a tie at the single point x=1/3.
    a = F(1, 3)
    point = [terminal([0, 0], 7), terminal([-a, 1], -1), terminal([a, -1], 1)]
    yield "interior point tie", ([point], (F(1),), unit, h), (-1, 7)
    # At the right endpoint all three tie. Both extremes occur only there.
    yield "right endpoint tie", ([point], (F(1),), ((F(0), a),), h), (-1, 7)

    # Four competitors exclude every point except (2/5, -1/3) from the
    # central action's optimal region. Test full and degenerate boxes.
    a, b = F(2, 5), F(-1, 3)
    center = [terminal([0, 0, 0], 9)]
    for coeffs in ([-a, 1, 0], [a, -1, 0], [-b, 0, 1], [b, 0, -1]):
        center.append(terminal(coeffs, 0))
    for label, box in (("2D singleton tie", unit*2),
                       ("collapsed axis", ((a, a),) + unit),
                       ("singleton box", ((a, a), (b, b)))):
        yield label, ([center], (F(1),), box, h), (0, 9)


def generated(seed=271828, per_dimension=16):
    rng = Random(seed)
    def rational():
        return F(rng.randint(-3, 3), rng.randint(1, 4))

    for d in range(3):
        for trial in range(per_dimension):
            states = []
            for s in range(2 + trial % 3):
                actions = []
                for j in range(2 + int((s + trial) % 4 == 0)):
                    score = tuple(rational() for _ in range(d + 1))
                    if j and trial % 4 == 0:
                        score = actions[0][0]  # exact ties, even away from boundaries
                    successors = [None] + list(range(s))
                    t, u = rng.choice(successors), rng.choice(successors)
                    p = rng.choice([F(1), F(1, 3), F(1, 2), F(2, 3)])
                    outcomes = [(p, rational(), t)]
                    if p < 1:
                        outcomes.append((1-p, rational(), u))
                    actions.append(setup(score, outcomes))
                states.append(actions)
            box = []
            for i in range(d):
                lo, hi = sorted((rational(), rational()))
                box.append((lo, lo if (trial+i) % 6 == 0 else hi))
            if trial % 2:
                initial = tuple(F(s == len(states)-1) for s in range(len(states)))
            else:
                initial = (F(1, len(states)),) * len(states)
            gamma = (F(0), F(1, 3), F(1, 2), F(2, 3))[trial % 4]
            yield f"random d={d} trial={trial} seed={seed}", (states, initial, tuple(box), gamma)


def load_envelope():
    # Python -I omits the script directory; load only the adjacent solver.
    spec = importlib.util.spec_from_file_location("envelope", Path(__file__).with_name("envelope.py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.envelope


def main(args):
    if args not in ([], ["--oracle-only"]):
        raise SystemExit("usage: python -I -B crosscheck.py [--oracle-only]")
    solver = load_envelope() if not args else None
    count = 0
    for name, inputs, expected in hand_cases():
        observed = oracle(*inputs)
        if observed != expected:
            raise AssertionError((name, "oracle", observed, "hand calculation", expected))
        if solver and (actual := solver(*inputs)) != observed:
            raise AssertionError((name, "envelope", actual, "oracle", observed, inputs))
        count += 1
    print(f"{count} hand-calculated cases matched the policy enumeration oracle.")
    if solver:
        # Validation, arrangement construction and evaluation may each need
        # the same transition. A one-shot outcome iterator must survive.
        score, outcomes = terminal([0], 7)
        reference = oracle([[(score, outcomes)]], (F(1),), (), F(1, 2))
        streamed = solver([[(score, iter(outcomes))]], (F(1),), (), F(1, 2))
        if reference != (7, 7) or streamed != reference:
            raise AssertionError(("one-shot outcomes", streamed, reference))
        print("One-shot outcome iterator retained its terminal reward of 7.")
        n = 0
        for name, inputs in generated():
            observed, actual = oracle(*inputs), solver(*inputs)
            if actual != observed:
                raise AssertionError((name, "envelope", actual, "oracle", observed, inputs))
            n += 1
        print(f"Envelope matched the oracle on all {count} hand-calculated and {n} generated cases.")


if __name__ == "__main__":
    main(argv[1:])
