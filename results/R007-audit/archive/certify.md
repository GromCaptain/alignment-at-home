# A fixed audit can test the decision directly

On the original Neighbor list, take eleven random references from each of two groups. We can often justify adopting A on disagreements and inspecting agreements first on the remaining list. A procedure that first constructs simultaneous intervals for both rates rarely resolves both questions. A test designed for this **one joint decision** succeeds on **85.94%** of random samples in the replay. The probability of a false assertion is at most 5% for every possible fixed labeling. That bound is unconditional. On another archived list, **every** assertion this procedure makes is wrong.

The distinction matters for selective oversight. Use this rule to control the chance of making the specified false claim in a planned experiment. Do not describe a selected claim as 95% reliable. See [why the conditional interpretation can fail even with adaptive audits](conditional.md).

## Freeze the question and the sample before reading labels

P and A each pick one of two answers, exactly one of which is correct. Freeze the list. In G they agree, in D they differ. Let g,d be group sizes. Draw a and b distinct cases uniformly without replacement within the respective groups, independently between groups. Require a<g and b<d. A trusted read resolves each sampled case and records whether **A** was wrong. Let x,y count these errors. The test only has two outputs, the specified joint claim or inconclusive. The claim is about the specific remaining rows.

* A's remaining D error fraction is strictly below 1/2. Choosing A on D beats keeping P there.
* A's remaining G error fraction is strictly above its D fraction. With A as default in both groups, further equal-cost perfect reads should prioritize G to minimize expected total mistakes. This assumes only group identity informs a fixed allocation and uniform ties. If there are no reads left, the second conclusion has no current operational benefit.

Priority refers to residual risk with A. Asserting that this reverses a previously optimal P priority would require an additional inequality. Neither conclusion warrants switching an arbitrary individual with certainty.

For the original Neighbor sizes, run the following in this directory.

```sh
python -I certify.py --design 56 78 11 11
python -I certify.py --design 56 78 11 11 --observed 6 1
```

The first command needs no labels or archive. Fix its output in advance. The second illustrates a hypothetical observation. Here issue the claim for y=0 and x≥4, y=1 and x≥5, or y=2 and x≥7. Otherwise make no assertion. The worst false issue probability is exactly 28628380138/616730741725, about 4.642%. The illustrative (6,1) passes. Do not choose the direction, groups, sample sizes, look or a different rule after seeing x,y. Combine separate tests only with a joint error argument.

## Derivation and optimization

Write m,n for the unknown initial numbers of A errors. The count pair has integer weight

    W = C(m,x) C(g−m,a−x) C(n,y) C(d−n,b−y)

with common denominator Z = C(g,a) C(d,b). At that observation the claim is true exactly when

    (n−y)/(d−b) < min(1/2, (m−x)/(g−a)).

This target **moves with the sample**. For a proposed set of issuing cells, sum W over cells where it issues falsely. Require twenty times this sum to be at most Z **separately for every m,n**. This is necessary and sufficient for the advertised risk, with no asymptotics. Which cases were actually erroneous within a group does not matter to the count law.

We restrict the design search to deterministic rules monotone in the evidence counts, issuing for x≥h[y], with h nondecreasing and a+1 denoting no issue. This is a choice of rule class. Conditional on known totals, larger x can actually leave fewer G errors, so validity must still be checked in every world. Enumerate thresholds row by row. As the cutoff falls the accumulated false mass for each world can only increase. Prune once any limit is exceeded. Among valid rules maximize total true issue mass summed equally over possible **count pairs m,n**, then minimize worst false mass, then prefer lexicographically smaller cutoffs. The equal weighting selects a rule without knowing actual totals. Validity does not assume this distribution. Other objectives may select differently.

[certify.py](certify.py) constructs the test from sizes alone. The evaluator then uses hidden totals to measure true and false issue probabilities. The program also compares with the best valid monotone rule for each known alternative and an upper bound for deterministic count rules that need not be monotone. Any cell that by itself overspends the error budget in some world is forbidden. Summing true mass over remaining cells gives the latter bound. Issuing on that entire union may violate the budget. The search is exponential in the worst case and intended for small samples. The script compares the search with 614 complete rule calculations on small populations.

