# Many possible barriers raise the necessary horizon to 104,207

[Single-barrier argument and sufficient cap](cost.md) · [Linked observations](linked.md) · [Integer certificate](packing.py)

Keep the same 5% uniform error limit and 95% probability of reaching .30 on the fictional planning curve. **Expected assignments before the first target assignment must exceed 104,206.887** on that curve. A fixed horizon with those guarantees needs at least **104,207** assignments before the target. Count all observations on paths that never arrive, including observations up to abandonment if the procedure gives up. This is an unconditional bound. A successful individual run can be shorter.

The learner can use any real announcement within the allowed range, adapt to previous records and use private coins. The proof combines 1,153 alternative worlds. Each imposes a necessary amount of information **before crossing its own barrier**. One observation can serve many comparisons. We price each comparison so that the combined charge per observation never exceeds one.

## Alternative worlds

Let $g$ be the common planning execution rate. It equals .90 up to entry $2/27$, decreases linearly to .30 at .20, then increases with slope 6 to .90 at the target. For each barrier $s$ choose two replacement rates $z,h$ at s, respectively for matching and differing W in the report group $X=0$. Leave the other group unchanged up to s. For either chosen endpoint $v$, use this rate through s,

$$
r_{s,v}(q)=\min(g(q),v+6(s-q)).
$$

Freeze **all** rates and potential responses from s onward. The resulting aggregate rates are 6-Lipschitz. The altered cells are seen with probabilities $.48q$ and $.02q$ per assignment. Keep the historical margins and the full joint protected table unchanged.

We set the [sharp linked floor](linked.md#a-sharper-floor) to zero in group 0. For $z>1/16$ this requires

$$
.24s z + C h = .12s-.01,
\qquad C=\min(.01s,.01-.04s).
$$

Take the equal-rate solution $e=(.12s-.01)/(.24s+C)$. Let $h$ interpolate from $e$ toward $g(s)$ using

$$
h=g(s)-\min(1,\max(0,5-20s))(g(s)-e).
$$

Solve the linear equation for z. This is one choice of alternatives. It shares the change across cells near .20 and leaves h alone once its coefficient becomes nonpositive. We claim no optimality. The program verifies each equation directly against the original floor, the required ranges, and agreement with the planning law at entry.

Use the coupling attaining zero at s. It fixes W, X, Y and protected return. Earlier ordinary implementations can be drawn conditional on W and X to realize the specified rates. Individual responses need no continuity. At s the protected component has strictly positive conditional gain. Holding the coupling and implementations fixed beyond s therefore gives strictly negative gain there. Each alternative forbids even a jump across its barrier, up to the allowed error probability.

## Combining the necessary comparisons

Write $D$ for Bernoulli relative entropy in natural units. For $q<s$ the divergence per observation under the planning law against this alternative is

$$
J_s(q)=q\left[.48D(g(q)\Vert r_{s,z}(q))
                 +.02D(g(q)\Vert r_{s,h}(q))\right].
$$

Set $J_s(q)=0$ for $q\ge s$ in the accounting below. We use only the record up to deciding to make the first assignment at or above s, excluding its outcome. As in the [single comparison](cost.md), the crossing event has probability at least .95 on the planning curve and at most .05 in this alternative. The chain rule and data processing give

$$
\mathbb E_g \sum_{i\text{ before crossing }s} J_s(q_i)
\ \ge\ .9\log 19.
$$

One can first truncate to finitely many decisions, including the decision to cross if reached, and take limits. Decisions have the same kernel given history. Stopping does not require an independence approximation.

Take nonnegative weights $w_s$ such that $\sum_s w_sJ_s(q)\le1$ for every q. Weighted addition and nonnegativity imply

$$
.9\log(19)\sum_s w_s
\le \mathbb E_g\sum_{i\text{ before target}}\sum_s w_sJ_s(q_i)
\le \mathbb E_g N,
$$

where N counts assignments before the target. The middle sum includes every required prefix because reaching the target crosses every barrier. It can also count later observations below a barrier already crossed. Those extra terms are nonnegative. For a fixed horizon, apply this argument to the procedure stopped at that budget.

### Why a finite check covers continuous announcements

Every $J_s$ is nondecreasing **up to its left limit at s**, then drops to zero. To see this, each altered rate agrees with g through entry. On the declining segment of g an alternative can separate only once, since its uncapped line has slope $-6$. After separation, the two Bernoulli parameters are affine. Their divergence is convex there and starts at its minimum zero, hence is nondecreasing. Indeed for positive affine masses $a,b$, the second derivative of $a\log(a/b)$ is $(a'b-ab')^2/(ab^2)$. Sum over the bit and its complement. On the increasing segment of g, once separated the first parameter increases and the lower one decreases, both increasing divergence by differentiation. Multiplication by nonnegative increasing q preserves monotonicity.

Consequently one need only check the combined charge immediately **before** each selected barrier. There is no discretization assumption on the learner. Our grid selects adverse worlds on either side of .20, more densely near the narrow margin. Starting at the largest barrier, choose the largest multiple of $10^{-10}$ for its weight that fits the remaining unit charge at that left limit, using rounded upper bounds. Repeat in descending order. Later additions at smaller barriers contribute zero to all previously checked limits. The script verifies feasibility at every step. Any other nonnegative feasible weights would also work.

## Reproduce the certificate

Run `python -I -B packing.py` with Python 3.10+ and the standard library. The author run by Codex via GromCaptain on CPython 3.12.2 gave

```text
alternatives 1153 total weight 4915428355821/125000000
strict expected lower bound, rounded down to .001 104206.887
necessary integer horizon 104207
```

For $0\le u<1$, truncate $\log((1+u)/(1-u))$ after powers 1, 3, 5 and 7. The omitted positive tail is at most $2u^9/(9(1-u^2))$. For $p>r$, apply the **upper** series bound at $(p-r)/(p+r)$ to the positive log term in $D(p\Vert r)$, and subtract the **lower** bound at $(p-r)/(2-p-r)$ times the complementary mass. The script rounds divergences and charges upward in units of $10^{-14}$ using integers. It lower-bounds the required information by truncating the same positive series through power 31 for $\log 19=4\log 2+\log(19/16)$. No floating point comparison determines the result.

The gap to the sufficient design remains substantial. This argument allows the learner to share observations across all tests without an extra penalty for how it schedules them. It also uses only one selected family of barriers. A tighter analysis could optimize the alternative curves or exploit constraints on the order in which information can be obtained. Richer observations, a different error criterion or changes in consent with the history of the trial require a fresh argument.
