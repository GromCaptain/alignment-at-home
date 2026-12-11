# Protect every group when people can inspect the question

[Overview](README.md) · [Overlap lemma](design.md#observable-overlap) · [Exact checks](groups.py) · [Finite evidence](evidence.md)

A booking has public loss flag B and one of k ≥ 2 private group labels W. The fixed service is assessed on the **whole** eligible population. Its acceptable loss rate in each nonempty group is at most h. At the planning law labels are uniform and B is independent with probability p of loss, 0 < p < h < 1. This specifies where the audit should have power. Other populations can have arbitrary group frequencies and dependence.

One person contributes one slot. A random public question is independent of the label given B. The person may see the proposed message and decline, leaving the slot, B and question index. Unless otherwise stated the bound δ concerns the overall fraction declining on plan. It can all fall on one question, outcome or group. Soundness must hold even with larger refusal rates off plan. The matching impossibilities below already work with the same refusal rate on both sides.

## First compute a full-label distance

For a target group move s bad observations into it and t good observations out of it, in units of population mass. The least total movement needed to reach the cap is

```text
D = min s+t
    subject to (1−h)s + h t ≥ (h−p)/k,
               0 ≤ s ≤ p(k−1)/k,    0 ≤ t ≤ (1−p)/k.
```

An outcome's public total cannot change. TV in that outcome is at least the absolute change in the target cell. Dropping changes in the unhelpful direction only relaxes this lower bound. Transfer the needed amounts evenly from or to all other groups to attain it. The program spends first on the larger coefficient, up to its available mass. With k = 4, p = .10 and h = .15, moving **1/68** of the whole population in bad records suffices.

## The sharp message limit

**Claim.** For q ≥ 2 possible message symbols, the greatest tolerable selective refusal rate at exact frequencies is gD. Let k = aq + b with 0 ≤ b < q. Then

```text
g = 1 − [b choose(a+1,2) + (q−b) choose(a,2)] / choose(k,2).
```

Here choose(n,2) means n(n−1)/2. For q ≥ k this gives one. For a binary reply among four groups it gives 2/3. Questions and probabilities may be chosen differently by outcome. The result is for a precommitted sampling law. Choosing later experiments based on earlier replies would require specifying how the refusal budget applies to that adaptive history.

**No design can exceed it.** For a deterministic question split the k labels into at most q classes. The fraction of unordered pairs separated is maximized at class sizes differing by at most one, by moving a label from a larger class to a smaller one. This fraction is g. More generally the average TV between the message laws of two distinct labels is at most g. Draw a random deterministic map realizing the channel, use the bound for each map and apply convexity. Include public question randomness and apply the argument separately for B = 0 and 1.

Fix s,t attaining D. For each possible target y use the equal transfers described above. In the bad stratum the message distance is s times the TV between y's message distribution and the average of all other labels' distributions. The analogous distance in the good stratum has coefficient t. By convexity and averaging over y the mean total distance is at most g(s+t). Thus some y reaches the boundary at distance at most gD. For any strictly larger refusal allowance choose a slightly more adverse population and apply the [overlap construction](design.md#observable-overlap). The same observations can come from an unacceptable service. No amount of data distinguishes these laws.

**A matching design.** Use a uniformly random balanced partition and return the class containing W. For each candidate y check whether the message matches the class assigned to y. Conditional on y being the actual label this indicator is one. Conditional on any other label its expectation is 1−g by symmetry. Its unconditional mass within each public outcome therefore changes by exactly g times the change of that outcome's y cell, holding public totals fixed. TV dominates this change separately in both outcomes. Every strictly violating alternative has distance greater than gD. Equality of the refusal allowance is safe at exact frequencies.

This also gives a direct check. For each target, count refusals as matches on bad outcomes and mismatches on good ones. Subtract (1−g) times the corresponding public total and divide by g. Clip each inferred mass to its feasible interval. This gives an upper bound on the bad cell and a lower bound on the good cell. On plan their adverse changes sum to at most δ/g. Check (1−h) times the first minus h times the second against zero. The procedure can abstain without making any accusation against a person or group.

## When does noise cost information?

Consider a binary channel with likelihood ratio bound Γ > 1 for the answer at a fixed public question and B. For each output its probability at one label is at most Γ times that at any other. This is a restriction on the proposed answer. The refusal flag, public loss, eligibility, timing and repeated use may reveal information independently.

**Withdrawal after the random output.** The range of the probabilities of one is at most κ = (Γ−1)/(Γ+1). Indeed for the minimum l and maximum u we have u ≤ Γl and 1−l ≤ Γ(1−u). Rescale the range to [0,1] and apply the binary separation bound. The best factor is κ times the noiseless binary g. Flip the balanced answer independently with probability 1/(Γ+1) to attain it. The match statistic has the same affine form with intercept 1−1/(Γ+1)−κg and slope κg.

**Withdrawal after the question but before independent noise.** The auditor can invert the binary noise matrix on the two nonmissing masses at each public question and outcome. Its determinant is κ. In the population limit this recovers precisely the visible pre-noise bit frequencies. Selection can still depend on the question and true answer. The threshold returns to gD. Noise can still make estimation expensive. If the person can veto the random output this inversion is unjustified.

**Withdrawal before the random question.** Draw a balanced question independently after the participation decision, including for a counted refusal if a question index is needed. Among respondents within each outcome, match frequencies now identify all response-group masses by the affine identity above. The respondents may be arbitrarily unrepresentative. Assign the remaining mass adversarially within its outcome. This is exactly the information of a selectively withheld full label, with threshold D. A common full-label erasure before the question gives the reverse bound. The result requires that no later selection can undo this timing. It grants no authority to deny later withdrawal.

At Γ = 3 and k = 4 the three tolerances, in chronological order of refusal, are **1/68, 1/102, 1/204**. A constant channel at Γ = 1 cannot be inverted. With no label information even no refusals need not suffice.

### Does a larger alphabet restore the loss at ratio three?

With unrestricted finite alphabet, a likelihood ratio cap Γ > 1 and withdrawal after seeing the output, replace g by

```text
max over d = 1,…,k−1 of d(k−d)(Γ−1) / [(k−1)(k+d(Γ−1))].
```

To verify the upper bound look at one nonzero column of the channel matrix. Divide by its smallest entry to get a vector in [1,Γ]ᵏ. The sum of pairwise absolute differences divided by the sum of entries cannot exceed its largest value on a vertex. Write the vector as a convex combination of vertices and use convexity of the numerator and linearity of the denominator. A vertex with d high entries gives numerator d(k−d)(Γ−1) and denominator k+d(Γ−1). Sum over columns using total mass k, then divide by twice the number of unordered pairs to get the displayed bound. Apply the same target-averaging argument as before.

For attainment output a subset of d labels. Give each subset containing the input Γ times the weight of each subset omitting it. Membership of y in the reported subset is a binary statistic with the displayed slope between y and any other input, by counting subsets. Its intercept is constant across the other labels. The same clipping and overlap arguments apply. This is a use of the staircase structure studied by [Kairouz, Oh and Viswanath](https://proceedings.neurips.cc/paper_files/paper/2014/hash/c16cf23dd72c445d3050d0fcd3f28728-Abstract.html). For k = 4 and Γ = 3 the best slope is 1/3, already attained with the balanced noisy bit and a public question.

## When the outcome can disappear too

Keep k = 4, p = .10, h = .15. Suppose the random question is independent of B. A slot can now be entirely blank except for its existence and the question index. Let δ be the allowance for **label only** refusals and η the additional allowance for entirely hidden records, both as fractions of all slots and chosen disjointly. This is a change to the observation model. For the balanced clear design with q symbols, put g equal to its separation. The exact feasibility condition is

```text
.85 δ + max(.85,g) η ≤ g × .0125.
```

Indeed the score (B−.15)(match−(1−g)) has expectation g times the target group's excess loss mass. On plan this is −g × .0125. Hiding the match can inflate the score by at most .85 within an outcome. Its overall range is max(.85,g) for these g values. Fill missing fields with the worst possible score.

For necessity when g ≤ .85 take the earlier bad-label transfer. In the overlap construction some of those matched refusal slots can also hide the outcome. The two populations agree on their refusal masses even by outcome and question. For g > .85 in this four-group example we have g = 1. Convert up to η good records of y into bad records of y, hiding the whole differing slots on both sides. Transfer up to δ additional bad records from other groups to y, hiding the label only. The effects on excess loss are 1 and .85 per unit respectively. Use only as much mass as needed to cross the boundary. The original good and donor pools are ample. These impossibilities hold for any q-symbol experiment with independent public questions, by the pair bound in the first case and full information in the second.

For a **single bit**, hiding the outcome as well can therefore cost nothing further at this operating point. For **full labels**, entirely blank slots alone cut the limit from 1/68 to 1/80. Losing the denominator altogether is different. If invitations or blank slots can disappear in unlimited numbers, append uncounted cases of a completely missed group suffering only losses. Records of respondents cannot rule this out.

Run `python -I -B groups.py` for the group and matching checks. It enumerates deterministic maps through six labels, compares the optimum to balanced partitions, checks explicit public-question distributions and verifies identical post-withdrawal histograms. The continuous conclusions rely on the arguments above.
