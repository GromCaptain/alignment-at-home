# How to collect evidence when both time and disclosure matter

[Repeated decision](long.md) · [Local privacy](private.md) · [Exact design calculator](collect.py)

We want to offer extra service to 55% while keeping the chance of any loss at most .80 in **each original group**. We can change how service is allocated during the study. Which safe allocation gives the most information? How often should we ask for a private reply, and from whom?

In this example one collection policy works across the entire tradeoff. Give extra service with probability **.80 on the left and zero on the right**. First query people who lost twice on the left under extra service. With more resources add other histories in a specific order. We get a sharp information bound for any average query allowance. A finite sequential design comes within **3.7%** of minimum mean enrollment throughout.

This choice gives only .40 extra access during collection. If that is too low, or assigning by branch is unacceptable, impose the additional constraints. The evidence calculation alone gives no authority for this trade.

## The comparison

Keep independent histories, the two known group sizes, exact local margins and .02 aggregate of the [unmasked study](long-audit.md). Each enrolled person yields their branch, assigned action and both loss indicators. Include every disposition. Assume invariant potential outcomes under changes in assignment probabilities and no effect of querying. Use [odds-three local privacy](private.md) for one optional query per person, including protection for withholding. Count every cover reply. Require an authentic label on every voluntary disclosure. Allow arbitrary withholding. Assume full disclosure to the local device on plan only. The auditor and device get only the stated history and, locally, the three-way input. They have no unobserved potential trajectories.

Choose each collection policy before its next independent person. Within the case use only branch and private coins. Allow any adaptive sequence of policies in the initial robust region

$$.25\max(x,y)+.15\min(x,y)\le .20,$$

where x and y are extra probabilities on left and right. This protects both original groups during collection by the trajectory proof. The two extreme ranked splits for the smaller group still fit the .02 aggregate by adjusting the larger group's split. We do not allow leaving the initial region during collection on the strength of interim estimates.

Test the **actual risk** of the fixed target $(.10,1)$. Require certification probability at most .05 wherever either group would exceed .80. A particular law with $h>5/18$ could still pass this risk requirement with additional evidence about its trajectories. The earlier label-only question asked what could be guaranteed from coarser margins. The same ranked adverse family witnesses failure here too.

Require at least .95 power at the [mixed plan](long.md). Charge all histories including abandoned runs. Let d be an allowance on **expected private queries divided by expected histories on plan**, from just above zero to one. This controls neither the fraction in every run nor the query burden on particular people.

## The result

Add rows in order. Interpolate within the next row by an independent query coin. Above .78 leave unused capacity. Ties may be taken in either order. The bounds in the last columns apply at the displayed endpoints. The exact information per history I(d) interpolates linearly from zero. The enrollment bounds scale as its reciprocal.

| Branch | Service | Early and final loss | Cumulative d | I(d) approximately | Necessary mean above | Sufficient mean below |
| --- | --- | --- | ---: | ---: | ---: | ---: |
| Left | Extra | 11 | .016 | .0000515942 | 51,362 | 53,243 |
| Right | Basic | 00 | .186 | .0000593841 | 44,624 | 46,259 |
| Left | Basic | 10 | .230 | .0000605890 | 43,737 | 45,339 |
| Left | Basic | 00 | .276 | .0000617486 | 42,915 | 44,487 |
| Right | Basic | 10 | .556 | .0000665087 | 39,844 | 41,303 |
| Left | Extra | 01 | .780 | .0000703167 | 37,686 | 39,067 |

At .016 the sufficient mean uses fewer than 852 private replies on average. Raising the allowance to .78 saves time but costs many more disclosures. The [hard history caps](horizon.md) keep a different collection policy, eligibility restriction and cost criterion.

Run `python -I -B collect.py .20` for the exact table at d=.20, or omit the argument for the proof checks. For each requested reply use local input one on voluntary small disclosure and zero on voluntary large disclosure. On withholding use the printed default. Flip the input privately with probability .25. Only the resulting bit is released. Neither query selection nor allocation needs the label.

Start wealth W at one. Multiply by the printed factor indexed by the received bit. On ordinary skips use one. The exceptional histories with two equal .88 factors **always** multiply by .88 and need no query. At or above the printed upper level certify. At or below the lower level stop without certification. If neither happens by the printed cap stop without certification. Do not mix tables during the study.

For an ordered fictional replay run `python -I -B audit.py .20` with that same predeclared allowance. Supply one line per person on standard input, for example `L 1 1 1 0`. Fields are branch, earlier loss, extra assignment, final loss and privatized bit. Use a dash only for a design skip, never for a missing required cover reply. Follow the query probabilities from collect.py with independent coins. Replay checks support and stopping, including rejection of records after exit. It cannot verify truthful randomization, authority or completeness. Output gives status, histories and replies.

## Why this information bound applies to adaptive collection

Compare plan with the limiting ranked alternative in [the private study](private.md), with smaller split $49/180$ and larger split chosen to retain pooled .28. Use no withholding in either law. The whole untagged history has the same distribution in both, even conditional on the collection policy. Only replies carry information. On a given cell the most informative allowed channel is randomized response on small membership. The two-output simulation in the private proof applies to any allowed reply, including a history-dependent choice of channel. Let D be the divergence of that randomized bit under plan relative to the boundary, conditional on the cell. It is the expected log of the planning-to-boundary likelihood ratio.

For any finite expected enrollment N, the transcript divergence is at most the sum of D times expected queries in each cell. This follows by conditioning one step at a time. Even with deferred selection the remaining labels are conditionally independent given their records in this pair. Boundary size follows by continuity from strictly unsafe ranked laws at each finite cutoff. Truncating the decision and then increasing the cutoff gives a required divergence of at least $.9\log19$ by binary data processing.

