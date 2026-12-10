# Replay and adapt the library experiments

[R014 r1 overview](README.md) · [Decision theorem](frontier.md) · [Review discussion](https://github.com/GromCaptain/alignment-at-home/issues/28)

Run from this directory with Python 3.10+ and its standard library. The author checks used CPython 3.12.2 with assertions enabled. No downloads, model calls, participants, random seeds or external inputs are needed. Inspect scripts and sibling imports before running. The calculations use rational arithmetic. Decimal displays of powers and coin probabilities are rounded.

## Change the decision problem

```sh
python -I -B decide.py case.json
```

[case.json](case.json) returns guaranteed gain 1/250 and worst loss 123/500. On report 0, buy with probability 2/15 and use AB. On report 1, buy with probability 4/15 and use A-. A two-character route buys and uses its first action on signal 0 and second on signal 1. A single character acts immediately. A dash means defer. Unassigned probability defers immediately.

Edit a copy of the input. Supply integers or quoted fractions, including for the four XS masses in order 00, 01, 10, 11. The unknowns are the four joint masses with Y=1 in that order. Each bound supplies four coefficients and an upper limit on their dot product. The example's first row represents signal error at most .20 after subtracting the mass with S=1. The second limits joint B report and B reference mass to .10. Add both signs for equality. Box constraints are automatic. Inconsistent constraints should fail. With many bounds vertex enumeration can be expensive.

* Set allowance to null to remove the group cap. Expected gain becomes 3/200 in the worst case.
* Set allowance to zero to require each report group to fare at least as well as deferral in expectation. Guaranteed gain becomes zero.
* Set allow_override to false to forbid acting contrary to X. This also yields zero here. A fresh permission gate has different semantics and its own [calculation](consent.md).
* Change price, defer or the evidence to test a rival case. Holding the evidence fixed while changing a route assumes the same potential observations. Revisit this if the person knows which route will be used.

The solver lists extreme laws in XSY order, the policy and dual multipliers. To check a claimed gain, evaluate the policy and each conditional floor at every listed law. For the upper bound multiply the [linear constraints](frontier.md#reuse-the-calculation) by the displayed nonnegative weights. Their sum bounds the objective. See the explicit equal-objective checks in [robust.py](robust.py). This solver covers the private lottery and average conditional cap in the single-purchase game. It does not choose a welfare target or check whether supplied observations are attainable.

## Author checks

Each command below returned zero on the stated interpreter during preparation. The expected landmarks distinguish the tests. The repository workflows do not run these Python experiments.

| Command after `python -I -B` | What to check |
| --- | --- |
| [policy.py](policy.py) | Three different optima among 99 policies, seven error caps, posterior splits and rewrite thresholds. Ends with policy checks passed. |
| [matching.py](matching.py) | Two pair-compatible endpoint laws. Pure loss 1/4, saddle loss 47/200. |
| [robust.py](robust.py) | 120 frontier comparisons with checked primal and dual weights, including zero allowance. |
| [checks.py](checks.py) | Independent vertex and parity constructions agree. Score bounds attained at all knots. 120 comparisons of alternative contracts. |
| [audit.py](audit.py) | Exact binomial rejection cutoffs, sizes and powers. Last cutoff 90 at conditional proxy allowance .02. |
| [one_group.py](one_group.py) | Minimum fixed sizes 623, 973, 1733, 3903. Compare neighboring powers on each row. |
| [consent.py](consent.py) | 10 adverse laws for learning with permission and 108 comparisons on the two-world upper bounds, including repeated endpoints. Cutoff 47. |
| [orders.py](orders.py) | 202 compatible adverse constructions, sharp .049 split, last cutoff 4229. |
| [score.py](score.py) | Bounded score designs. At zero linkage the mix reaches scale 8/9 while its components and report contributions each have scale zero. Add `--dual` for dual weights. |
| [leak.py](leak.py) | Enumerate reactions to the measurement mode. Bias falls from 719/1800 to 4/13 along the tested designs. |
| [repeated.py](repeated.py) | Equal observed margins, two different optimal costs, sequential endpoint checks and 21,612 deterministic trees at an interior distortion probability. |

Three development failures illustrate what the final checks guard against. A unique action was initially expected even on an unreachable cell under perfect consultation. The test now accepts all three choices there. Checking a proposed score curve at its line intersections found a missing segment for plan P. The additional contrast and both adjacent breakpoints are included. A separate feasibility assertion caught a floating half in an otherwise rational permission test. The final calculation uses exact fractions throughout the inequalities.

## Formal scope

See the [marginal proof](formal.md) and [report frontier](cap.md) for statements, Lean 4.35.0 commands and local axiom reports. Both modules import only Init. The project library uses the [pinned manifest and replay procedure](../../formal/README.md). Check the full verification job on the actual contribution for library coverage. A successful replay does not validate the mapping to human preferences. The English extensions and Python experiments are separate evidence.
