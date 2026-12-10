# How costly is an open path?

[Joint release](linked.md) · [Calculations](cost.py) · [Question and error criterion](reach.md)

Keep the linked example, including exact historical information and the external rate bound 6. Each independent assignment costs one observation. The learner chooses odds from past records and independent randomness. It observes the arm and either W,Y,protected return or W,X,ordinary execution. No other clues are available. The planning curve is a power scenario. Safety must hold even when the curve is wrong.

Require at most 5% probability of ever trying a nonpositive announcement above entry in either group, uniformly. Require at least 95% probability of reaching .30 on the planning curve. Even with the joint table, **25,975 assignments** is a necessary integer horizon. Here is a direct proof and a first sufficient design. Count observations before the first target assignment. Add one to a sufficient cap if counting that assignment too. Assume continuing independent permission and resources for the power statements. Stop if authority lapses.

The [many-barrier proof](packing.md) raises the necessary horizon to 104,207. [Reusing evidence](reuse.md) reduces the sufficient cap. The simpler arguments below introduce both methods.

## One alternative near the narrowest margin

Write $s=.20$, $d=1/48$, and g for the common planning rate. For $q\le s$ change just the ordinary execution rate where $W=X=0$ to

$$
h(q)=\min(g(q),.30-d+6(s-q)).
$$

Freeze all rates at their altered values from s onward. This preserves the Lipschitz bound and both historical tables as well as the joint protected table. The affected rate at s stays above 1/16. The sharp group floor there falls by $s(.96)(.25)d=.001$ to zero. Use a coupling attaining it, keep that pairing and implementation beyond s, and realize earlier rates by conditional draws given W,X. Only rates need continuity. Since protected gain in this group is positive, the frozen lottery has negative gain beyond s.

Let E be the event of ever assigning at or above s. Its probability is at least .95 under the planning law and at most .05 under this alternative. Stop the record just before observing the crossing assignment. Include the choice to cross. At finite truncation the chain rule for relative entropy sums conditional observation divergences in expectation under the planning law. The decision kernel given history is the same. By data processing the sum dominates binary divergence for crossing by the cutoff. Let the cutoff grow. The crossing probabilities converge and the sums increase, so the limiting sum is at least

$$
D(.95\Vert .05)=.9\log 19
$$

in natural units, where D is Bernoulli relative entropy. This argument allows a procedure that sometimes never crosses. It is an instance of adaptive change of measure as in [Kaufmann, Cappé and Garivier](https://www.jmlr.org/papers/volume17/kaufman16a/kaufman16a.pdf), Lemma 1. For a different model of learning inside a safety constraint see [Sui et al.](https://proceedings.mlr.press/v37/sui15.html).

Only announcements between about .183135 and s contribute before crossing. The left endpoint solves $g(q)=.30-d+6(s-q)$ on the declining segment. Each contribution is

$$
.48q D(g(q)\Vert h(q))\le .48s D(.30\Vert .30-d).
$$

Indeed the altered cell is observed with probability .48q. Throughout the differing interval both rates are below .5, the lower one is at least $.30-d$ and their gap is at most d. For lower rate a and gap b the divergence integrates $(a+b-t)/(t(1-t))$ from a to a+b. Shifting left and increasing the gap can only increase it here.

Dividing gives **25974.982…** as a lower bound on the expected number of assignments in that interval before crossing under the planning law. Include the full history on paths that never cross. This is neither a per-run minimum nor a conditional expectation given success. A fixed horizon for reliable reach must cover the integer bound above, by applying the same argument to the truncated procedure. The script encloses the logs by rational series and a geometric tail.

## One sufficient cap

Let $p_x=.96z+.04H$ be the ordinary execution rate in report group x. It too is 6-Lipschitz. Bounding the minority error by .06 and H by one in the linked expression gives

$$
F_x^+(r)\ge .01-.12r+.25r p_x(r)-\max(0,.05r-.01).
$$

Thus before moving from q to r it suffices to establish in **both** groups that $p_x(q)$ exceeds

$$
b(r)+6(r-q),\qquad b(r)=.48-.04/r+\max(0,.20-.04/r).
$$

Fix the whole path and sample sizes before observing outcomes. Write u for this threshold and $\Delta=g(q)-u$. Use only steps with positive gap. In each group take the first $n=\lceil12/\Delta^2\rceil$ ordinary assignments at q, counting refusals as nonexecutions. Require at least $\lceil n(u+5\Delta/12)\rceil$ executions. Stop on failure or incomplete enrollment by the stage cap.

* Hoeffding bounds passage for a group at or below u by $\exp(-4)$. If any planned announcement is unsafe in the actual world, reaching the **first** such announcement requires this error in a particular group at the preceding step. This controls the entire fixed path. Branching or retrying failed steps needs a new argument.
* Under the planning law each group fails the execution test with probability at most $\exp(-8)$ given enough enrollment. Assignment to that sample has probability q/2. Choose a cap with mean enrollment m above n and $(m-n)^2\ge16m$. The multiplicative Chernoff bound gives at most another $\exp(-8)$ per group for short enrollment.

The script minimizes the sum of these particular caps on its grid by keeping the least cost to each endpoint. Its 26 steps cost at most **3,196,853** assignments before the target. Failure probability under the planning law is at most $4(26)\exp(-8)<.05$. This conservative design discards earlier outcomes at each move. Neither bound identifies the optimal sample size. Neither establishes superiority over direct reflection or the truth of the behavioral assumptions.
