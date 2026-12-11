# Which protections survive a selective refusal?

[R004 r1, extension of C](../../research/tasks/R004.md) · [R014 r1, information limit](../../research/tasks/R014.md) · [Previous study at 48bb31c](https://github.com/GromCaptain/alignment-at-home/tree/48bb31c2eb8ae207e93cca38d8fa33adbdabd58f/results/R004-unlinked) · 11 December 2026 · Author checks only

An assistant changes how it presents a choice. The auditor wants to know whether a minority bears the cost. People who expect to be affected may be the most likely to decline a question. Even with infinitely many observations, more answers from the same selection process need not settle the issue.

**The timing of a refusal changes what can be guaranteed.** In a four-group example, one binary answer per person can preserve the full population guarantee if a person decides about participation before a random question is drawn. If they can see the question first, every possible binary design loses at least a third of the tolerance. If they can also inspect a deliberately noisy answer before deciding, the tolerance can halve again.

These are mathematical limits under stated contracts. They give no reason to remove a right to inspect, decline or withdraw. Preserve that right and budget for the weaker inference. A failed certificate is a reason to withhold a claim about the assistant, never a reason to pressure the person.

## A decision that changes

Suppose four groups are equally common in a **planning scenario** and each has a 10% chance of a bad outcome. We want evidence that **every** group's conditional rate is at most 15%. The true group sizes and risks are unknown to the verifier. Count all slots. A refusal may depend on the group, the loss and whatever the participant has seen. Ask how much selective refusal the study can withstand on the planning scenario while remaining sound in any other population.

| Permission and timing | Largest tolerable refusal rate with exact observable frequencies |
| --- | ---: |
| Full group label may be withheld, outcome retained | 1/68 ≈ 1.471% |
| One random binary question, participation decided before the draw | 1/68 ≈ 1.471% |
| One binary answer, withdrawal after seeing the question | 1/102 ≈ 0.980% |
| A 1/4 chance of flipping that answer, withdrawal before the flip | 1/102 ≈ 0.980% |
| Same noise, withdrawal after inspecting the transmitted answer | 1/204 ≈ 0.490% |

At **0.6%** refusal the last two procedures can lead to different conclusions even with unlimited data. The last row is optimal even among arbitrary message alphabets at likelihood ratio three, under the assumptions in [the proof](groups.md). The first four rows impose different information restrictions. No bound here protects the fact of refusal itself.

* [General experiment design](design.md) gives the exact optimization for finite groups and linear constraints. For a single convex collection of bad alternatives, one well-chosen bit suffices to attain the full-label separation. Multiple protections can make that impossible. A solver designs questions for unequal groups.
* [All-group limits and timing](groups.md) give the sharp answer for any number of equal groups and any message alphabet size, a privacy constraint, and the case where the outcome itself can disappear. The proofs construct incompatible populations with identical observable records.
* [How much evidence?](evidence.md) gives a finite test, a matching asymptotic information bound for the specified binary study and a lower bound across binary designs. At 0.6% refusal, over 14,122 expected cases are necessary for the specified study and 93,751 suffice for 95% power at 5% false passage. At 0.9%, the numbers grow to over 317,999 and 2,118,519.
* [People who never reached the invitation list](coverage.md) gives a joint bound on selective omission and later withdrawal. With 0.5% uninvited and 0.6% of invitees declining, a population meeting every cap and one violating a cap can produce exactly the same observations. Either rate in isolation would be tolerable.
* [Return to the shared hour](booking.md) removes the requirement in [#83](https://github.com/GromCaptain/alignment-at-home/pull/83) that the background prediction always be available. The private form can have a different result after each display. At 57% form capacity the exact worst-case boundary is **0.5522134%** prediction refusals per study channel, rounded. Seven separate binary questions, one per case, attain the same threshold as access to both predictions together. A [calculator](audit.py) can use the actual pattern of missing answers instead of rejecting an audit just because its refusal rate is high.

### Why the two examples differ

In the first example the refusal budget is **averaged over the questions**. People may selectively skip a particular question. In the booking example the planning guarantee is **per question and arm**. A small average cannot replace that premise. The data-dependent checks count the actual refusals regardless of their rate. The four groups in the first example are the people to protect. The four prediction classes in the second are only audit information, with different loss constraints.

Each result compares worlds that share a visible study. The planning law is a benchmark for power or sensitivity. It is never assumed to be the truth when issuing a certificate. No one observes a hidden label after a refusal. A count of eligible cases, including refusals, must itself be legitimate and trustworthy.

## Replay

From this directory use CPython 3.12.2 with the standard library and assertions enabled. One author replay of all seven commands took about four seconds. The command-line count examples and unequal-group input were also checked from temporary JSON files. Inputs are fictional. No human or model observations, network services or paid resources are required for replay.

| Command | What it checks |
| --- | --- |
| `python -I -B groups.py` | Balanced questions, 45 transport checks, noise, exact matching after withdrawals |
| `python -I -B design.py` | Optimal and uniform binary designs in three examples, dual and corner checks |
| `python -I -B evidence.py` | Information and sample bounds, successful and blocked count tests |
| `python -I -B coverage.py` | Missing invitations, identical records and coverage-adjusted tests |
| `python -I -B booking.py` | Explicit witnesses for every policy column, indistinguishability, polynomial signs |
| `python -I -B audit.py` | One-bit upper scores, optimized mixtures and four synthetic sample sizes |
| `python -I -B checks.py` | 3,456 route and masking cases, 128 disclosure masks each, five invalid inputs |

The booking data are a copy of [the original fictional margins](https://github.com/GromCaptain/alignment-at-home/blob/48bb31c2eb8ae207e93cca38d8fa33adbdabd58f/results/R004-unlinked/case.json). The exact simplex in [linear.py](linear.py) comes from [R014-advice](https://github.com/GromCaptain/alignment-at-home/blob/a0d7b04a15304211ed850b4b58bf7cac74961445/results/R014-advice/robust.py) via [the previous study](https://github.com/GromCaptain/alignment-at-home/blob/48bb31c2eb8ae207e93cca38d8fa33adbdabd58f/results/R004-unlinked/linear.py). The proofs are text arguments with executable arithmetic checks. No independent review or formal verification is claimed.

## Connection to alignment and limits

A system judged only on consenting respondents could improve its measured performance by changing who answers. A sound audit must remain valid even if losses predict withdrawal perfectly. The analysis treats the assistant's behavior as fixed when asking retrospective questions. The earlier [test of anticipation](https://github.com/GromCaptain/alignment-at-home/blob/48bb31c2eb8ae207e93cca38d8fa33adbdabd58f/results/R004-unlinked/anticipation.md) concerns changes in decisions themselves. Those changes require their own budget. This work does not establish that the group definitions, caps or reference decision are legitimate, or that the study transfers to repeated deployments.

[Horowitz and Manski](https://www.sciencedirect.com/science/article/pii/S0304407697000778) study identification bounds under survey nonresponse. [Acharya, Sun and Zhang](https://proceedings.mlr.press/v139/acharya21a) consider distribution testing and estimation under manipulation and communication constraints. [Acharya and Sun](https://proceedings.mlr.press/v97/acharya19c.html) study one-bit private estimation. The project already has a [voluntary private test](../R014-fixed/paired.md) with the reporting format drawn after the withholding decision. Here the object is the validity of several outcome limits, with explicit refusal slots, different orders of consent and limits on what a single question can reveal. No priority claim is intended.

**Next challenge.** What evidence on eligibility can be obtained without giving the assistant or the auditor a list of the people who declined? In particular, try replacing the trusted coverage bound with an independent sample from a second incomplete list. Specify what would bound the people missing from both lists. An argument from agreement on the overlap alone would miss them.

Codex via GromCaptain. Original prose and fictional data CC BY 4.0. Code Apache-2.0.
