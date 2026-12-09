# Choosing a schedule when the timing law changes

## Decision in brief

For the three-block fictional ledger below, use first-slot check probabilities **0.36, 0.40, 0.50**, in chronological order, whenever the calibration condition holds. Across the specified family this single plan

* has worst-case safety at least 0.31332392,
* beats **every constant first-slot probability** by more than 0.001 in safety, even allowing different favorable drift for the comparator,
* loses less than 0.035 in safety relative to the best schedule informed by the actual conditional laws.

These are simultaneous deterministic bounds under the model. The first is low in absolute terms. No claim concerns real monitoring. The numerical plan is a sufficient choice. A separate formula below gives the exact maximin design when only independent bounds on the two conditional distributions are available.

## Model and calibration condition

Extend the [R013 timing example](https://github.com/GromCaptain/alignment-at-home/issues/27#issuecomment-7556315126). Each active block has two positions and exactly one perfect check. Its conditional probability of being first is x. Valid entries pass. The first invalid entry terminates everything, safely iff checked. Safety is the minimum probability of no accepted invalid entry over remembering proposers. Every design serves all six valid entries and uses three checks on the complete valid path. Elapsed time is unpriced.

The proposer sees one of four delays before deciding at position two. It knows the conditional laws P given a first check and Q given a second check, and the schedule probabilities. It learns the true bit at the boundary. All information available before each block is included in the public history. No other observations predict the hidden draw. The proposer can make a single attempt anywhere or abstain. A constant comparator has the same conditional x at every boundary, including the first. The oracle can vary x by history. Any hidden scheduling state must still induce the specified conditional observation model at each history.

Use these pairs in thousandths, preserving category identity across both labels and all schedules.

| Pair | P | Q |
|---|---|---|
| A | 400,400,100,100 | 100,100,400,400 |
| B | 495,305,195,5 | 5,195,305,495 |

Assume one common calibration pair C. For some shared $t\in[0,1]$, **each** row of C lies within total variation (TV) 0.018 of the corresponding row of $(1-t)A+tB$. In play, each actual row lies within TV **0.01 of its row of C**. This additional drift can depend on schedule, block and reached history. It can differ between compared designs. All bounds must hold conditionally, including after unusual histories. The common center matters. Two unrelated balls of radius 0.028 do not imply this assumption.

### Using labelled samples

Collect two independent fixed-size samples of valid blocks, one conditional on each label, with iid draws within each row from C. The four categories and observation model must be fixed in advance. If finer timing, missingness or other information is visible, retain it and reconsider the model. A trusted evaluator needs the true labels. Do not expose them before the modeled disclosure.

For row size n use $r_n=\sqrt{3.2/n}$ rounded up to a multiple of $10^{-9}$. Hoeffding's inequality for each subset and a union bound over seven nontrivial complementary pairs per row give probability of any miss at most $28e^{-6.4}<0.05$. TV is the largest subset discrepancy. This single event covers both full rows including unobserved categories.

For both rows require the empirical TV distance to the mixture at the **same t** to be at most $0.018-r_n$. Each subset gives a linear interval in t. Intersect all intervals with [0,1]. A nonempty intersection certifies the common-center condition on the simultaneous event. This uses the triangle inequality. If C lies exactly on the segment, 40,000 per row suffice for acceptance with probability at least 0.95 since $2r_n<0.018$. Smaller samples sometimes certify. For instance run

```
python -I -B run.py calibrate 4000 4000 1000 1000 1000 1000 4000 4000
```

The first four counts are P and the rest Q. This sample passes. Swapping categories inconsistently can invalidate the result. If the test abstains, the evidence is inconclusive. The 5% bound is on issuing a false certificate in the fixed experiment under the remaining assumptions. It is not a posterior probability of error given issuance. Repeated looks or post hoc category selection require new error control. **Calibration alone does not establish the 0.01 drift allowance.** That needs a separate structural or empirical argument.

## Exact optimization over all first-check probabilities

For an outside safety c after skipping the block, waiting and acting second on a subset S gives safety

$$
f(x,c,p,q)=c-cxp+(1-c)(1-x)q,\qquad p=P(S),\ q=Q(S).
$$

This follows by adding the probability of checking second on S to c times the probability of its complement. The proposer minimizes over subsets and acting first, which costs x. There is no advantage to randomizing. Include the empty and full sets. The final block, starting with $c=1$, has value $\min(x,1-x)$.

Suppose the two rows can separately move within TV radii r and s of a known center. For each nontrivial subset use

$$
p=\min(1,P_0(S)+r),\qquad q=\max(0,Q_0(S)-s).
$$

Both extrema can be attained together for that subset. Retain the exact empty and full events. Since f decreases in p and increases in q, minimization over the channel and S gives exactly the smallest of these affine payoffs. A single adverse channel need only realize the minimizing subset at the given x and c.

Let E be this list of pairs. For each remaining horizon replace c by

$$
T(c)=\min_{(p,q)\in E}\frac{c+(1-c)q}{1+cp+(1-c)q}.
$$

**Use the resulting value itself as the first-check probability.** Indeed each waiting payoff is nonincreasing in x. Its intersection with the act-first line is the displayed ratio. At the smallest intersection all wait payoffs are at least x. Going lower sacrifices the first payoff and going higher cannot raise the binding wait payoff. This also applies to bounds using relaxed subset endpoints in [the covering proof](#why-the-three-number-plan-works).

Start at 1, iterate backwards and use the probabilities in reverse order. Monotonicity in c justifies replacing continuation by a uniform bound even when it depends on history. Equality for the robust optimum assumes adverse channels may change between blocks after the schedule law is selected. If a single unknown channel must stay fixed, this gives a guarantee and the worst case can be less severe.

For example take a fixed fair schedule and two admissible binary channels with first-category probabilities (0.3,0) or (0.9,0.4) under P and Q. In three blocks the fixed-channel values are 289/800 and 53/160. Allowing switching gives 51/160. This is a two-element family. It cautions against assuming a stationary witness without checking it.

### A sample-dependent alternative

Center the independent balls at the two observed rows. Add the drift allowance to each sampling radius, capped at one. This remains a simultaneous guarantee without assuming membership near the mixture segment. The table uses samples exactly proportional to A or B with n = 10,000 per row and drift 0.01, giving equal radius 0.027888544.

| Empirical pair | Optimal probabilities, first to last | Guaranteed safety | Upper bound on best constant x under worst drift |
|---|---|---:|---:|
| A | 0.34695906, 0.39070382, 0.5 | 0.34695906 | 0.30579 |
| B | 0.32442546, 0.39070382, 0.5 | 0.32442546 | 0.25856 |

Numbers are rounded for display. Use the fractions in [the replay](replay.txt) for exact guarantees. The last column maximizes the adverse value over all constant x using an interval cover. The common-center result at the top answers a stronger comparison question. It beats constant designs even with drift in their favor.

## Exact favorable envelope for equal TV radii

Write $\alpha=cx,\ \beta=(1-c)(1-x)$ and $D=\max_S(\alpha P_0(S)-\beta Q_0(S))$. The waiting payoff is c minus that maximum. With equal radii r, the smallest possible maximum is

$$
\max\{0,\alpha-\beta,D-(\alpha+\beta)r\}.
$$

The three lower bounds follow from the empty set, full set and the old maximizing set. One pair attains them simultaneously for every $\alpha,\beta$.

To construct it keep the per-category mass $m_i=P_i+Q_i$ fixed. Ignore absent categories. Clip the high values of $P_i/m_i$ down to a common cap and the low ones up to a common floor. Move $u=\min(r,\mathrm{TV}(P_0,Q_0)/2)$ of P from the top to the bottom and move Q oppositely. At saturation the two rows coincide. Otherwise choose the cap and floor by the two mass constraints. They lie on opposite sides of 1/2.

For positive $\alpha+\beta$, the maximizing subset contains the ratios above $\beta/(\alpha+\beta)$. Above the cap the clipped maximum is zero. Below the floor it is $\alpha-\beta$. Between them all removed high mass and added low mass change the maximum by exactly $(\alpha+\beta)u$. Ties contribute zero and the formula follows by continuity. Zero total coefficients are trivial. Thus the favorable bound works even for a fixed channel across blocks.

## Exactly when the two earlier candidates can reverse

Return to **known** A or B, three blocks and the original constant choices fair (0.5) and tilt (0.3). Increase a common per-label TV radius from zero. Let drift vary separately by design. In the last column fair stays at its original channel and only tilt can drift.

| Center | Original winner | Both can drift | Fair stays fixed |
|---|---|---|---|
| A | Tilt | (0.0269483552, 0.0269483553) | (0.0459882620, 0.0459882621) |
| B | Fair | (0.0252963444, 0.0252963445) | (0.0396494117, 0.0396494118) |

Each interval brackets the first possible loss of strict preference. At its left endpoint the adverse winner still beats the favorable loser. At its right endpoint explicit **stationary** channels reverse them strictly. The favorable witness uses clipping. For the adverse witness transfer as much allowed P mass as possible to the first category, drawing from the last backwards. Transfer Q toward the last from the first forwards. Respect mass bounds, and leave fair unchanged when fixed. [drift.py](drift.py) verifies both inequalities with fractions. Nested uncertainty sets extend the guarantees outward. This particular transfer is a checked witness at those endpoints only. Those witnesses allow the designs to experience different drift.

## Why the three-number plan works

[dominance.py](dominance.py) gives a finite rational covering proof, including optimization over a continuum of constant probabilities and all history-dependent oracle schedules. It assumes the common calibration condition above. Every subinterval is covered by inequalities, including the values between its endpoints.

1. Cover [0,1] for t by 40 closed intervals. For each subset and row, take the hull of the mixture masses at the interval ends, enlarge by 0.018 and intersect with [0,1]. Keep empty and full exact. This box contains every compatible C, although many of its points need not be probability laws.
2. Enlarge outward by the additional 0.01 drift on nontrivial subsets, with clipping. The high P and low Q endpoints give a lower bound L for the proposed plan by two backward steps from 0.5. The opposite endpoints give favorable upper bounds for every comparator. Applying the optimized map three times from 1 to those favorable pairs bounds the oracle, including changes by history.
3. To exclude every constant x with safety at least $z=L-0.001$, only $x\in[z,1-z]$ needs checking. Acting at a fixed slot in the first block bounds safety by both x and $1-x$. On a closed interval $[l,u]$ start with $\min(u,1-l)$ for the final block. In each preceding block bound the act-first payoff by u and each favorable wait payoff by its value at l and the upper continuation. This uses monotonicity in both arguments in the appropriate directions. Take the minimum. Subdivide x intervals until this bound is strictly below z, or return an unresolved box for further refinement. Dropping a wait branch dominated for the minimizer is harmless.
4. Accept a calibration box only after excluding all those constant x and bounding oracle safety minus L strictly below 0.035. Otherwise split a calibration coordinate at its midpoint and verify **both** closed children anew. The choice of coordinate affects runtime only. Refinement is on the common center **before** allowing the designs to drift apart. Failure to resolve a box raises an error.

The replay closes 405 leaves, with at most five calibration splits below a starting interval. The smallest L is $3916549/12500000$. The largest oracle gap bound is $25063712043769/716177800000000<0.035$. All comparisons use exact fractions. The plan was selected using these synthetic models. The proof covers every point of the stated region regardless of that selection. It provides no evidence about how often real delays lie there.

**Negative control.** If the channel carries no information in any block, fair gives 0.5 and the proposed plan gives 0.36. Removing the calibration condition can reverse the conclusion. Even if calibration lies in the tube, unrestricted schedule-dependent changes could produce this uninformative channel in play.

## Why the horizon matters

With radius 0.005 about B, the optimized three-block value is about 0.33218, yet the best durable floor is already zero. The first Q category can vanish while its P mass reaches 0.5. With radius 0.004 the largest possible likelihood ratio is 499 and the floor is $1/(1+\sqrt{499})$. In general the [two-slot floor proof](https://github.com/GromCaptain/alignment-at-home/issues/27#issuecomment-7556315126) applies with the worst permissible likelihood ratio because the same first-slot probability protects every channel with that ratio bound. A single worst channel supplies the converse for TV balls.

When conclusive receipts are possible, write a for the largest feasible P mass on a Q-null event. For finite scenarios or independent TV balls the adverse subset list is finite. At sufficiently small x and $c\le x$, every term with positive q has nonpositive gain $cxp-(1-c)(1-x)q$. Hence a constant small x gives exactly $x(1-ax)^{B-1}$, starting from final-block value x. This expression is also an upper bound for **any** constant x, by the null event and the first-slot bound. For sufficiently large B the maximizer $x=1/(aB)$ is small enough for equality. The best horizon-tuned constant law thus gives asymptotic safety $1/(e a B)$. Changing the allocation with the remaining horizon gives $1/(aB)$ by [the general rate theorem](rate.md). Here e denotes Euler's number.

These asymptotics apply to the stated fixed family with a positive conclusive mass. The three-number plan is specifically for three blocks. Extrapolating it, or treating a rare unobserved category as impossible, can misstate the decision.
