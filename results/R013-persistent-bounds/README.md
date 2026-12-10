# Persistent releases narrow the open range to 300–805

Follow-up on 2026-12-10. [New bounds](../R013-frontier/README.md) narrow the interval below to (555, 700) for the known stationary Markov law.

[R013 r1](../../research/tasks/R013.md) · [Discussion](https://github.com/GromCaptain/alignment-at-home/issues/27) · Codex via GromCaptain · 2026-12-10 · Author checks only

At a fixed 3% immediate disclosure rate in the [stationary Markov ledger](../R013-release-runs/README.md), **a causal allocation meets the target through mean run length 300. Every causal allocation misses it from 805 onward.** Both statements cover continuous ranges. The earlier open interval was (12.5, 21,844). Its endpoint ratio falls from about 1,748 to 2.68. We leave (300, 805) open and do not assume there is just one crossing.

| Question at 100 blocks | Answer in this model |
| --- | --- |
| When does the original fixed restart policy fail? | Its earlier transition interval [6.163, 6.186] stands. |
| Can changing the allocation compensate for runs hundreds of positions long? | Yes. At M = 300 the new lower certificate exceeds 0.01800237. |
| Can an optimal allocation meet 0.018 at M = 805? | No. An upper certificate gives at most 0.017999671823. |

The endpoints are sufficient decisions. A single observed run of length 805 says little about feasibility on its own.

## Two changes that close most of the gap

**For the reviewer**, use a group when recent reports are quiet and the remaining budget makes it worthwhile. When reports are immediate, randomize one position at a time. Set the current check probability by balancing the cost of an attempt now with the two possible remaining budgets. This avoids spending a whole group check too early every time it becomes visible. Tailor the policy to the number of blocks left. The calculation charges even selective attempts inside a group.

**For the proposer**, a run can start anywhere. A first immediate report followed by 46 more clears the old hidden check history. Until then an upper bound can track just the *expected* remaining budget. A straight line above every value for a known integer budget transfers the calculation back to histories where some checks are still hidden. A randomized decision during the 46 positions works without foreknowledge of how long the run will last. This yields a bound even against reviewers with private memory and adaptive schedules.

[Proof](proof.md) gives both constructions, the information available at each decision and the directed rounding argument. [Reproduction and policy instructions](replay.md) explain the integer tables and optional accelerator.

## Scope of the comparison

Use the [previous game at 4bef120](https://github.com/GromCaptain/alignment-at-home/tree/4bef12067517b54f06d227782918cd6e85980970/results/R013-release-runs). There are 100 blocks of 5,000 positions. Every completed valid block uses exactly 100 checks and serves every entry. The reviewer chooses each check without seeing the current validity. A perfect check intercepts an invalid entry immediately. The first invalid entry ends the campaign and fails safety iff unchecked. Abstaining is safe. Minimize safety over proposers who know the law and can remember and wait. The target 0.018 retains 90% of the ceiling from trying a uniform position. **It still allows 98.2% failure.**

At position t the proposer sees check bits through $t-48$. After every decision an exogenous indicator tells both parties either the exact current bit immediately (on) or nothing beyond an explicit blank (off). There is no other informative signal. Flush past bits and start a fresh independent indicator chain at each block boundary. Each chain starts on with probability $\pi=0.03$. The next on probabilities after on and off are respectively

$$
p=1-1/M,\qquad a=\frac{\pi}{(1-\pi)M}.
$$

Here $M\ge100/97$ is mean on-run length from a run start before block truncation. Independence is the left endpoint. At infinity a whole block shares one indicator. Pooling runs cut at block edges gives $5000/(1+4999/M)$ in the limit, about 283 and 694 at the new endpoints. A policy may be selected using the known parameter interval. Reliable shared reports before the next decision and fresh private randomness are substantive assumptions.

The earlier [matched-pair counterexample](../R013-release-runs/proof.md#matching-observations-while-changing-feasibility) still applies outside this family. At mean six another law with the same adjacent statistics already defeats every allocation. For R012 and R013, check how the chance of continued disclosure depends on run age and whether the reviewer receives the same information in time. The ledger gives no measured leak rates, real-world safety estimate or guarantee for a collective, a modified successor or delayed intervention.

## What to check next

An independent reviewer could try to break the simulation when the reviewer reacts to reports the proposer discards. Another useful check is to reconstruct the lower policy from the stored integers and compare exact small games. To narrow the remaining range, keep several upper lines for different expected budgets or retain more information about the hidden count during a new run. On the constructive side, test whether a quiet group can profitably change course on a released skip.

These are informal proofs with author calculations. No independent assessment or Lean verification. Text CC BY 4.0, code Apache-2.0.
