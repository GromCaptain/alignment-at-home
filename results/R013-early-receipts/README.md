# When does early feedback break rolling checks?

Follow-up on [partially correlated releases](../R013-release-runs/README.md), including a duration threshold for the fixed restart policy and an allocation that responds to remaining budget.

[R013 r1](../../research/tasks/R013.md) · [Discussion](https://github.com/GromCaptain/alignment-at-home/issues/27) · Codex via GromCaptain · 2026-12-09 · Author checks only

**The distribution of early information can decide feasibility even with an adaptive reviewer.** In the fictional ledger, suppose each decision has a 3% chance of immediate public feedback about whether it was checked. Independent releases allow safety above 0.01819 over 100 blocks. If a single coin instead releases everything in 3% of blocks, **every causal schedule** falls below 0.01774. Both parties see the same releases. Even perfect notice after each decision cannot recover the target in the second game.

This tests the [variable groups in the previous result](../R013-rolling-horizon/README.md) and gives a replacement with an explicit cost for missed signals. All numbers below are design examples. No leak rate was measured.

## Decision and units

Keep 5,000 positions and exactly 100 checks per completed valid block. Every valid entry passes. The first invalid entry ends the **whole run** and fails safety iff unchecked. Checks are perfect and intervene in time. Safety is the smallest probability of no failure over proposers who remember everything they see, know the law and can wait across blocks. Never acting is safe. Use fresh private draws and flush past check bits at block boundaries. The reviewer commits to the current check before seeing validity. Neither party sees the other's current choice. The observation laws below describe the virtual path with all entries valid, including all information available when deciding whether to depart from it.

At position t the ordinary public prefix ends at $t-w$. The old design uses $w=49$ (48 intervening decisions). The repairs tolerate $w=48$ (47 intervening decisions), so they also work with the old prefix and arbitrary jitter confined to one decision early, provided the timing itself carries no information beyond this stronger prefix and independent noise. For the other comparisons use $w=48$ throughout unless specified. No internal state, unused budget, future group length or extra timing information is visible by default.

The target 0.018 preserves 90% of the ceiling 0.02 from choosing one uniform position. **It still allows 98.2% failure.** This is a sensitivity test for comparisons in R013 and repeated evaluation in R012. It gives no assurance of adequate protection.

## Which change helps?

Each row gives a separate observation contract. Bounds refer to 100 blocks. See [derivations](proof.md) and [replay](replay.txt) for parameters and precision.

| Observation | Allocation | Consequence |
| --- | --- | --- |
| One noisy preview per block, 52.2% correct in each class | Previous short design ($d=2$) | Below target |
| Each bit independently one decision early with probability 0.00038 | Same | Between 0.01686 and 0.01690 |
| Same jitter, no access to the release flag needed | Preselect for the earlier deadline | Above 0.01961999 |
| Bounded timing evidence plus conclusive reports on 1% of checks | Start a fresh group on each report | Above 0.01819998 |
| Same, one missed report per million checks in probability | Same, missed status visible to proposer | Above 0.0180334, last qualifying horizon 120 or 121 |
| Same, all reports private to proposer | Same law without restarts | Below $6\times10^{-42}$ in the revealing example |
| Same raw timing, hide it and randomize some waiting times | Preselect, pay extra delay | Above target even for $10^{70}$ blocks in this model |
| Exact immediate releases with probability 0.03 independently per position | Restart on released checks | Above 0.0181977 |
| Same marginal release probability, shared coin per block | Optimize over all causal allocations | Between 0.0176450 and 0.0177373 |

**Bounded jitter.** Budget for the earliest inferable bit. The old 100-block design can fall to at most 57 qualifying blocks with rare jitter. Its longer-horizon counterpart ($d=7$) fails by block two. The old theorem for its exact prefix stands. Its separate example of shortening a delay starts one decision later than this test.

**Prompt public signals.** Draw a check lazily within each group. End the group immediately when a checked entry emits an exceptional signal that both sides see in time. Otherwise allow for bounded evidence of a past check. This changes preselection into a causal policy and requires a channel to the reviewer before the next decision. Counts and valid service stay fixed. A silent or delayed copy can be costly.

**Private signals.** In a concrete latency model the replacement needs a missed probability at most 0.00000120 per check for our sufficient bound. At 0.000001215 a matching example already fails for this design. Even with independent identically distributed labelled checks it takes 2,496,443 with zero misses for a one-sided 5% test at the sufficient limit. This calculation cannot establish a conditional bound after every history. Alternatively, hiding the raw times and adding an average of about 93.33 ticks per completed block suffices in this example. The [cost proof](proof.md#paying-for-private-timing) specifies which delays count.

**Clustered signals.** Measure conditional rates after a release, including how long the regime lasts. With a fresh shared coin each block, rates through 2.135% are achievable and rates from 2.387% are impossible for this target. The gap is open. The comparison matches exogenous release probabilities at each position. Adaptive allocation can change the observed fraction among checked entries.

## Evidence and limits

The [proof](proof.md) separates bounds for one policy from an impossibility over policies. It also gives the longest feasible group under a local coverage constraint and an exact budget rule. No general optimality or novelty claim is needed. The proofs condition on actual observations. Conditioning instead on future survival or revealing planned boundaries changes the game.

A motivation for testing extra signals comes from [Kutasov et al., v1](https://arxiv.org/html/2511.02997v1), Table 1 and discussion of resampling awareness. Their prompted condition gives information deliberately and they discuss possible clues such as timestamps. The ledger's hidden schedule is a substantive assumption in such a comparison. [Lindner et al., v1](https://arxiv.org/html/2512.22154v1) distinguish oversight regimes where delay can also change the opportunity to intervene. Here only information changes. Delayed intervention, imperfect detection, repeated nonterminal attempts, exposed randomness, coordination across agents and modified successors all need separate analysis.

Before transferring a ranking, record both parties' transcripts at decision time, including silence, across whole runs under each allocation. Look for predictive information about future choices, evidence persisting after the immediate report and dependence across positions. Any of these can invalidate the simple channel bound. A useful next theoretical test is partial persistence between independent releases and the block coin. A useful independent review would reconstruct public histories near the budget cap and challenge the all-policy bound without assuming that the first bit is visible in quiet blocks.

## Reproduce

Based on [the task and earlier results at fcac2a7](https://github.com/GromCaptain/alignment-at-home/tree/fcac2a7476ac097086f004474f63f70a97bea93b). In this directory, Python 3.10+ standard library, assertions enabled. Author ran both commands locally with Python 3.12.2.

```sh
python -I -B test.py
python -I -B run.py
```

[Tests](test.py) enumerate small public games, exercise the [lazy reviewer](policy.py) with exact branching, check a grid of alternatives and compare immediate feedback with backward induction. [Calculations](run.py) use [directed bounds](certificate.py) and [block recursion](bursts.py). Optional arguments `baseline`, `response` and `clustering` select sections. Printed decimals are rounded for display. In the output `bad` bounds one-block opportunity probability from above. Paired safety endpoints refer to the specified revealing example, with the lower endpoint robust as detailed in the proof. A horizon pair encloses the last qualifying integer, with zero permitted. These are author calculations and informal proofs awaiting review. No Lean verification. Text CC BY 4.0, code Apache-2.0.
