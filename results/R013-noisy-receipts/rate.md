# The long-horizon price of a conclusive receipt

A delayed receipt may sometimes establish that a check was spent. In the sparse regime the probability of such evidence determines the **leading constant** in optimal long-horizon safety. Ordinary noisy evidence can matter greatly at finite horizons even when it disappears from this constant.

## Model and result

Use the [R013 frontier game](https://github.com/GromCaptain/alignment-at-home/blob/dc381a6b8e14b36cf3384a546f04f25b93c7e71c/results/R013-audit-disclosure/frontier.md). Positions are numbered from 1. In each active block draw a hidden schedule with exactly k checks out of n. A valid entry always passes. The first invalid entry terminates all play, safely iff checked. At i the proposer sees receipts through $i-w$ where $w=L+1\ge1$. There is **no further within-block disclosure**. Conditional on the schedule, receipts are independent on a fixed finite alphabet, with law P at a check and Q at a skip. The channel and the schedule law are known. Prior blocks can be disclosed at boundaries. There is no access to the private draw except through the stated observations. Exact rolling disclosure is the special case of disjoint supports.

Let $T(c)$ be optimal one-block safety with outside safety c if every entry is valid. The defender maximizes over schedule laws and the proposer minimizes over stopping rules. Starting at $v_0=1$, the optimal B-block value is $v_B=T(v_{B-1})$. At any reached public history the remaining value is bounded by the optimum for that many blocks. Fresh optimizing laws attain it. The model permits redesign for the remaining horizon.

Assume $1\le k<n$ and put

$$
m=n-kw,\qquad a=P\{y:Q_y=0\}.
$$

* If $m\le0$, a positive floor is possible even with exact disclosure. Partition into k nonempty groups of length at most w, checking one fresh uniform slot per group.
* If $a=0$, a positive floor is possible even for $m>0$. Give all schedules positive weight. At each reachable history an unchecked current slot can be covered by moving a check there. Any changed past checked receipt remains possible under Q. There are finitely many histories, so the minimum conditional coverage is positive.
* **If $m>0$ and $a>0$**, set $N=\binom{m+k-1}{k}$. Then

$$
c-T(c)\sim N a^k c^{k+1}\quad(c\downarrow0),
\qquad
v_B\sim (kN a^k B)^{-1/k}\quad(B\to\infty).
$$

All parameters other than c or B are fixed in the respective limits. For exact immediate disclosure $w=a=1$ the constant reduces to the [earlier immediate-feedback result](https://github.com/GromCaptain/alignment-at-home/blob/dc381a6b8e14b36cf3384a546f04f25b93c7e71c/results/R013-audit-disclosure/horizon.md#optimize-the-allocation-with-immediate-feedback). For two positions and one check it gives $1/(aB)$. This is an asymptotic comparison. Use [the finite construction](../R013-rolling-horizon/README.md) for the numerical 5,000-position decision.

## Why every schedule law loses at least this much

Fix a law and let D be the difference between c and its minimizing safety. On the all-valid path write $X_i$ for the check bit. For every event H visible at i,

$$
\Pr(H,X_i=1)\ge c\Pr(H)-D.
$$

Indeed the proposer could act at i only on H and otherwise take c. This test permits a different rule for each inequality.

Take a tuple $i_1<\cdots<i_k\le n-w$ with consecutive gaps at least w. There are N tuples, by subtracting $(j-1)(w-1)$ from index j. Write $H_j$ for conclusive checked receipts at its first j indices, $H_0$ certain. Earlier receipts are visible at the next index. By conditional independence,

$$
\Pr(H_j)\ge a[c\Pr(H_{j-1})-D].
$$

At the last decision all $H_k$ events are visible. They are disjoint up to null sets since each specifies all k checks. The final position is uncovered on their union. Consequently

$$
D\ge c\sum_{\rm tuples}\Pr(H_k)
\quad\Longrightarrow\quad
D\ge\frac{Nc(ac)^k}{1+Nca\sum_{j=0}^{k-1}(ac)^j}. \tag{1}
$$

The union is essential. Testing just one tuple loses the combinatorial factor. This is a finite bound at every $0\le c\le1$.

## A matching design for exact bits

For $0<c\le1/(m+w)$ construct a distribution R recursively.

1. With probability c **for each** $i=1,\ldots,m$, check i first, leave the next $w-1$ slots empty, and recurse starting at $i+w$ with $k-1$ checks. With zero checks leave the suffix empty. The new excess length is $m-i+1$, so the same c is feasible.
2. With the remaining mass $1-mc$, leave the first m positions empty. Partition the remaining kw positions into k groups of width w. Check one fresh uniform position per group.

With the exact visible prefix, conditional coverage is at least c unless all k checks are already visible. To verify this claim first consider a history showing no checks. At a position through m, mass c covers it with that history. Through the next w positions the group branch contributes at least $(1-mc)/w\ge c$ joint mass. Later, even an all-zero visible prefix rules out every early branch, since all m early positions are visible. In the group branch no current group bit is visible and earlier groups are independent. When the first visible check is early, apply induction to the recursive suffix. Its first decision is precisely when that check becomes visible.

Visible exhaustion occurs exactly on the spaced tuples above. Each has mass $c^k$ by recursion. Any stopping rule therefore loses at most $Nc^{k+1}$ relative to c. Waiting for the final position and acting on visible exhaustion realizes that loss. Together with (1) this proves the exact-bit asymptotic.

**An exact finite case.** If $m=1$ and $c\le1/(w+1)$, equality in (1) holds for exact bits. Define $u_0=0$ and $u_j=c/(1+c-u_{j-1})$. At budget j use the same two branches with early probability $u_j$ and recurse with the corresponding lower budget. Acting first costs $u_j$. Before the first bit becomes visible, every other available position has coverage $(1-u_j)/w\ge u_j$. Waiting until that bit becomes visible costs $u_j u_{j-1}+(1-u_j)c=u_j$. In the group branch every subsequent decision has coverage at least $1/w$. Induction gives value $u_k$. Substitution gives $c-u_k=c^{k+1}/(1+c+\cdots+c^k)$, exactly (1).

## Why partial evidence changes the constant by precisely the factor a to the power k

Using R unchanged can leave a hidden schedule insufficiently represented after conditioning. Mix R with a small amount of a second law J. Under J check with probability $2c$ while either bit is feasible and take the forced bit otherwise. Use

$$
(1-\sqrt c)R+\sqrt c\,J.
$$

Only sufficiently small c is needed. The following accounting works at every time i and observed string h, including histories selected by a remembering proposer. A randomized rule can be conditioned on its private coins.

Measure surplus by joint mass of checking at this node minus c times its mass. Only nodes where the rule first acts contribute. Those events are disjoint along the valid path.

* **R.** Refine by the exact prefix through $i-w$. Since the receipt likelihood depends only on that prefix, nonexhausted prefixes give nonnegative surplus. Charge at most c times joint mass on exhausted prefixes. Each charged schedule s is one of the N tuples and has weight $c^k$.
* **J.** Refine instead by the entire true past through $i-1$. Whenever at least one check remains, current coverage is at least $2c$, leaving at least c times that prefix's joint mass as surplus. Exhaustion under J anywhere before a decision implies that the last slot is unchecked. Each such complete schedule has probability at most $(2c)^k$ since no check could have been forced. Over all selected nodes the weighted negative contribution is at most $\sqrt c\,c\binom nk(2c)^k$.

It remains to pay for R charges when some past check lacks conclusive evidence. The following version also handles uniformity over channels. Put $\eta=c^{1/4}$. Call a positive-P receipt nearly conclusive if $Q_y/P_y<\eta$. Write $a_\eta$ for its P probability.

If any of the k checked receipts on a charged R schedule fails this test, move one such check to the last position. The new schedule has the last slot checked and the same likelihood for all observed positions except the moved check. Its likelihood for h is at least $\eta$ times the old likelihood. Under J its probability is at least $(2c)^{k-1}(1-2c)^n$ since at most $k-1$ checks before the last are needed and the last is forced. Its past belongs to a nonexhausted J prefix. The surplus allocated from that prefix can be divided in proportion to complete schedule masses. This allocation is a bound on the aggregate surplus, even if a particular complete schedule skips i.

At a given node at most N old schedules charge the same new one. The available weighted J surplus covers them all for small c because

$$
\sqrt c\,\eta(2c)^{k-1}(1-2c)^n\ \ge\ N c^k
$$

eventually. Both sides here omit the common factor c and the original receipt likelihood. There is no double use across decisions since a path contributes only at its first selected node.

The unpaid R charges now require **all k** checked receipts to be nearly conclusive. Their total contribution is at most $Nc^{k+1}a_\eta^k$ by independence. Thus for small c,

$$
c-T(c)\le Nc^{k+1}a_\eta^k+\sqrt c\,c\binom nk(2c)^k. \tag{2}
$$

On a fixed finite alphabet $a_\eta\to a$. Equations (1) and (2) give the one-step result. The reserve is used for the proof of attainment. Its crude sufficient inequality can require extremely small c.

The iterates remain positive at finite horizons (for example immediate past disclosure with a suitable randomized allocation still gives positive finite safety). Exact past disclosure can simulate the receipts. Bound (1) forces the limit to zero. Since $v_{B+1}/v_B\to1$, the mean value theorem gives $v_{B+1}^{-k}-v_B^{-k}\to kNa^k$. Averaging proves the stated horizon law.

## What survives channel uncertainty

Suppose a compact family of pairs (P,Q) on the same finite alphabet is allowed. Within each block the channel is selected before its draw and applies independently to all positions. It can change between blocks based on public history. Allow the proposer to know it. The design above uses no channel parameter.

Let $a_*$ be the largest conclusive mass across the family. It exists since for each of finitely many subsets S we maximize $P(S)$ subject to the closed condition $Q(S)=0$, ignoring infeasible subsets. Moreover $\sup a_\eta\to a_*$. Otherwise pass to a convergent subsequence with the same nearly conclusive subset. In the limit its Q mass vanishes while its P mass exceeds the maximum.

For $a_*>0$ the optimal robust rate and leading constant therefore use $a_*$ in place of a. A single fixed worst channel gives (1). The channel-independent mixture gives (2) uniformly. Iterating the robust one-step map gives the lower guarantee even with changes at boundaries. These bounds also squeeze the optimal value when the channel is unknown and fixed throughout. Away from small c, positivity follows uniformly by comparison with full immediate disclosure. This argument only claims matching **asymptotics** across those uncertainty models.

For independent TV balls of radii r and s about $P_0,Q_0$, take the maximum of $\min(1,P_0(S)+r)$ over nonempty proper subsets with $Q_0(S)\le s$, or zero if none. Mass can be moved into and out of S separately. In this polyhedral case $a_*=0$ implies a uniform finite bound on positive $P_y/Q_y$ by considering vertices. The full-support swap argument then gives a uniform positive floor (each swapped schedule loses at most that bounded likelihood factor, with finite multiplicity). For general compact families with unbounded ratios we make no such inference.

If receipts share randomness, depend on the rest of the schedule, or the true bits also arrive within the block, the product and swap arguments require new checks.

## Counterexample with the same single-receipt laws

Take $m>0$ and $0<a<1$. Each receipt is the true bit with probability a and an explicit erasure otherwise. Independent erasures give coefficient $Na^k$. Instead draw one fresh coin per block, independent of the schedule. With probability a reveal every bit at its due time. Otherwise erase every bit. **The coefficient becomes $Na$.** For two checks and a = 0.01 this multiplies the leading one-step loss by 100. In the optimal long-horizon value it costs a factor of ten.

For the lower bound repeat the spaced-tuple argument. The first conclusive check has probability at least $a(c-D)$ because the block coin is independent of the schedule. After any such receipt all later receipts are exact. Each remaining induction step therefore multiplies by c and subtracts D, with no further factor a. Disjointness gives

$$
D\ge Nc\left[ac^k-D\left(ac^{k-1}+\sum_{j=0}^{k-2}c^j\right)\right],
$$

with an empty sum for one check. For attainment use R at $u=c(1+\sqrt c)$ for sufficiently small c. With exact receipts every node before visible exhaustion has coverage at least u. Visible exhaustion has probability $Nu^k$. With only erasures every marginal coverage is at least $u(1-Nu^k)\ge c$ by averaging the exact histories. One may even tell the proposer the coin at the start for this bound. Only exact blocks can lose relative to c, by at most $cNu^k$ there. This proves the matching leading term. Matching individual conditional delay histograms cannot justify independence across positions.

## Checks and boundaries of evidence

[ledger.py](ledger.py) constructs both laws and solves small finite games. For a proposed distribution it minimizes over stopping decisions by backward induction, returning the payoff vector of a best reply against every schedule. A rational linear program adds such replies until a mixture over replies bounds every pure schedule from above at the attained value. Both inequalities are checked. This gives a finite optimum independently of the formulas above, within the same implementation and information convention.

Run `python -I -B run.py checks`. The [output](replay.txt) compares 14 exact optima at $c=10^{-4}$ with the bounds, tests nine boundary designs at $c=1/(w+1)$ and checks the clean construction over a small grid. For the six-slot three-symbol case the full optimization was slow and is excluded from the bounded replay. Only the constructed law was verified there. The shared-coin control at three positions and two checks gives a one-step loss ratio close to four at a = 1/4, as predicted. These tests can expose finite counterexamples. The limit argument remains a paper proof.
