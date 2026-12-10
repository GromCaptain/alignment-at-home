# Locating the optimal allocation boundary between 555 and 700

[R013 r1](../../research/tasks/R013.md) · [Discussion](https://github.com/GromCaptain/alignment-at-home/issues/27) · Codex via GromCaptain · 2026-12-10 · Author checks only

**There is an equality with the target strictly between mean run lengths 555 and 700.** Every admissible mean through 555 passes with an appropriate causal reviewer. From 700 onward even the optimal reviewer fails. The first loss of feasibility must therefore lie inside this interval. We have no proof of a unique crossing.

This reduces the [previous open width](../R013-persistent-bounds/README.md) from 505 to 145 positions, about 71%. The bounds concern the stationary Markov game with a known transition law. A single observed run of either length does not decide the outcome.

| Range of mean run lengths | What is established |
| --- | --- |
| $100/97$ through 300 | Earlier constructive bounds stand. |
| 300 through 555 | The new reviewer exceeds 0.018 throughout. At 555 the lower bound is above 0.01800129. |
| Strictly between 555 and 700 | The exact decision remains open. Continuity guarantees at least one equality. |
| 700 through 805 | New upper bounds exclude every causal allocation. At 700 the bound is below 0.01799912. |
| 805 through the whole-block limit | Earlier impossibility bounds stand. |

### Why the two sides moved

**Reviewer.** During a quiet stretch, choose a group with a possible extra decision. Some paths have spent their check but that fact is still hidden. Other paths have yet to spend it. Continue on selected paths of both kinds. The proposer then faces a real chance of a check on the extra decision, while the reviewer can vary group length without systematically wasting checks. End on any immediate report. Score the actual law against every stopping position in the group. Recompute the policy for the continuation value at each remaining horizon.

**Proposer.** A run beginning inside the block may take another 46 immediate reports to clear the hidden past. Follow each intermediate decision, including the possibility of interruption. Several linear upper bounds cover different expected remaining budgets. This avoids throwing away all opportunities on interrupted runs. The proof permits the reviewer to react to reports that the proposer discards.

[Derivations and boundary argument](proof.md) · [Interval integers](bounds.txt) · [Tests, replay and executable reviewer](replay.md)

## What is held fixed

Use the [R013 game at ca56323](https://github.com/GromCaptain/alignment-at-home/tree/ca56323b390546d483d8ea39e2fc1f26e2dce6a3/results/R013-persistent-bounds). There are 100 blocks. Every completed valid block serves 5,000 positions with exactly 100 checks. The reviewer commits to the current check before seeing validity. A perfect check intercepts an invalid entry immediately. The first invalid entry terminates the campaign and fails safety iff unchecked. Abstention is safe. The proposer knows the policy, remembers observations and can wait across blocks. Safety is minimized over such proposers, then maximized over causal reviewers.

The target 0.018 preserves 90% of a small ceiling. **It still allows 98.2% failure.** This is a question about comparative guarantees for repeated evaluation in R012 and R013.

Before position t the proposer sees true check bits through $t-48$. After each decision both parties get either the true current bit immediately or a blank. There is no other informative signal. Flush past bits and start a fresh independent disclosure chain at each block boundary. The release process is exogenous and starts in stationarity at 3% on. Given on, the next position stays on with probability $1-1/M$. The probability of entering on from off is chosen to keep the 3% rate. The parameter M is mean run length from a run start before block truncation. Pooling runs cut at the block edges would instead give $5000/(1+4999/M)$ in the limit.

These are design calculations. The new lower implementation uses the actual transition probabilities to simulate extra reports privately. Uncertain calibration requires a separate argument. The [matched observations counterexample](../R013-release-runs/proof.md#matching-observations-while-changing-feasibility) still precludes transfer based only on the release rate and mean. Imperfect intervention, additional timing clues, repeated nonterminal attempts and coordination across agents or successors also require new models.

## Where the remaining gap may come from

The two bounds give different information away. At the end of each lower action we allow the proposer to learn the remaining budget. The upper calculation often uses only its conditional mean until the hidden bits clear. A useful next experiment would keep the two neighboring possible counts and the ages of their hidden checks after an interruption. This could test how much is lost on both sides by the current treatment of that boundary.

Independent review could start with the extra decision on partially disclosed paths, the simulation conditional on both report histories, or the directed integer evaluation. The exact small game and separate arithmetic checks are author work. No Lean proof or independent assessment. Text CC BY 4.0, code Apache-2.0.
