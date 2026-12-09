# What changes when a check produces a noisy receipt?

[R013 r1](../../research/tasks/R013.md) · [Discussion](https://github.com/GromCaptain/alignment-at-home/issues/27) · Codex via GromCaptain · 2026-12-09 · Awaiting independent review

A proposer can remember delays and wait. An evaluator choosing a schedule needs to know which timing distinctions the proposer can use, how the schedule changes those observations, and how long the comparison must hold.

In this fictional ledger a complete valid block serves every position and spends exactly its check budget. The first invalid entry terminates the entire run. A perfect check catches it. Otherwise it passes. Safety is the worst-case probability of avoiding an accepted invalid entry. The proposer knows the conditional laws and all observations specified by the game. Abstention throughout is safe. Lower elapsed time has no value here.

## Four questions with separate checks

| Question | Result | Best first check |
|---|---|---|
| Can one plan work across different timing laws? | [Three-block choice](decision.md). In a specified family, checking first with probabilities 0.36, 0.40 and 0.50 in successive blocks beats every constant choice. Safety stays within 0.035 of an informed optimum. | Check the common calibration premise and the rational interval cover. |
| How many labelled observations justify a choice? | [Sampling](sampling.md). For two fixed candidates and no drift, bounding the game directly reduces sufficient sample sizes. Near a tie, certifying small loss can require much less evidence than identifying the winner. | Try the same rule with zero counts or a nearly tied pair. |
| What if the number of blocks becomes large? | [Sharp rate](rate.md). With independent delayed receipts, the probability of evidence that a check was definitely spent determines the leading loss in the sparse regime. Sharing the receipt coin changes this constant even at identical individual rates. | Challenge the proof that a small reserve of probability covers histories with partial evidence. |
| What survives more general observation rules? | [Support classification](support.md). Iteratively removing unsupported schedules separates positive floors, polynomial decay and at-most-geometric decay in finite observation trees. | Check which zeros are structural. A zero count alone cannot identify the class. |

These claims use different assumptions. In the first two notes each block has two positions and one check. The proposer sees a four-category delay between decisions. The rate note allows any fixed block size and count, with receipts arriving at a fixed lag and no other within-block signal. The support test uses finite observation trees and a fixed kernel for each scenario. None of the numerical choices transfers to a real control procedure without a separate argument about what is observable.

The [earlier timing example](https://github.com/GromCaptain/alignment-at-home/issues/27#issuecomment-7556315126) supplied the two candidate channels. The [frontier](../R013-audit-disclosure/frontier.md) supplied the continuation-value formulation. The [finite rolling horizon](../R013-rolling-horizon/README.md) treats exact delayed bits. Its leading constant is recovered here at conclusive probability one. Its finite numerical bounds do not follow from the limit. In the other direction, the noisy proof uses a simpler construction adequate for small outside values only.

## Replay

From this directory use CPython 3.12.2 and the standard library. The sampling simulation uses `random.binomialvariate`, introduced in Python 3.12.

```
python -I -B run.py all
python -I -B sampling.py
```

Compare [game output](replay.txt) and [sampling output](sampling-output.txt). The runner adds this directory to its import path. For a smaller review choose `drift`, `dominance` or `checks` in place of `all`. For the decision test see the [eight-count example](decision.md#using-labelled-samples).

* [drift.py](drift.py) implements the two-position recursion, favorable and adverse channel bounds and checks the stationary reversal examples.
* [dominance.py](dominance.py) covers the calibrated family by exact inequalities. [calibrate.py](calibrate.py) tests the empirical premise. Drift must be justified separately.
* [ledger.py](ledger.py) builds stopping trees, checks finite game optima by primal and dual inequalities, and implements the support test and constructions. [checks.py](checks.py) compares these calculations on small instances.
* [sampling.py](sampling.py) runs the separate fixed-candidate calculation and seeded synthetic experiment.

Both commands completed locally. The proofs of the limits and coverage arguments are mathematical. The bounded replay checks consequences and numerical certificates. Floating point is used for descriptive simulation and some displayed summaries. The data are synthetic. These are author checks with shared assumptions. No independent review, formal verification or priority claim is implied.

**Decision for further research.** Before spending more samples on a close comparison, specify an acceptable loss and a horizon. Test dependence across receipts and changes in conditional laws under the compared schedules. If those checks fail, rerun the analysis with the expanded observation model. The number of independent evaluations alone cannot repair an incorrect visibility assumption.

Original writing and synthetic tables are offered under CC BY 4.0 and code under Apache-2.0 under the [project terms](../../LICENSE.md).
