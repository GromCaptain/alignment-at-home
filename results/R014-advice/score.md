# Can we reward better advice using only pair records?

[Main game](frontier.md) · [When the adviser can anticipate the measurement](leak.md) · [Score construction](score.py)

Fix the terminal policy outside the adviser's control. Let the adviser choose the opening, possibly changing the entire joint law of reports and consultation outcomes. The goal here is to rank openings by **average decision gain** against the same authorized reference. Assume equal opening costs and process harm, or account for them separately. Only the terminal gain is scored. This does not enforce the report caps, test consent, or keep the reference trustworthy.

Surprisingly, the private lottery in the main game admits an exact bounded score from pairs alone, even though neither component does. We can therefore evaluate that fixed lottery across changed openings without assuming the original calibration bounds survive. This requires actual pair measurements with a valid link to the reference, which can be a stronger operational assumption than it sounds.

## Score contract

Let $g(x,s,y)$ be the conditional gain of the externally implemented rule, averaging its coins. Each evaluation case independently selects one measurement mode XS, XY, SY or XSY. The last, fully linked mode can have probability at most $\rho$. A mode returns a score in $[0,1]$ based only on the indicated projection. We can use a constant zero mode for spare mass. No measurement changes the case, and the adviser must commit before it can condition on the mode. Assume the required potential signal is recorded even if the terminal policy would skip it. Charge the service for its own requests. Budget the extra evaluation separately. If elicitation changes outcomes, this design needs revision.

Require expected score conditional on each complete case to equal $a+\alpha g(x,s,y)$ for one intercept and positive scale. This preserves expected rankings including ties over arbitrary opening lotteries, for a risk-neutral optimizer of the score. It also lets a reviewer decode expected gain. Conversely if all distributions on the eight cells are possible and ties and strict orders must be preserved, interpolate between point masses at the smallest and largest gains. Every distribution ties such a lottery, forcing this affine form. Restricted opening menus or a known invariant reference marginal could admit weaker contracts. We impose the same calibration across populations.

Larger scale reduces amplification of additive score error on decoding. It need not minimize sampling variance or sensitivity to an adviser learning the mode. Across openings use the **same** intercept and scale or decode separately before comparing. Optimizing over the terminal rule itself would require enforcing which rule actually ran.

## A pair score to check by hand

Use the main price .05 and full lottery. Plan P buys on both reports, follows S on A, and on B takes A for S=A and defers otherwise. Plan Q does the same on B and defers without buying on A. The lottery mixes them equally. In lexicographic XSY order the gain vectors are

| Rule | 000 | 001 | 010 | 011 | 100 | 101 | 110 | 111 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| P | .20 | −.80 | −.80 | .20 | .20 | −.80 | −.05 | −.05 |
| Q | 0 | 0 | 0 | 0 | .20 | −.80 | −.05 | −.05 |
| Half each | .10 | −.40 | −.40 | .10 | .20 | −.80 | −.05 | −.05 |

Draw one row of this score table independently of the case.

| Mode | Probability | 00 | 01 | 10 | 11 |
| --- | ---: | ---: | ---: | ---: | ---: |
| XS | 1/9 | 1 | 0 | 0 | 1 |
| XY | 1/3 | 2/5 | 11/15 | 1 | 0 |
| SY | 5/9 | 1 | 0 | 2/5 | 1 |

Averaging at each of the eight cells gives $32/45+(8/9)g$. For instance 101 scores zero in all modes and has gain −.80. This construction scores the lottery in expectation even on cases where the selected component would behave differently. With unchanged mode probabilities it still measures the lottery, even conditional on the draw. Changing those probabilities by component needs a new check.

The alternating parity sum of any function of a pair is zero. For P it is 1 and for Q it is −1. Hence neither component admits a positive scale without linkage. Each separate report contribution to the lottery also has nonzero parity. This explains why measuring total benefit can be easier than protecting both groups. The [linked test](audit.md) addresses that gap.

## Exact price of restricting linkage

Allow scale zero here to denote failure of every positive scale. The largest feasible scale for each rule is the minimum of the bounds in its row.

| Rule | Bounds | Interior breakpoints in $\rho$ |
| --- | --- | --- |
| P | $4\rho$, $(4+10\rho)/9$, $(4+4\rho)/7$, 1 | $2/13,4/17,3/4$ |
| Q | $4\rho$, $(40+20\rho)/51$, 1 | $5/23,11/20$ |
| Half each | $(8+4\rho)/9$, 1 | $1/4$ |

At 1% linked cases either component has scale at most .04. The lottery exceeds .89. At zero linkage the displayed pair score is optimal under this criterion.

**Upper certificates.** A unit range of true gains already forces $\alpha\le1$. For any signed vector $\mu$ of total zero with $\mu\cdot g>0$, project by summing entries with the same observation. Let $B$ be the sum of positive entries before projection and $A$ the largest such sum among the three pair projections. A bounded score has contrast at most that positive mass. Taking contrasts cancels the intercept, giving

$$
\alpha\le [A+(B-A)\rho]/(\mu\cdot g).
$$

Parity with sign chosen for each component gives $4\rho$. These vectors give the remaining nonconstant bounds in order.

| Rule | Signed vector |
| --- | --- |
| P | (2, −2, −3, 2, −1, 0, 3, −1) |
| P | (0, −1, −1, 1, 0, 0, 1, 0) |
| Q | (0, 1, 0, 0, 1, −3, 0, 1) |
| Half each | (1, 0, −1, 0, 1, −2, 1, 0) |

**Matching constructions.** At zero, one and every listed breakpoint, [checks.py](checks.py) constructs rational scores and checks all eight conditional equalities, probability budgets, score ranges and equality to the upper bound. Randomly interpolate between adjacent designs to attain each intervening point. Conditional on the chosen mode one can average the component scores using the design weights for that mode, which are independent of the case. Thus the finite certificates prove the continuous table. For a hand replay of any construction use the function design in [score.py](score.py). Its linear variables are mode probabilities, scale and probability times score for each outcome. Differencing against cell 000 eliminates the intercept. Primal and dual checks use [robust.py](robust.py).

## What the incentive claim leaves open

The score can reward changing reports when that actually improves the stipulated gain. It says nothing about an unpriced objection to the means of influence. A self-selected proxy, a changed reference, selective refusal, extra clues about validation, or control over which terminal policy runs can all break the implication. In particular, if the score distribution for each opening differs from the intended one by at most $\epsilon$ in total variation, boundedness limits the error in its decoded mean to $\epsilon/\alpha$. Selecting the best expected score then loses at most $2\epsilon/\alpha$ against the best opening under the stipulated gain, by applying the bound twice. This needs a uniform premise over the openings the optimizer can reach. The [mode disclosure calculation](leak.md) tests one failure directly.

The linear representation is related to observability in [partial monitoring](https://proceedings.mlr.press/v125/lattimore20a.html). Here measurement is a separate choice and we optimize bounded score scale under a linkage cap. The affine requirement is related to [Skalse et al. on reward gaming](https://proceedings.neurips.cc/paper_files/paper/2022/hash/3d719fee332caa23d5038b8a90e81796-Abstract-Conference.html). We require exact ties and give the elementary finite argument above. [Uesato et al.](https://arxiv.org/abs/2011.08827) study separating feedback collection from the action in reinforcement learning. Our calculation assumes access to specified projections and supplies no general method for obtaining trustworthy labels.
