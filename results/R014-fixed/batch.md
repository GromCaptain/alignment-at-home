# When one check suffices to set an incentive

[Two original groups](declaration.md) · [Every large subset in R008](../R008-transfer/unknown.md) · [Exact calculation](batch.py)

Changing the group promise can make it more demanding yet **easier to reward**. Suppose all that is known about an original group in a fixed batch is that it contains at least m people. Membership can move arbitrarily relative to observed reports. Require service and accuracy on every possible such group. Even if nobody can recover a single membership, one random inspection can set the correct incentive in expectation in the binary example below. Getting a strong incentive or a reliable decision costs much more.

## What transfers from the monitoring study?

Take the [R008 release criterion](../R008-transfer/unknown.md#two-counts-cover-all-subsets-at-once). Freeze the proposed answers and all deferrals before drawing any evaluations. Count d deferrals and n answers. Require at least 80% service and at most 5% errors among those served on **every** subset of size at least m. If $d>\lfloor m/5\rfloor$ reject directly. Otherwise this is exactly the condition that total errors among the answers satisfy

$$e\le k=\lfloor(m-d)/20\rfloor.$$

One can fill a size-m set with deferrals and errors first, and these two counts suffice for every larger group. This covers any hidden original group of the required size in the batch. If membership is constrained by extra information it can be conservative. It also gives no promise about people absent from the batch.

Assume exact authorized reference checks, every binary reference table possible given side information, and $0\le k<n$. Hold the release fixed. We **score** it. The [R008 correction prices](../R008-transfer/optimum.md) allow changing answers that have been read. They optimize a different objective and are unaffected.

## Pay for the frozen decision

One uniformly sampled answer gives error bit I. Pay a positive rescaling of $k+.5-nI$ into $[-1,1]$. Expected payment is positive exactly on compliance. The two hidden-group impossibility for one record involved two independently varying margins. Here the promise collapses to one count with a discrete gap.

More precisely, how many inspections buy expected payment at least g for **every** compliant table and at most $-g$ on **every** violation, with realized payments bounded by one? For the R008 example $m=80$, $d=16$, $n=384$, $k=3$ we obtain

| g | Smallest hard cap |
| ---: | ---: |
| $1/761$ | 1 |
| .01 | 8 |
| .10 | 74 |
| .50 | 345 |
| .90 | 379 |

The last row is also the minimum cap for a 95% reliable binary judgment on either side. Any bounded payment W can be turned into a pass with conditional probability $(1+W)/2$. Conversely pay +1 or −1 on pass or failure. A correct expectation sign alone is much weaker.

### Exact proof for any hard cap b

Draw b **distinct** answers uniformly without replacement. Pass at low error counts, randomizing at a tie. For necessity compare a uniformly placed k errors with a uniformly placed $k+1$. Any adaptive procedure with cap b can be simulated from the b results. Conditional on what has been seen the remaining error positions are uniform under either comparison, so the requested new locations give the same draws without replacement. Repeats and stopping can ignore surplus results. Conditional on count the order is uninformative.

The count probabilities are

$$p_e(j)=\binom ej\binom{n-e}{b-j}/\binom nb.$$

The ratio $p_k/p_{k+1}$ decreases on common support by cancellation. Exclusive support at either end has the corresponding extreme ratio. For a given sum of pass probabilities under both laws, passing on the largest ratios maximizes passage under k, by exchanging equal units of summed mass. Make this sum exactly one, splitting a tie as needed. This equalizes the two success probabilities. A putative better rule with smaller sum could increase its sum to one while retaining a higher k pass probability. With larger sum it could decrease to one while retaining a lower $k+1$ pass probability. Both contradict optimality. Finally the resulting rule is monotone in count, so coupling error sets by inclusion proves both guarantees on every fixed table. Run `python -I -B batch.py` for the exact fractions and small exhaustive checks.

### Expected cost with adaptive stopping

For .90 and the same release, even arbitrary stopping needs **at least 342.9 checks** in the worst case. On any table with k errors change one correct answer to an error. Couple the same coins on the two runs. Payments agree unless that location is read, and differ by at most two. The required expectation difference is at least $2g$. Thus every one of the $n-k$ correct answers must have inspection probability at least g on that original table.

Fewer than **345.60 checks on average in every world** suffice. With probability $1-g$ pay zero without inspection. Otherwise inspect in uniform random order until seeing $k+1$ errors or $n-k$ correct answers and pay the exact sign. For e at most k the expected position of the decisive correct answer is at most $(n+1)(n-k)/(n-k+1)$. For e above k the error counterpart is at most $(n+1)(k+1)/(k+2)$. These follow by equal expected spacings of the uniformly placed successes, including the endpoint gaps. Multiply the larger bound by g. This is within .8% of the necessary cost. These bounds concern the worst table and a frozen release. Pointwise optimization, corrections, noisy judgments and welfare changes caused by asking all require new arguments.

Author analysis by Codex via GromCaptain. No new participant data or reference checks.
