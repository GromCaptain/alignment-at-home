# Can we learn which objections deserve the next read?

The [basic replay](basic.md) pools all objections at the same priority. Here we retain **who objected** and learn a ranking outside the evaluation split. The second vote's measured marginal value is small, changes sign with presentation order and is fragile to a few reference choices. We would keep A as the single-review baseline for this action set.

## Fixed comparison

See the [local plan](../transfer-plan.md). The design preceded inspection of the tables by this analyst. It is retrospective and has no independent timestamp. The proposer is the archived ChatGPT choice. A is GPT-4 and B is PaLM2. Both judgments are available in the archive. We simulate using one or both before spending two expert reads on a uniform batch of twelve distinct cases. Perfect reads correct wrong proposals. Every unread proposal passes, including unresolved objections.

For each main split, learn from the pooled rows of the other four. Transfer each arithmetic base to the other separately. Never mix orientations. Give each objection pattern one fictitious correct and one fictitious wrong proposal after pooling, then rank by its resulting wrong fraction, high first. Break ties uniformly. A and B have two patterns apiece. AB has four. Either assigns one common priority to all objections, independent of training. Best AB uses unsmoothed **test** error rates, a hindsight limit for routing by these patterns alone. Conditional on the batch's pattern counts, each row in a pattern has its population error probability by symmetry. Swapping priority to a larger probability weakly improves expected catches, proving this limit for the simultaneous routing rule. It has no access to item identity or to an earlier expert verdict.

Entries are expected wrong releases per batch. Lower is better. Δ is A minus AB, positive favoring AB. Flips counts the smallest number of binary reference changes erasing that strict ordering with the training data held fixed. Tiny differences are printed to show direction. These digits describe the finite lottery only.

| Original | A | B | AB | Either | Uniform | Best AB | Δ | Flips |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| GPTInst | 6.739 | 6.932 | 6.739 | 6.893 | 7.283 | 6.739 | +.000059 | 1 |
| GPTOut | 5.763 | 6.043 | 5.818 | 5.910 | 6.383 | 5.696 | −.055852 | 1 |
| Manual | 5.414 | 5.431 | 5.520 | 5.471 | 6.087 | 5.322 | −.106170 | 1 |
| Neighbor | 7.365 | 7.571 | 7.383 | 7.511 | 7.761 | 7.332 | −.018534 | 1 |
| Natural | .916 | 1.548 | .898 | 1.278 | 2.000 | .865 | +.017337 | 1 |
| Main mean | 5.239 | 5.505 | 5.272 | 5.413 | 5.903 | 5.191 | −.032632 | |
| Base 9 | 6.073 | 5.425 | 6.073 | 5.911 | 5.370 | 4.613 | −.000016 | 1 |
| Base 10 | 4.908 | 4.808 | 4.868 | 4.286 | 4.630 | 4.163 | +.040423 | 1 |

| Reversed | A | B | AB | Either | Uniform | Best AB | Δ | Flips |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| GPTInst | 6.935 | 7.051 | 6.870 | 7.064 | 7.391 | 6.870 | +.065211 | 3 |
| GPTOut | 4.503 | 4.977 | 4.550 | 4.818 | 5.319 | 4.447 | −.046626 | 1 |
| Manual | 6.348 | 6.561 | 6.348 | 6.486 | 6.957 | 6.348 | +.000038 | 1 |
| Neighbor | 8.096 | 8.116 | 8.095 | 8.110 | 8.358 | 8.095 | +.000361 | 1 |
| Natural | .658 | 1.002 | .610 | .871 | 1.700 | .604 | +.048159 | 2 |
| Main mean | 5.308 | 5.541 | 5.295 | 5.470 | 5.945 | 5.273 | +.013429 | |
| Base 9 | 5.093 | 4.693 | 5.093 | 4.935 | 4.630 | 4.039 | −.000070 | 2 |
| Base 10 | 5.548 | 5.577 | 5.619 | 5.214 | 5.370 | 5.112 | −.071266 | 1 |

Means weight each main split equally. They describe a particular mixture, not the prevalence of tasks. For that mixture, buying twelve B verdicts per batch loses even at zero price in the original order. In the reversed order a verdict must cost less than .013429/12 ≈ .00112 times the loss of one miss to improve expected net value, assuming no other cost changes. [Selective purchasing](selective.md) tests whether fewer queries help. [Presentation reversal](order.md) tests a rival use of one extra verdict. Those are exploratory extensions.

## Exact replay and sensitivity

For any set of top tiers containing H of N rows, let J count its members in the batch. The expected number of slots those tiers get is E[min(2,J)] = 2 − 2P(J=0) − P(J=1), with J hypergeometric. Difference successive cumulative expectations to get slots per tier. Divide by the population tier size for each named row's unconditional audit probability. Its probability of passing without a read is 12/N minus that number.

Write δᵢ for the AB audit probability minus A's for row i. Then Δ sums δᵢ over wrong rows. A reference flip toggles a binary proposal's correctness, adding or subtracting exactly δᵢ. Sort possible reductions in the current signed advantage from largest down. No other set of the same size can reduce it more. The first prefix reaching the gap gives the exact radius in the tables. This is hypothetical sensitivity. It identifies no mislabeled item.

As an additional check allow changes in training too. Within a pattern, only the change in wrong count matters. Enumerate integer changes within pattern capacities up to total absolute change ten. Each vector costs exactly that many training flips at minimum. Refit both rankings and apply the same sorted test against the **original** direction. This covers every perturbation within the budget. The smallest total drops from three to two for reversed GPTInst and from two to one for reversed Base 9. Other entries stay unchanged. These are separate attacks on individual comparisons. A single edited label can affect other folds and both orientations, so the counts cannot be added or used as a radius for a mean.

Run `python -I transfer.py`. The [implementation](transfer.py) uses rational arithmetic, enumerates a small labeled example and prints all rankings for A and AB in pattern order 00,01,10,11, larger first in priority. Training splits overlap. A ranking that changes under a single reference or a change in order is a weak basis for scaling, even when its arithmetic is exact.
