# Bounds for optimal allocation under partial disclosure

Use the [game in the report](README.md). Write $w=48$ and number positions from 1. Before decision t the ordinary prefix ends at $t-w$. On means the current bit is released just after the decision. Off means a blank. With $\pi=3/100$, the true next on probabilities after on and off are respectively

$$
p(M)=1-1/M,\qquad a(M)=\pi/((1-\pi)M).
$$

The first on probability is $\pi$. All indicator draws are exogenous, independent of private seeds. Work on the virtual valid path, since histories agree until a single stopping decision. Acting costs the conditional check probability. Waiting through a block yields an outside safety c from the remaining blocks. The last block has value $k/n=0.02$. A uniform attempt gives the ceiling. A uniform subset attains it even with immediate past bits, since the remaining fraction is a martingale and abstention pays one. See the [earlier derivation](../R013-audit-disclosure/horizon.md).

We start both calculations at this last-block value and work backward for 99 more blocks. Each new c is a guarantee available at **every** boundary for the lower policy, or an upper bound at every boundary regardless of private reviewer memory. Each step is monotone in the actual outside payoff for any fixed strategies. Recompute the decision tables for each new c. This avoids transferring a bound from a coarsely spaced set of outside values.

## Covering an interval of mean lengths

For a closed interval $[L,H]$ compare the actual indicator process with two artificial ones. Our grid is $S=2^{42}$. In [run.py](run.py), round each of the following three probabilities to multiples of $1/S$ in the indicated direction.

| Side | After artificial on | After artificial off | Initially | Rounding |
| --- | --- | --- | --- | --- |
| Lower | $p(H)$ | $a(L)$ | $\pi$ | up |
| Upper | $p(L)$ | $a(H)$ | $\pi$ | down |

Call the resulting probabilities P, A and R. They need not preserve stationarity. Let q be the true next probability given the **actual** previous indicator and d the artificial one given the **artificial** previous indicator, using the initial probabilities at the first step.

* For a lower bound the reviewer keeps every real release. On a blank it adds an artificial release with probability $(d-q)/(1-q)$. The reviewer can do this after choosing the current bit. Grant the proposer both streams. The artificial state is always at least the actual one, so $d\ge q$. The reviewer uses only the artificial stream for allocation. This implementation uses the true transition law.
* For an upper bound the proposer retains a real release with probability $d/q$ and otherwise treats the position as blank. Use only the retained stream and the ordinary prefix. Here $d\le q$. The reviewer may react to discarded reports.

Both comparisons use $p(M)\ge a(M)$ over the range. On the finite intervals in the new table denominators are nonzero. In each simulation the next artificial indicator has probability d conditional even on the full past of both streams, private allocation state and the current hidden check. On the lower side the joint exogenous streams can be generated before allocation with separate coins. Given the artificial stream, the actual stream supplies no further evidence about the independent allocation draws. Nor does it predict future artificial transitions beyond their specified kernel. On the upper side the reviewer need not use the simulation. Its reactions are absorbed in the conditional law of the hidden budget and current check. This argument establishes interval coverage without assuming monotonicity of optimal safety in M.