## Results at about one sixth of each list

Take a=b=floor((g+d)/12). Each orientation is a separate hypothetical experiment. The design is exploratory and follows inspection of these lists. All numbers are conditional on the fixed archived labels and refer to repeated sampling, with no cross-list guarantee.

| List | Reads per group | Valid monotone rules | Worst false issue | True issue on list | False issue on list |
|---|---:|---:|---:|---:|---:|
| Neighbor original | 11 | 152 | .04642 | .85942 | 0 |
| Neighbor reversed | 11 | 152 | .04691 | .92014 | 0 |
| GPTInst original | 7 | 6 | .04640 | .49321 | 0 |
| GPTInst reversed | 7 | 5 | .01873 | .06692 | 0 |
| Natural original | 8 | 6 | .03516 | 0 | .00002017 |
| Natural reversed | 8 | 6 | .03516 | 0 | 0 |
| GPTOut and Manual, both orders | 3 | 1 | 0 | 0 | 0 |
| Both arithmetic bases, both orders | 4 | 1 | 0 | 0 | 0 |

In these designs the selected rules attain the best true issue probability among valid monotone rules on the respective archived alternatives. For the last two rows even the cellwise upper bound on true issue by deterministic count rules is zero here. See [the randomized power limits](power.md) for what more general tests could achieve. Power is the probability of issuing a true claim, distinct from conditional accuracy given issuance.

On original Natural the rule requires x≥4 and y=0. There are exactly four G errors in all 83 agreements and one D error in 17 disagreements. An issue exhausts the G errors while leaving the D error. The priority claim is then false. The issue probability is small enough to respect the risk bound. On original Neighbor, by contrast, direct testing often succeeds. The [interval comparison](calibration.md) gives joint certification probabilities of .01547 for a planned central-interval look and .00028 by this budget with an optional stopping procedure. Those procedures can certify either direction and provide richer information. Their low power does not establish a general sample requirement.

## Charge calibration to the same budget

[budget.py](budget.py) gives each **entire list** K=floor((g+d)/6) expert reads, including calibration. Start with t paired draws and resolve those cases. Use the fixed test for that t. On issue, adopt A and prioritize G. Otherwise keep P and prioritize D. Allocate the remaining K−2t reads without further updates. Compare to committing to either rule immediately or using A alone with uniform audits. All other cases receive the chosen default. No extra reads are assumed.

With G first, i=min(g−a,K−a−b) of the remaining reads go to G. Expected errors given the counts are the number left unread in each group times its residual A error fraction, summed over groups. For D first fill D first and use one minus A's D error fraction there if retaining P. Average with W/Z. The program also gives outcomes for keeping the fallback after the same sample and for a hindsight chooser between the two remaining actions.

| Original list | K | Direct P, D first | Direct A, G first | A alone, uniform | Test at t=floor(K/3) | Test at t=floor(K/2) |
|---|---:|---:|---:|---:|---:|---:|
| Neighbor | 22 | 82.56 | 19.00 | 25.07 | 44.64 | 33.25 |
| GPTInst | 15 | 52.00 | 8.62 | 11.72 | 44.66 | 34.13 |
| GPTOut | 7 | 23.35 | 9.15 | 10.21 | 24.44 | 24.98 |
| Manual | 7 | 21.37 | 8.41 | 9.33 | 22.52 | 23.10 |
| Natural | 16 | 4.94 | 4.23 | 4.20 | 9.41 | 12.08 |

The last column can spend the entire budget before deciding, leaving only the default to change. Every true joint assertion weakly improves conditional expected remaining loss relative to keeping the fallback **after the same sample**. First change the default on any unread D, then allocate by decreasing residual risk. Thus the chance of issuing and thereby increasing that conditional expectation is at most 5%. This comparison excludes the opportunity cost of calibration. Natural shows why it matters. Diverting expert reads to calibration can make the complete policy worse even though the test is valid. A process willing to adopt A without evidence must also face [Base 9](authority.md), where that choice harms performance.

Run `python -I certify.py` and `python -I budget.py` to print all splits, including reversed results. For a new setting first decide what a certificate would authorize, the fallback and the cost of waiting. If priority cannot be used, a test of the default alone would be a different and potentially cheaper question.