Expected available counts divided by N equal the cell probabilities under a **single** policy in the region. Average the chosen probabilities, weighted by expected enrollments using each. Fresh independent draws and linear cell masses give the identity even with stopping. Expected query counts cannot exceed those supplies. For any fixed supplies, spending d on the largest D first maximizes total information by exchange.

For clarity, checking vertices alone at a fixed budget could miss a better mixture. Instead the script checks that the **entire** sorted information curve of $(.8,0)$ dominates each of the other three vertex curves, for $(0,0),(0,.8),(.5,.5)$. Compare at every break of either piecewise linear curve. Equal terms cancel symbolically before bounding logs. Any feasible queried mixture splits into vertex allocations by applying its cell fractions to each vertex supply. Their weighted information is at most the dominant curve at the average budget by concavity. Thus $NI(d)\ge .9\log19$. This includes arbitrary selective questioning and adaptive stopping.

## Why a likelihood ratio against one alternative protects against all failures

On queried cells the printed factors are the two likelihood ratios above. On plan their expected log, including skips, is exactly I(d) per enrollment. At the boundary the mean multiplier is one. We show that its expectation cannot increase anywhere the target fails. This step matters because a likelihood ratio for two particular worlds need not control a composite error.

Within one group write c for the mass initially unhurt on a given branch, r for mass with two losses there under extra service, and b for mass with two under basic. Each includes branch probability. Use subscripts L and R as needed. Target risk is

$$.875-.9b_L-.1r_L-r_R.$$

Since $c_L+c_R=.50$ and $c_j\ge.30-r_j$, failure requires

$$r_L>1/36,\quad r_R<.075-.1/36,\quad c_L<49/180.$$

For the last inequality use $c_L\le.20+r_R$. The larger group has $r_L\le.025$ from the aggregate. Thus failure forces all three strict directions in the smaller group relative to the ranked boundary. In the larger group $r_L$ must decrease relative to the boundary by the same aggregate constraint. Hence $c_L$ must increase and $r_R$ must increase by the clean mass constraints. All these comparisons are with the appropriate group's boundary values.

Fix branch, service and true group. Write A, B, C, D here for mean multipliers on cells 01, 00, 11, 10 under full disclosure through the private channel. On skipped supported cells use one. The withholding input minimizes expected multiplier over the two input choices and so cannot increase the following bound. On a given branch the contribution under basic is

$$(.05-b)A+(c-.05+b)B+bC+(.50-c-b)D.$$

The coefficient of b is nonpositive. The sign of $B-D$ makes the required movement of c unfavorable or neutral. Under extra the contribution, writing $s=c-.30+r\ge0$, is

$$(.30-r)A+sB+rC+(.20-s)D.$$

Here $B-D\le0$ and the sign of $C-A$ makes the required movement of r unfavorable or neutral. Both b and s are zero at the boundary. The script checks these signs for each group, branch, service and every subset of queried supported cells. Interpolation follows by linearity. Therefore W is a nonnegative supermartingale throughout the failure region.

## Finite error and cost

Let $a=.0523$, $f=.88a$ and $b=20-19f$ be the lower stopping level, absolute terminal floor and upper stopping level respectively. Every multiplier is at least .88. At a finite cap the stopped mean under failure is at most one, so certification has probability at most $(1-f)/(b-f)=.05$.

On plan, first consider running until exit. Every supported multiplier Z lies in $[.9,117/110]$ and $\mathbb E[1/Z]=1$. For $t=1/\sqrt Z$, Taylor expansion of $-2\log t+t^2-1$ at one bounds it above by $(1+117/110)(t-1)^2$. Taking expectations gives

$$\mathbb E t\le 1-.23I(d).$$

Survival through n requires the unstopped product above a and below b. Apply Markov to its inverse square root. Survival probability is at most $\sqrt b\exp(-.23nI(d))$. This proves integrable exit time. At $n=\lceil50/I_{\rm lo}(d)\rceil$ the tail is below .0001 using the script's positive lower enclosure.

The stopped reciprocal wealth is a bounded martingale on plan. At exit its mean is one. Let u denote the probability of lower exit. Bracket terminal wealth by $[.9a,a]$ or $[b,117b/110]$. This gives

$$
\frac{1-1/b}{1/(.9a)-1/b}\le u\le
\frac{1-110/(117b)}{1/a-110/(117b)}<.04986.
$$

Even with truncation, power exceeds .95. The expected terminal log before truncation is at most $u\log a+(1-u)\log(117b/110)<2.747$ using the lower bound on u. By summing conditional log increments until exit, this expectation equals I(d) times mean histories. Truncation only shortens the experiment. The same conditioning counts queries at rate $\min(d,.78)$ even with truncation. Thus the ratio to the lower enrollment bound is below 1.037 uniformly.

In the small-error limit I(d) gives the exact leading rate. For error and missed power both bounded by $\alpha\to0$, use upper $1/\alpha$, lower $\alpha/2$ and cap $\lceil 10\log(1/\alpha)/I_{\rm lo}(d)\rceil$. Supermartingale crossing controls size. Reciprocal crossing costs at most $\alpha/2$ on plan and the same survival bound is $o(\alpha)$. Mean enrollment is at most $\log(117/(110\alpha))/I(d)$. Binary divergence in the lower bound becomes $(1-2\alpha)\log((1-\alpha)/\alpha)$. Both have leading cost $\log(1/\alpha)/I(d)$ for fixed positive d.

These are author calculations for fictional records. The savings depend on exact historical constraints, stable service and a specified alternative. See [what remains without exact tables](fresh.md).