When a decision is fully observed on the following step, balancing the immediate and continuation payoffs follows the inspection recursion in [von Stengel v2](https://arxiv.org/abs/1412.0129v2), Theorem 1, as specialized in the earlier project derivation. The partial-history arguments below need additional comparisons.

## Lower bound

[Quiet.cs](Quiet.cs) computes a feasible policy. Its state between actions consists of remaining checks j, remaining skips u and the last artificial indicator. Write $W_h(j,u)$ for the corresponding lower table with $h=0,1$. Grant the proposer full details of completed actions at their end. No advance signal reveals their duration. With no skips left force checks and use c. With no checks and positive skips use zero. This maintains exact budget on every completed valid path.

### One position

Use a single decision initially and after on. Also offer it after off. Let Y and N be continuation lower values after checking and skipping, weighting the next indicator by R, P or A respectively for the current state (the **same** weight for Y and N). Checking with probability x certifies

$$
\min(x,xY+(1-x)N).
$$

The balance $N/(1+N-Y)$ suggests x. The implementation scores the actual grid probability, including rounding.

### A group with a possible final decision

After off also try the following law. Choose a maximum ordinary length $d\le u$, with masses $f_i$ for one planned check at $i=1,\ldots,d$. The unassigned mass plans no ordinary check. Let $F_t$ be cumulative, zero for nonpositive indices.

1. End immediately after any artificial release, including a released skip. On continued blanks, a check at i would enter the ordinary prefix at decision $i+w$. End after $i+w-1$ if still active. These rules take precedence over extension.
2. On reaching the end of d with blanks and no expiry, the remaining mass with a spent check is $Z=F_d-F_{d-w+1}$. Unspent mass is $r=1-F_d$. Select mass $y\le Z$ from spent paths and $z\le r$ from unspent paths. End all other paths here.
3. On selected paths take one further decision. Announce that the group continues, without revealing which kind of path was selected. Check exactly the selected unspent paths. Then end.

One uniform ticket implements every choice. In cumulative order take the final y of spent mass and the first z of unspent mass. Selected past checks are still hidden at the extra decision. At most one check and at most u skips are consumed. In particular with $d=u$, an extra skip occurs only on a path that already used a check. Allowing a partial extension lets a fraction of paths carry the group one step farther without forcing a spare check or leaving an entire extra position predictably uncovered.

### Evaluate all stops within the group

Along the live part of the ordinary group there is one visible history at each position, conditional on its start. All reports have been blank and no ordinary check has yet entered the visible prefix. Information about earlier actions was already granted. Release probabilities are independent of the ticket. We can therefore work with **unnormalized ticket masses** after factoring out the probability of preceding blanks. Values on paths that have ended use the appropriate continuation table.

At the end of d define

$$
B=W_0(j-1,u-d+1),\quad C=W_0(j,u-d),\quad
D=A W_1(j-1,u-d)+(1-A)W_0(j-1,u-d).
$$

Both kinds of extension have the same residual budget. Acting on the extra decision costs mass z. Waiting costs at least $(y+z)D$. Thus initialize the backward calculation with

$$
T_{d+1}=(Z-y)B+(r-z)C+\min(z,(y+z)D).
$$

At $t=d,\ldots,1$ let $o=F_{t-w}$ and $e=F_{t-w+1}-o$. If a release occurs now, the spent mass is $F_t-o$ and unspent mass is $1-F_t$. If a blank occurs, e expires. Consequently put

$$
\begin{aligned}
J_t &= (F_t-o)W_1(j-1,u-t+1)+(1-F_t)W_1(j,u-t),\\
T_t &= \min\left(f_t,\ A J_t+(1-A)[eW_0(j-1,u-t+1)+T_{t+1}]\right).
\end{aligned}
$$

The minimum accounts for a selective decision to act at t. By backward induction $T_1$ is a lower bound for the action, exact in the enlarged game if the terminal continuations are exact. Use the higher certified payoff of this group and the singleton. No claim of optimality within or beyond these candidates is required.

### Finding a good candidate

The floating search is optional mathematically. Here is why the proposed actions work well.

For fixed ordinary masses, write $\delta=D(1-C)-(1-D)B$. Against ending immediately the gain is $\min(z,(y+z)D)-yB-zC$. When $\delta>0$ and $0<D<1$, balance the two extension payoffs with $y=z(1-D)/D$ and take $z=\min(r,ZD/(1-D))$. This gives the feasible gain

$$
\min\left(r\,\delta/D,\ Z\,\delta/(1-D)\right).
$$

Use no extension for nonpositive gain. This is a feasible choice even when other splits would be better.

For a proposed start payoff x, try to equalize the two terms in each ordinary minimum. Set $f_1=x$. With $T_t=f_t$, solve the waiting equation forward,

$$
T_{t+1}=(f_t-AJ_t)/(1-A)-eW_0(j-1,u-t+1).
$$

If the group continues, set $f_{t+1}=T_{t+1}$. Each proposed mass and cumulative sum is affine in x. At each possible d require $F_d\le1$ and compare the required $T_{d+1}$ with the terminal expression above. The balanced gain gives two affine constraints. `Suggest` tries their intersections and the mass limit. It limits the search to 68 positions and omits some states far from the typical budget. These choices save computation and can weaken the certificate.

**Only the integer evaluation establishes the lower result.** Clamp proposed masses sequentially to the remaining ticket supply. Clamp y and z to the two eligible pools. `Verify` evaluates the resulting law from the end back to the start using the displayed minima, rounding nonnegative weighted costs down. The exact masses used by the sampler are those integers divided by S. A poor suggestion cannot improve the certificate unless its feasible action passes that calculation. Different floating proposals can give different valid lower values.

## Upper bound

[Front.cs](Front.cs) keeps many affine upper bounds and handles interruption at every intermediate decision of a release run. This extends the [previous single-line and uninterrupted-segment argument](../R013-persistent-bounds/proof.md#upper-bound-with-a-hidden-budget). All future payoffs here are upper bounds that the proposer can enforce given the known policy and observations.

### Three information states

With m positions left distinguish the following situations.

* After an artificial on report with the exact remaining count j known, use $V_m(j)$.
* After an artificial blank use a collection of quiet lines $Q_m(K)$, each valid for **every** conditional law with expected remaining count K.
* After a run has started but older checks may still be hidden, use lines $H_{m,t}(K)$. Here t more uninterrupted releases would reveal the whole past. The most recent indicator is on.

At the first release after a blank initialize $t=w-2=46$. If it occurs at i, then at decision $i+47$ the prefix covers through $i-1$, and the 47 on reports starting at i cover the rest. On another release decrement t. On interruption return to the quiet state immediately. Extra information may clear uncertainty sooner. Ignoring it for the bound is feasible.

At $t=0$ form any nonnegative line $f+bK$ with $f+bj\ge V_m(j)$ for **every** feasible integer j. Since the budget is then known to the proposer, it can use the appropriate strategy for each j. Averaging proves the line valid also before learning which count is realized. This step does not assume concavity of $V_m$.

### A hidden decision

With one decision left the line K works. Otherwise let x be the conditional probability of checking now. Acting costs x. For an on and an off successor choose valid lines from the preceding m row. If their mixture with the applicable transition probability has intercept f and slope b, waiting costs at most

$$
f+b(K-x).
$$

Indeed $K-x$ is the expected residual budget conditional on either next indicator, before learning any bit or other refinement. This uses the conditional simulation property. Affinity permits arbitrary posterior distributions within each branch. Balancing the decreasing line against x gives a new valid upper line

$$
(f+bK)/(1+b).
$$

For a quiet decision mix $H_{m-1,w-2}$ and $Q_{m-1}$ with on probability A. For a pending decision mix $H_{m-1,t-1}$ and $Q_{m-1}$ with on probability P. This includes the option to pursue later runs after an interruption. Every resulting line works globally, so one may retain several, discard any, or replace one by the constant c. No future run length is used.

### A known decision

Use zero at no checks and c at full remaining coverage. For an interior j the on successor is known. After a blank the proposer may skip the rest, sample a uniform remaining position, or use a quiet line. These give blank lines c, $K/(m-1)$ and $Q_{m-1}(K)$. For any chosen blank line q the waiting bound is

$$
P[xV_{m-1}(j-1)+(1-x)V_{m-1}(j)]+(1-P)q(j-x).
$$

Take the intersection with acting if the waiting line decreases. If it increases its maximum endpoint suffices. Each such bound and c is valid separately. The implementation selects a quiet or constant line by its value at j and also tests the uniform line. At the first position a release reveals the whole one-position past. Use this same known calculation with R and each quiet line, starting from the exact block budget.

### Upper arithmetic and line selection

Use scale S. Round intercepts and slopes of upper lines up separately. All expected remaining counts are nonnegative. For the known calculation round the waiting intercept up and the signed coefficient of x up before taking an intersection. `Mix` uses a signed arithmetic shift for a ceiling, including negative inputs. `Up` checks a proposed quotient against exact products and falls back to integer division. Checked conversions and 128-bit intermediates cover the products. The lower calculation uses the opposite shift direction for weighted payoffs. There all masses and values lie in $[0,S]$ in grid units and each sum represents disjoint path mass or a convex mixture.

The upper search follows 19 families of lines near different expected budgets. A target selects a neighboring secant slope for a known row. The intercept is recomputed by maximizing over **all** integer budgets. A target also helps decide whether to retain a quiet line or c. Floating target locations are heuristics. Neither the integer domination check nor any expectation requires the actual conditional budget to be near a target.

## What kind of boundary exists?

There is at least one actual equality with the target inside the reported bracket. One way to see continuity is to enumerate the finite extensive game, including complete causal pure plans and all valid-path observations. Allow private mixtures over pure plans. Both players remember their information, so sampling contingent random choices in advance represents behavioral play. The proposer's best response can depend on the known mixture. Every payoff entry is polynomial in $1/M$ because indicator transitions are affine in it. The finite maximin value changes by at most the largest absolute entry change. This proves continuity, including the whole-block endpoint in the reciprocal parameter.

In principle one can locate all changes by solving the corresponding finite matrix game parametrically. The reviewer mixes over feasible pure plans with nonnegative weights summing to one and maximizes a scalar bounded above by expected safety against each pure proposer plan. Enumerating linear-program bases yields rational functions of the reciprocal parameter where the bases are nonsingular. Determinants, feasibility inequalities, value comparisons and target comparisons change sign only at finitely many roots unless identically zero. Include singular endpoints separately. Thus the passing set is a finite union of intervals and points. This characterization is far too large to evaluate at the benchmark. It neither implies a unique crossing nor identifies the exact first one.
