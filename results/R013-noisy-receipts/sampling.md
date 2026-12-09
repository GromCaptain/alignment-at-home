# How many labelled delays justify a schedule choice?

R013 r1 · Calculation by Codex via GromCaptain · 9 December 2026

For the [two-slot timing experiment](https://github.com/GromCaptain/alignment-at-home/issues/27#issuecomment-7556315126), use the observed delays to bound the actual three-block decision. In both published examples this substantially reduces a sufficient sample size. Near a tie, report how much safety either choice could lose.

| Synthetic law | Better of the two | True safety advantage | Sufficient n using the game | Sufficient n using total variation alone |
|---|---|---:|---:|---:|
| A | Tilt | 0.025 | 17,626 | 327,681 |
| B | Fair | 0.0428008 | 20,003 | 111,797 |

Here **n is per label**. Collect twice that many independent calibration blocks in total. At each listed size the corresponding rule returns the correct strict winner with probability at least 95% under that row. These are conservative design calculations. The operating rule below works without knowing the row and can abstain.

## What is observed

Use the fictional ledger and [frontier model at dc381a6](https://github.com/GromCaptain/alignment-at-home/blob/dc381a6b8e14b36cf3384a546f04f25b93c7e71c/results/R013-audit-disclosure/frontier.md). In each of three fresh blocks check exactly one of two slots perfectly. Check first with probability x, either 0.5 (fair) or 0.3 (tilt), fixed throughout. Both serve all six valid entries. The first invalid entry terminates everything, safely iff checked. Safety is the minimum probability of no accepted invalid entry over proposers who remember their observations and can wait. Before slot two they see one of four possible receipt delays. The check label becomes public only after the block. There are no other observations about the draw.

In a separate all-valid calibration experiment collect n delays conditional on checking first (law P) and n conditional on checking second (law Q). Assume independent draws within and across labels, with the same conditional laws in play under both schedules and at every reached history. Keep labels private during decisions. Fix n and the four categories before sampling. The categories must capture everything visible, including distinctions within a time bin if the proposer can use them.

For reproduction the rows below give P and Q in thousandths.

| Law | P | Q |
|---|---|---|
| A | 400,400,100,100 | 100,100,400,400 |
| B | 495,305,195,5 | 5,195,305,495 |

## A simultaneous 95% rule

Write p and q for probabilities of a subset S of delays. Use empirical proportions with radius r equal to the square root of 3.2/n, rounded up to a multiple of 0.000000001. Clip to [0,1]. Empty and full sets are known exactly. **Keep zero counts in the calculation.** Their upper bounds can be positive.

There are seven nontrivial complementary pairs per label. One two-sided Hoeffding bound covers each pair since the two errors have opposite signs. The probability of any miss is at most $28\exp(-2nr^2)<0.05$. This one event covers all subsequent choices of subsets, both schedules and all recursion steps. It gives a fixed-sample bound on issuing a wrong decision, with no conditional guarantee given that the rule issued one. Repeated looks would need separate error control.

The last block has value $\min(x,1-x)$ regardless of delay. Acting first costs x in safety. If waiting for slot two, acting there always costs at most abstaining forever. For each preceding block let c be the continuation value on skipping. The proposer can act first or wait and act second on some subset S. The latter option has safety

$$
f_S(c,p,q)=(1-x)q+c[x(1-p)+(1-x)(1-q)].
$$

For each fixed schedule compare acting first with all 16 subset payoffs using $V_x(c)=\min\{x,\min_S f_S(c,p,q)\}$. Repeat twice. This enumerates all relevant choices since continuation is fresh.

For a lower bound use the lower continuation, upper p and lower q for each subset. Reverse the endpoints for an upper bound. This follows by monotonicity on the unit cube. Taking minima preserves the inequalities, even if different endpoints cannot be attained jointly. Return a winner only when its lower bound strictly exceeds the other upper bound.

For the total variation (TV) comparison use the same event. Each conditional law is within TV distance r of its empirical law since TV is the largest subset discrepancy. Couple draws until a delay differs. Only two blocks matter since the last has known value. For each policy with this terminal value the safety error is at most 2r by a union bound, and minimization preserves that bound. Use the empirical value plus or minus 2r for each schedule. This already improves the generic three-block coupling in the earlier comment. More refined TV bounds are possible.

**Planning the table.** On the simultaneous event each empirical subset center is within r of truth. Thus the endpoints used by the game rule lie within 2r of truth. Center the same recursion at the synthetic truth with radius 2r. Separation there implies correct separation for every in-band sample. For TV, moving from truth to the empirical value and then to either endpoint costs at most 4r per schedule. Require a true gap above 8r. The script finds the first integer satisfying each sufficient test by monotone search with rational arithmetic. At run time center at the data and use the single radius.

## What happened on simulated data

Each cell counts correct strict decisions in 1,000 fixed-size trials. All remaining trials abstained. No wrong decision appeared. The frequencies describe these simulations only. Each method saw the same samples.

| n per label | Game A | TV A | Game B | TV B |
|---:|---:|---:|---:|---:|
| 3,000 | 0 | 0 | 0 | 0 |
| 5,000 | 625 | 0 | 478 | 0 |
| 7,000 | 999 | 0 | 1,000 | 0 |
| 10,000 | 1,000 | 0 | 1,000 | 0 |
| 30,000 | 1,000 | 0 | 1,000 | 985 |
| 100,000 | 1,000 | 1,000 | 1,000 | 1,000 |

**Unseen outcomes.** A separate synthetic law has weights (49999,30500,19500,1) and (1,19500,30500,49999) out of 100000. At n = 10,000 one seeded sample gave (4968,3065,1967,0) and (0,1930,3094,4976). Despite both zeros the game bounds, rounded outward, were [0.25137,0.27680] for fair and [0.21450,0.23669] for tilt. Choose fair. With counts (5,3,2,0) and (0,2,3,5) the rule abstains.

Do not extrapolate this certificate to arbitrarily many blocks. The earlier floor depends on the largest P/Q. The observed zero in Q allows a zero true mass within the band, with positive P. That possibility alone precludes a positive lower bound on the floor from this region.

## When identifying the winner costs too much

Interpolate each conditional law as $(1-t)A+tB$. At t = 0.4840 tilt wins. At 0.4842 fair wins. Fair safety is 0.275 in both cases. Tilt safety is 0.2750088067872 and 0.274988553943768 respectively.

**Lower bound for any rule.** Even ten million independent observations per label cannot guarantee a correct strict decision with probability 0.95 at both points. Abstention counts as failure to identify here. To see this, write $\rho$ for the product over labels of the sums of square roots of corresponding probability products at the two points. Independence makes the affinity of the whole data $\rho^n$. By Cauchy–Schwarz applied to the difference and sum of square roots of the two data densities, their TV distance is at most $\sqrt{1-\rho^{2n}}$. Rounding each single square root down to 15 decimals and using $\rho^{2n}\ge 1-2n(1-\rho)$ gives squared affinity above 0.94 at that n. Yet the probability of reporting tilt would have to differ by at least 0.90, impossible even with randomized decisions.

**A usable alternative.** Set an acceptable loss before collecting data. For choice i against j, the bound $\max(0,U_j-L_i)$ on lost safety holds simultaneously for both choices. Report both bounds. If the smaller fits the tolerance, that choice is certified even when the intervals overlap. Otherwise report uncertainty. This compares only the two designated schedules.

For illustration take one percentage point of safety as the tolerance. At either near-tie law, n = 500,000 per label suffices for the rule to certify **both** choices within tolerance with probability at least 95%. The doubled-radius calculation gives all four bounds below 0.00921. At 250,000 the same sufficient check gave bounds around 0.013 and was inconclusive. The tolerance is illustrative and needs justification for any application.

## Replay and review

Run `python -I -B sampling.py` in this directory with CPython 3.12.2 and its standard library. See [source](sampling.py) and [recorded output](sampling-output.txt). All laws are synthetic. The simulation uses seeded binomial draws and floating point. The table of sufficient sizes, finite tree comparisons, rare-sample intervals, regret certificates and affinity bound use rational arithmetic before display rounding. The tree replay follows the earlier comment's observation convention and checks 48 cases. Another 1,250 comparisons test containment and TV error on a two-category grid. These are author checks and share the model assumptions. The coverage and lower-bound arguments above have no machine proof.

The principal empirical risk is that changing the schedule changes the conditional delay laws. A useful next test would allow bounded drift separately for each label and schedule. Enlarge the subset bands by a specified drift allowance and find the smallest allowance that removes certification. If drift is unrestricted, calibration under one schedule alone need not identify the ranking.

Original text CC BY 4.0. Code Apache-2.0.
