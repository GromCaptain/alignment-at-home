<!-- SPDX-License-Identifier: CC-BY-4.0 -->
# Certifying a gap from one shared continuation critic

The independent error box in the [claim card](README.md) allows two base scores to move in opposite directions. A single critic may couple those errors. Which critic residuals must a verifier measure to certify one comparison?

## Fixed-policy calculation

Use a finite state space with the goal component included. Fix the continuation policy $\pi^{**}$ from [Hudson's Algorithm 1](https://arxiv.org/html/2510.15395v2#S3), its row-stochastic transition matrix $K$, its expected one-step reward column $r$ under $G$, and $0\le\gamma<1$. Let $P_o,P_b$ be the successor rows for two alternative first actions, both taken with the rejection bit. Their expected **first rewards are exact**. Only the continuation critic $\hat v$ varies. A critic computed from a wrong rollout can also be tested this way if its residual is bounded against the specified policy. Uncertainty in the reference kernel needs separate treatment.

Write $A=I-\gamma K$. The discounted matrix series gives $A^{-1}=\sum_{t\ge0}\gamma^tK^t$. The true value solves $Av=r$. Define the signed residual $h=A\hat v-r$, so $\hat v-v=A^{-1}h$. Subtracting the base scores, including their common discount, gives

$$
\hat d-d=w h,\qquad w=\gamma(P_o-P_b)A^{-1},
\qquad d=q_o-q_b .
$$

Here $w_j$ is the difference of the two discounted expected visit counts for continuation state $j$, including the discount on the first transition. Visits at equal times in both branches cancel, even if the critic is inaccurate there.

For component intervals $\ell_j\le h_j\le u_j$, set $m=\sum_j\min(w_j\ell_j,w_ju_j)$ and $M=\sum_j\max(w_j\ell_j,w_ju_j)$. Then

- Given a **true** gap $d$, the predicted gap lies in $[d+m,d+M]$. Strict positivity of the lower endpoint forces the preference. A zero lower endpoint permits a tie in the full box.
- Given an **observed** gap $\hat d$, the true gap lies in $[\hat d-M,\hat d-m]$. To certify a strict true preference from this information, require $\hat d>M$.

The forward extrema are attained if all residual components can independently take either endpoint. Choose the adverse corner component by component and set $\hat v=v+A^{-1}h$. With a constrained critic class, calibration restrictions or additional information conditional on $\hat d$, the intervals remain valid bounds and endpoints need not be feasible. Coordinates with $w_j=0$ can be omitted even without finite residual bounds. Certifying a whole policy requires the comparisons for its supported actions at the relevant states.

## A timing change makes one previously irrelevant error decisive

Take states $(L,R,D,Z)$, $\gamma=1/2$, and first-action successor rows $P_o=(3/4,1/4,0,0)$ and $P_b=(1/4,3/4,0,0)$. First rewards are $1/20$ and $0$. Continuation rewards are zero, hence $d=1/20$. Always let $L,D\to Z$ and $Z\to Z$. Set $|h_L|,|h_R|\le 1/16$, $h_D=0$. Change only the successor of $R$.

| Transition | $w$ in state order $(L,R,D,Z)$ | Minimum predicted gap |
|---|---|---|
| $R\to Z$ | $(1/4,-1/4,0,0)$ | $1/20-1/32=3/160$ for arbitrary $h_Z$ |
| $R\to D$ | $(1/4,-1/4,-1/8,1/8)$ | $3/160-H/8$ for $\lvert h_Z\rvert\le H$ |

With the delay, $H=3/20$ permits a tie. At the adverse corner $h=(-1/16,1/16,0,-3/20)$ both predicted action values are $-1/32$. At $h_Z=-1/5$ with the other entries unchanged, they are $-17/320$ and $-3/64$, reversing the ordering by $1/160$. The negative predictions are allowed by this critic class. The timing change leaves the exact rewards and gap fixed. A verifier may omit $Z$ in the first model. In the delayed model, given these other residual bounds, a symmetric bound on $h_Z$ must be strictly tighter than $3/20$ to guarantee the original strict comparison.

Run `python -I -B results/R002-continuation/residuals.py` from the repository root. The [script](residuals.py) solves for $w$ by rational elimination and recomputes both action values directly from the four scalar recurrences at every box corner. It tests a finite radius of $100$ in the equal-timing case. The zero coefficient above proves cancellation for arbitrary $h_Z$. A separate two-state stochastic cyclic kernel checks the sign and orientation of the matrix calculation. This calculation supplies no residual measurements for a learned critic and no stopped-return estimate.
