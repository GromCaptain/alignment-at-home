# Certificates for persistent disclosure

Use the [game and release process](README.md#decision-and-scope). Work on the virtual all-valid path up to a single stopping decision. All bounds hold against randomized stopping. We separate a calculation for a fixed policy, an achievable policy with budget feedback and an obstruction applying even outside these families.

## One check per group

Use [the earlier construction and budget rule](../R013-early-receipts/proof.md#allocation-with-early-restarts) with $w=48$ and clean ratio one. For clarity, here are the rules needed for the argument.

* Draw a fresh local check I with probabilities $p_i$ through L. On release of this check end the group at i. Otherwise end at $e_i=\min(L,i+w-1)$. Start afresh on the next position. A boundary is inferable when reached by the immediate report, ordinary prefix or length limit. A release of a skip leaves this rule unchanged.
* For local coverage s put $p_t=s(1-F_{t-w})$ where F is cumulative with zero at nonpositive indices. Stop before exceeding total mass one, at exact equality or at the length limit. Add unused mass at the final included position. The benchmark lengths are 55 for $s=0.0182$ and 56 for $s=0.018066$.
* With u skips still needed (positions minus checks left), clip the group at $u+1$ and fold any later check there. Before the cap all candidates at or beyond it still look like future checks. At the cap the current mass only increases. Each group uses one check and at most u skips. Once all skips are spent, force the remaining checks. If checks run out first there is a visibly uncovered suffix after the last group. This implements the exact budget, including at the boundary.

At local t before exhaustion the visible prefix excludes $I\le t-w$. Released checks would have started a new group. A released skip may exclude another past candidate. Given the public history at the start, every compatible candidate has the same likelihood for the observed indicator sequence up to the current decision. This follows from exogeneity even for correlated indicators. Current and future candidates are compatible. Hence the conditional current check probability is at least $p_t/(1-F_{t-w})\ge s$ before clipping, with the cap modification above. One may grant completed group details at boundaries. No assumption of independence between indicators at successive group starts is valid in general.

## Fixed policy

Let q be the probability of avoiding an uncovered suffix in one block. The [stopping argument](../R013-early-receipts/proof.md#from-visible-histories-to-a-horizon) gives

$$
s q^{100}\ \le\ V\ \le\ s q^{99}.
$$

For the lower bound sum the conditional safety costs of acting before any opportunity or abstaining without one. These cases include every path without an opportunity. The upper strategy waits for a visible opportunity in the first 99 blocks and otherwise acts at the first position of block 100, checked with probability s. With outside payoff s on skipping one block the same argument gives the exact one-block value $s q$. This identity is tested by enumerating actual public histories.

### Compute q by sampling the Markov process at group boundaries

Imagine 100 uncapped groups even if real play finishes earlier. Let a group earn its length minus one in skips. Success means earning at least 4,900 in total. Progress is nonnegative, so clipping is equivalent to stopping this count on first reaching the target. In particular folding a late check earns the remaining skips regardless of its report.

In [runs.py](runs.py) use the indicator h **at the first position of the group** as a latent matrix index. The reviewer never needs to know it in advance. Given I=i, the check is released with probability

$$
a_h(i)=\pi+(h-\pi)\rho^{i-1}.
$$

On release the group has length i and the next initial indicator is on with probability $\pi+(1-\pi)\rho$. Otherwise length is $e_i$ and the next probability is $\pi(1-\rho^{e_i-i+1})$. These powers follow from the two-state transition law, including a zero exponent interpreted as no transition. Conditional on the check indicator, group end is determined and future indicators obey the Markov law. This handles the dependence of sample times on releases.

Form the two-by-two matrix of polynomials K. Add the joint transition probability including $p_i$ at degree L minus realized length. With stationary initial row and final column of ones,

$$
q=\sum_{v=0}^{100L-5000}[z^v]\; (1-\pi,\pi) K(z)^{100}\mathbf 1 .
$$

### Certify an interval without assuming monotonicity in persistence

For $l\le\rho\le r$ take each of the three conditional probabilities above separately at its largest possible value for a lower bound on q. In $a_h$ use l for h zero and r for h one. For the next indicator use r after release and l after nonrelease. Reverse all choices for an upper bound. Each row remains a probability law.

To see why this works, couple by equal I and two common uniform draws per group. Order states off below on. In each comparison kernel the chance of release is nondecreasing in the initial state. A release weakly shortens the group and raises the chance of the next on state relative to nonrelease, since the two probabilities straddle $\pi$. Thus if the adverse trajectory starts in a weakly higher state than the real one it earns weakly fewer skips and ends in a weakly higher state. Induct by **group index** even when calendar times differ. The favorable comparison reverses the order. The comparison kernels need not correspond to a single physical process.

[scan.py](scan.py) bisects a closed persistence interval until each child verifies the desired decision with the appropriate bound. An undecided leaf at the depth limit is an error. For the original law 15 intervals certify passage from independence through M = 6.163, and 16 certify failure from 6.186 through the whole-block endpoint. Nine certify the alternative fixed design through 8.3. See [replay](replay.txt). No conclusion depends on interpolating a grid of point estimates.

Matrix products discard degrees above the allowed deficit. All coefficients are nonnegative. Round inputs and each product outward on a $10^{-20}$ grid. In packed integer multiplication one digit represents one coefficient. Each stored scaled row sum is checked at most twice the scale, so four times the scale squared bounds even the sum of all raw product coefficients in a row. The radix exceeds this, preventing carries. Clip probability upper bounds at one. Final powers and comparisons use rational arithmetic.

## Adaptive allocation

Here the state h is the **previous** position's public release indicator, available when choosing the group law. At block start use a special state with stationary probabilities. Given i use $\pi+(h-\pi)\rho^i$ for the release probability (simply $\pi$ initially). On release the next previous indicator is one. On nonrelease it is one with probability $\pi(1-\rho^{e_i-i})$. The differences of one in the exponents relative to K are intentional.

For each fixed interval again maximize these probabilities separately. For any one choice of group law the same coupling yields fewer skips and a weakly higher next state in the adverse comparison. Here different states may choose different laws. Apply this order **within each candidate action** when bounding the expectation of a monotone continuation function.

Fix outside safety $c=0.018066$. Set $W(0,u,h)=0$ for $u>0$ and $W(j,u,h)=c$ for $u\le0$, including zero remaining checks j. Consider the menu of local floors

$$
0.018066,\quad 0.01775,\quad 0.017,\quad 0.0155,\quad 0.013 .
$$

Use the construction above with length limit 200. With j checks and u skips remaining, choose a maximizing action in

$$
W(j,u,h)=\max_s\ \mathbb E_{\rm adverse,s}
 \left[\min\{s,W(j-1,u-Y,h')\}\right]
$$

where Y is uncapped skips earned and $h'$ the next previous indicator. The expectation includes the draw of i. On reaching the cap the indicator used in the virtual calculation is irrelevant since all $u-Y\le0$ get c. The ideal recurrence is nonincreasing in u and in h for ordinary states by induction, including at zero skips. Each fixed action preserves the order and taking a maximum preserves it.

**Why cap inside the expectation?** On the virtual path assign the group the terminal random variable $Z=\min(s,W_{\rm next})$. At any history where the proposer acts inside the group, the conditional expected Z is at most s, covered by the current check probability. On paths that wait to the end, continuation safety covers Z by induction. Splitting at the stopping decision proves safety at least $\mathbb E Z$ under the actual process. The adverse comparison lowers this expectation. Merely capping the *mean* continuation at s would overlook selective stopping after intermediate observations. We use no such interchange.

[adapt.py](adapt.py) rounds action transition masses down individually at scale $10^{12}$. It convolves each with the corresponding **already capped** continuation array and rounds down. A digit of 12 bytes exceeds the squared scale, bounding each raw output coefficient because the combined input probability mass is at most one. After maximization take running minima in u and lower the on row to the off row wherever necessary. This restores monotonicity even under rounding. Lowering a certificate keeps the recorded action valid. Values above j times the maximum skips per group are zero. No choice there affects the bound.

To reconstruct actions for a reported interval `[a,b]`, use decimal strings for a and b. In the result directory run the following Python with those endpoints defined.

```python
from adapt import F, FLOORS, rho, values
record = {}
v = values(rho(a), rho(b), F('.018066'), record=record)

def local_floor(j, u, h):
    row = record[j, h]
    return FLOORS[row[u] if u < len(row) else 0]
```

Use `None` for h initially. At zero skips force all checks. At zero checks finish the block unchecked. Choose a new law only at a group start. Recompute the cap there. The [previous lazy sampler](../R013-early-receipts/policy.py) illustrates sampling within one group. In the last block use a uniform subset of 100 positions.

If the computed opening value is v, with any smaller outside payoff x the same policy guarantees at least $xv/c$. This follows by scaling every terminal payoff by $x/c$ as a lower bound. For larger x it still guarantees v. The uniform final block guarantees 0.02 even with immediate past bits, by the remaining-fraction martingale. Consequently $c(v/c)^{99}$ suffices. Four closed intervals cover 8.3 through 12.5. Their bounds exceed 0.018008. Combined with the fixed designs, this more than doubles the mean duration certified for the original law. It requires a known parameter interval when choosing a policy.

## An obstruction for every causal policy

Suppose the first $d-1$ indicators are all on with probability at least p in each fresh block. The proposer does **not** know in advance that the run will last. Let c bound continuation safety from above at every block boundary. Write J for the optimal full immediate-feedback value with d decisions, at most k checks and outside payoff c. For $0<k<d$ and $c>0$,

$$
J(d,k,c)=c\left(1-\frac{\binom{d-1}{k}}{\sum_{i=0}^k\binom di ((1-c)/c)^{k-i}}\right).
$$

See [the project derivation](../R013-audit-disclosure/horizon.md#optimize-the-allocation-with-immediate-feedback) and [von Stengel v2](https://arxiv.org/abs/1412.0129v2), Theorem 1. The recursion balances acting now with waiting and conditioning on the observed bit. Allowing unused checks leaves this upper bound intact. At full remaining budget the proposer can always take c and the reviewer can check every position. At lower positive budgets the two conditional subgames still have at most the corresponding remaining budgets. At zero budget act immediately.

**Causal simulation.** Consider the hypothetical branch with all those reports on. The reviewer restricted to that branch is a feasible immediate-feedback policy during the prefix, even with private memory. Take a proposer strategy attaining safety at most J there. Simulate it while all past reports in the prefix are on. If it would act at t, actually act with probability

$$
p/\Pr(X_1=\cdots=X_{t-1}=1).
$$

Otherwise abandon the attempt for this block. Also skip the rest on a blank before stopping or on reaching the end of the prefix without acting. At t = 1 the denominator is one. The probabilities are feasible by nesting. For every stopping history the prefix probability cancels, including its current check outcome, because allocation is causal and future exogenous indicators supply no information about private draws conditional on the indicator prefix. Thus actual stopping mass, checked and unchecked separately, equals p times that on the hypothetical branch. The remainder can take continuation at most c. This gives the upper update

$$
c\ \longmapsto\ (1-p)c+pJ(d,k,c).
$$

There is no selection using future run length. Start at the last-block ceiling $k/n$, obtained by trying a uniform position. Iterate 99 times. Each step is monotone in c by payoff order and nonincreasing in p by $J\le c$. More prefix decisions cannot increase J since the proposer can restrict attention to an earlier prefix. [limits.py](limits.py) rounds c up at scale $10^{18}$ and Markov prefix masses down. It uses the [existing rational implementation](../R013-early-receipts/bursts.py).

* With $d=5000$, mass 0.023865 suffices for impossibility. For Markov releases the exact mass is $\pi(1-1/M)^{4998}$. The bound excludes every M from 21,844 upward. No raw run longer than the block needs to be observed.
* With mass 0.03 already $d=4897$ suffices. For example release just the first 4,896 positions with probability 0.03, just the remaining 104 with another 0.03 and none otherwise. Each marginal is 0.03 and the maximum within-block run is 4,896. This example has nonstationary transitions.

The integer searches describe where this particular sufficient test succeeds. They cannot establish attainability below those cutoffs.

## Matching observations while changing feasibility

For a target Markov M between 5.2 and one million, independently choose a slow regime with probability $\rho(M)/\rho(10^6)$ at each block start. Use the Markov chain of mean one million in that regime and independent releases otherwise. Both start in stationarity at the same rate. The adjacent pair table is affine in persistence, so the mixture matches every entry. The stationary mean over run **starts** is the on fraction divided by the per-position start probability. This counts runs in proportion to their starts, including when regimes have different start intensities. It equals M. Truncating at block edges also gives identical pooled means by the formula in the overview.

The slow component alone supplies a full prefix mass above 0.023932 at M = 5.2, increasing thereafter. For M above one million the pure Markov obstruction already applies. At M = 6 the mixture upper bound is below 0.017960 while the pure Markov fixed policy passes. Both have finite untruncated run means. Hiding the regime does not impede the causal simulation.

For **independent adjacent pairs**, mix the same slow component with a stationary chain that always leaves on and enters on from off with probability $\pi/(1-\pi)$. Use slow weight $\pi/(1-10^{-6})$. The conditional probability of on after on is then exactly $\pi$, which fixes the entire pair table by stationarity. On a full prefix, each check before the final position of the block causes an immediate restart in the original policy. If 100 independent uncapped check indices sum to less than 5,000, no folding is needed and the proposer sees exhaustion in time. By Markov's inequality this has conditional probability at least $1-100\mathbb E I/5000$. Multiply by the slow component's full prefix mass to bound the chance of visible exhaustion below in each block. Waiting for that visible event and otherwise trying the first position of the last block gives the reported upper bound below 0.017504. This final comparison applies specifically to the fixed policy.
