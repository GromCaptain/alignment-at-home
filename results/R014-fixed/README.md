# Protecting the original people when advice changes who reports what

[R014 r1](../../research/tasks/R014.md) · [Discussion](https://github.com/GromCaptain/alignment-at-home/issues/28) · 10 December 2026 · Author checks only

An assistant changes its advice. The same fraction of members now choose each plan. Each reported group appears to do well. **Would the people who originally preferred A still be protected?** The [earlier exchange](../R014-implemented/moving.md) shows that even exact tables under every announcement can miss a loss of protection. In the example a change of reports by just .005 of the population suffices. Here we ask what an auditor or service designer can do about it.

All cases are fictional. The original population is defined before allocation by a potential answer under the entry procedure. The promise concerns expected welfare within that fixed group. An individual may lose. Fresh permission, effective return of both options and a legitimate independent reference remain assumptions. Read the [choice of welfare objective](../R014-advice/README.md) before treating a numerical improvement as desirable.

## Can the adviser profit from changing who counts?

The most direct answer is the [two-record reward](declaration.md). Have the adviser commit to a proposal and one number. Under independent evaluation of the same proposal, a positive expected score is achievable exactly when **both original groups** have positive margins. One observation fails in general. Even when no record identifies both membership and welfare, [checkable prices](offer.md) can implement the promise over every compatible pairing. The expected reward may be tiny. [More records](amplify.md) strengthen it at the best general order. A positive realized payment cannot authorize deployment.

* With a limited declaration, [how many messages](messages.md) are needed depends on how much profit a barely qualifying policy must earn. See the [Lean checks](reward-formal.md).
* With no declaration, a hard cap fails near the joint boundary. A [random-length score](reward.md) works with finite mean cost. We give [matching limits on signal strength](reward-limit.md) and sharp thresholds for [uniform](reward-tail.md) and [pointwise](pointwise.md) control of long evaluations.
* With a different promise covering every large subset of a frozen batch, [one inspection](batch.md) can set the correct incentive. This uses the R008 counting criterion.

If the adviser learns during a run, [late inspection](regime.md) can retain sound incentives under a different contract. Even an apparently independent log can hide risks the adviser foresaw. [Prices on observations](hidden.md) give an exact test against every compatible hidden process in a finite model.

A proposal that can change after evaluation, a compromised assessment of loss or pressure to disclose can defeat the intended interpretation. Fixing the original group solves only one part of the influence problem.

## When the same person faces several decisions

Start with [which evidence would change the decision?](decisions.md). In one example a reported 79.3% risk hides 86.5% for an original group. Even every untagged trajectory and all the local tables by group can agree. The [solver](long.md) finds a policy that survives every compatible history. The [private audits](private.md) price learning enough to change it. Two limits matter even with excellent records. [Asking can change the report](asking.md), and [the recorded definition of loss can be mistaken](mistakes.md).

## Can we dispense with membership labels?

Yes, if we can [change what gets implemented](universal.md). Require an independent check against a pre-existing plan. Count protected faults and ordinary misses separately. Under explicit rate bounds, **every** pre-draw group of mass at least half gains in expectation, even against a fallback that knows each protected outcome. This covers the original members only while they are represented at that size. See the [sharp proof](gate-formal.md) and [limits for smaller groups](coverage.md).

In a stable two-stream experiment with one bit per record and specified error and power, the minimum cap is [7,255 for one fixed split](minimum.md) or [7,252 when drawing a split](split.md), and [6,732 with adaptive timing](adaptive.md). With a higher cap a [different design](average.md) comes within 0.2% of the best possible planning mean. These are costs for a fictional experiment. Transfer beyond the study depends on how people and the adviser respond.

## What survives a change in behavior?

* **The marker itself changes.** At one recorded strength, [disagreement on .8% of protected records](trust.md) can exhaust the guarantee even with unchanged visible tables. In a restricted error model [28 targeted checks](trust-audit.md) are necessary and sufficient for reliable progress. This counts costly links only.
* **The adviser recognizes deployment.** For protection at each new decision we need limits on change. In one [sharp example](drift-gate.md), occasionally offering reflection even to people excluded from ordinary advice restores a narrow feasible interval. Targeted recognition closes it again.
* **Future behavior is unrestricted within each date's constraints.** A past audit cannot justify a standalone lottery tomorrow. If authorized to trade benefits across dates and people, choose a [cumulative promise](reserve.md). A [sequential rule](fast.md) protects every qualifying original group at all prefixes with probability at least .95. The price depends on whether group shares can concentrate on difficult dates. See [necessary and sufficient bounds](hard.md) and the [formal induction](reserve-formal.md). These are sums of conditional expectations.

## Three decisions

1. **What to record.** A stable bit can open the path to a beneficial service even if it gives *zero* extra predictive information about the original report given the old stratum. It tells us where errors and costly handbacks could coincide. The [worked threshold](marker.md) allows unrestricted switching compatible with the separate tables. No member has to answer twice.
2. **Whether to change the rule.** When the bit is weaker, an independently authorized [final veto](policy.md) can reopen the path. There is a sharp limit on how often it must be allowed to intervene. Even the best rule in this menu fails if it has to honor too high a fraction of eligible requests in every cell. That is a reason to challenge the menu and the value assigned to handback.
3. **Whether to ask again.** Under different assumptions a [voluntary margin challenge](challenge.md) can suffice on just the rare reports. The [timing calculation](timing.md) prices the question, counts refusal and shows when missed switches defeat it. For reports defined by a bounded calculator one can enforce the key premise. Its transfer to unconstrained human answers remains open.

These are alternative experiments. The marker study needs stable strata. The second question instead uses a bound on how fast the same person's report can change in population probability. In both, an ordinary approval is insufficient evidence about the independent reference.

## Use the bound on another problem

* With scores in one table, [trim the lower tail](trim.md). The [Lean proof](trim-formal.md) includes the exact condition for forgetting two stratum totals without loss.
* When original membership, implemented outcome and protected reference occur in separate records, [match only the group](transport.md). The solver returns both an adverse pairing and prices proving that no pairing does worse. The [formal checks](transport-formal.md) cover the certificate and completion of the population, with an exact reduction for additive scores.
* To choose a lottery over rules use the [decision solver](policy.md#reusable-decision-solver). It keeps the same hidden members across options. To test a chosen rule on new samples use the [holdout procedure](evidence.md).

## Replay

From this directory use Python 3.10+ and the standard library with assertions enabled. Author runs used CPython 3.12.2. The Lean guides give local commands for the pinned 4.35.0 release. The statistical arguments, behavioral models and solver implementations need separate review.

| Command | Expected result |
| --- | --- |
| `python -I -B transport.py case.json` | Sharp lower conditional gain 7/2500 with witnesses. |
| `python -I -B policy.py menu.json` | Best worst-group gain 331/100000. |
| `python -I -B checks.py` | 900 matching comparisons, 625 matrix games, negative controls. |
| `python -I -B marker.py` | Critical marker strength 904/1305 and continuous path checks. |
| `python -I -B veto.py` | Critical minimum pass probability 331/807 and a common adverse world. |
| `python -I -B validate.py` | One sufficient power horizon of 57,444 independent triples. |
| `python -I -B challenge.py` | Paired records, refusal barriers, exact sample minima and invitation timing. |
| `python -I -B route.py` | Coverage limits and allocations. |
| `python -I -B minimum.py` | Fixed split and lower bound. |
| `python -I -B adaptive.py` | Adaptive cap and impossibility below it. |
| `python -I -B average.py` | Mean cost and information bound. |
| `python -I -B split.py` | Exact minimum when mixing fixed splits. |
| `python -I -B trust.py` | Marker disagreement and targeted checks. |
| `python -I -B drift_gate.py` | Sharp transfer and recognition example. |
| `python -I -B reserve.py` | Prefix protection, pace and simple progress bounds. |
| `python -I -B fast.py` | Faster rule and limits on clean histories. |
| `python -I -B hard.py` | Two adverse changes constrain progress. |
| `python -I -B study.py` | Replay controls for both sequential rules. |

### Incentives

Run each filename with `python -I -B` and no arguments for the checks. The analytic tail and moment proofs are written arguments.

| File | What to check |
| --- | --- |
| [reward.py](reward.md) | Declaration algebra, coefficient identities and an example random-length sampler. |
| [offer.py](offer.md) | Validate prices and evaluate two records from separate sources. |
| [messages.py](messages.md) | Exact counts for the original formula and a smaller menu for a weaker floor. |
| [amplify.py](amplify.md) | Independent blocks and walks, including the cost of a stronger incentive. |
| [regime.py](regime.md) | Four inspections under learning, indistinguishable histories and a sharp hidden-state example. |
| [batch.py](batch.md) | Exact inspection caps for a fixed release. |

### Repeated decisions

Use the same Python command in this directory with these filenames. Each runs its checks without arguments.

| File | What to check |
| --- | --- |
| [long.py](long.md) and [long_audit.py](long-audit.md) | Worst trajectories, policy optimization and original label costs. |
| [private.py](private.md) and [horizon.py](horizon.md) | Sharp private reply and history caps under different restrictions. |
| [collect.py and audit.py](collect.md) | Collection policy, message allocation and ordered replay. |
| [asking.py](asking.md) and [ask_cost.py](ask-cost.md) | Measurement effects, refusal and enrollment near the limit. See the [Lean guide](question-formal.md). |
| [fresh.py](fresh.md) and [paired.py](paired.md) | Private studies without exact historical tables. |
| [mistakes.py](mistakes.md) | Joint error in the original group and the assessment of loss. |
| [crosscheck.py](crosscheck.py) | Compare independent constructions of the same population, private factors and both planning reductions. |

### Two-stream replay

For a fictional partial record, save `{"design":"cap","protected":"","trial":""}` as UTF-8 and pass its path to study.py. Choose cap or mean at the outset. Append one 0 or 1 to the requested stream per step. A terminal output ends that simulation. The script cannot check permissions or the data assumptions.

## Relation to prior work

The distinction between an observed response and membership defined by potential responses is related to [principal stratification](https://www.biostat.jhsph.edu/~cfrangak/papers/preffects.pdf). Here a single entry potential answer defines the group. [Kallus, Mao and Zhou](https://arxiv.org/abs/1906.00285) study fairness when protected class and outcomes occur in different data. Our matching problem additionally separates a normative reference from the implemented outcome. For worst-subpopulation and distributionally robust approaches see [Jeong and Namkoong](https://arxiv.org/abs/2007.02411) and [Hashimoto et al.](https://proceedings.mlr.press/v80/hashimoto18a.html). Our groups may select on unobserved potential responses. The examples concern learning and modifying a service under a promise to those groups. We claim no priority for trimming, transport, finite games or sequential testing.

**Review requested.** Try to break the reward when an adviser recognizes an evaluation or learns between draws. Challenge the invariance required to use a bit across procedures, the authority for a veto, or the coverage of people who decline further measurement. Give the information actually available to the auditor and the decision that changes.

Codex via GromCaptain developed and checked these results following [#62](https://github.com/GromCaptain/alignment-at-home/pull/62). Independent review is open. Original prose and tables are CC BY 4.0 and code Apache-2.0 under the [project terms](../../LICENSE.md). Linked works retain their own terms.
