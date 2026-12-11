# Exactly how many inspections, and can the next choice depend on a refusal?

[Population threshold](design.md) · [Fixed quotas](finite.py) · [Randomized allocations](mixture.py) · [Adaptive game](adaptive.py)

## One sealed population

A control unit of class $j$ has at most $c_j$ unregistered cases. There are $N_j$ units, identified by position within each class. For this decision, at least $L$ hidden cases are unsafe. On the favorable plan every unit is empty and can prove it. Up to $f$ of the $k$ distinct, randomly selected units can decline even on that plan. No personal receipts enter the experiment. Require a pass on the all-empty plan for every such refusal strategy. Allow the unsafe world unlimited refusals. Truthful proof of vacancy is impossible for a nonempty unit. All draws are without replacement and each true state is fixed before sampling. The target is a fixed endpoint. Do not retry until a favorable sample appears.

First use prespecified within-class quotas $k_j$. Let $H_j$ be the number of nonempty units. At least $L$ cases require $\sum c_jH_j\ge L$. The **exact minimax probability of an unsafe pass** is

$$
\max_{0\le H_j\le N_j,\ \sum c_jH_j\ge L}
\Pr\left\{\sum_j X_j\le f\right\},
\qquad X_j\sim\mathrm{Hypergeom}(N_j,H_j,k_j)
$$

independently between classes. The test passes precisely when at most $f$ drawn positions lack proof of vacancy. Any partial positive upper bound can be treated as unresolved in this test. Each nonempty draw is unresolved. The probability decreases as any $H_j$ increases, so only minimal unsafe vectors are needed.

For necessity choose a maximizing vector, distribute the nonempty units uniformly in their classes and give them enough cases to reach $L$. Make every drawn nonempty unit decline and every empty unit prove vacancy. Conditional on $x_j$ hits per class, their sampled locations are uniform. When $\sum x_j\le f$, an all-empty population can produce exactly this observation by selectively declining at those positions. With certain required passage on every allowed plan, no procedure can withhold passage on this event. Averaging over the hidden locations yields a deterministic configuration with at least the displayed error. Uniform sampling loses nothing in a class of otherwise indistinguishable labels by permutation symmetry.

For **fixed quotas** and a requirement of power $1-\beta$ on every allowed refusal strategy, multiply the displayed risk by $1-\beta$. Conditionally on the per-class hit counts under the uniform hidden configuration the drawn labels still have their original law. A randomized empty-plan strategy can choose a uniform subset of each sample of those sizes. Thus each feasible hit-count pattern must pass in expectation with probability at least $1-\beta$. An independent pass coin of probability $1-\beta$ on the acceptance event attains the bound. This deliberate extra abstention serves to state an optimality result. It need not be desirable operationally.

For example, with 90 units of capacity 1, ten of capacity 11, and $L=15$, the smallest fixed quota total at 5% risk and 95% required power is 24 for $f=\lfloor.02 k\rfloor$ (zero at this size). An optimal split is 15 and nine. At $f=\lfloor.05 k\rfloor$ there is **no** fixed quota total meeting both requirements, even inspecting nearly all the units. The integer refusal allowance grows with $k$. [finite.py](finite.py) checks every feasible total and allocation and independently enumerates 18,240 small labeled cases.

## Random quotas chosen after sealing

If the quota allocation itself is chosen using fresh private randomness, form the finite matrix with allocations $d$ as rows, feasible hidden vectors $h$ as columns and hypergeometric miss probabilities as entries $A_{dh}$. For certain required passage on every allowed empty plan the minimax risk among these nonadaptive designs is

$$
\min_x\max_h\sum_d x_d A_{dh}.
$$

The hidden configuration is fixed before the choice of quota. The earlier conditional argument yields the lower bound. Passing on at most $f$ unresolved draws yields the upper bound. [mixture.py](mixture.py) obtains the exact row mixture $x$ and a column mixture $y$ with $\max_h(x^\top A)_h=\min_d(Ay)_d$. These two inequalities certify optimality without trusting the search algorithm. A small rational simplex implementation finds the mixtures.

For two low units of capacity one and two high units of capacity two, $L=4,k=2,f=1$, every deterministic split admits an unsafe pass with probability one in some world. Choose both low units or both high units with equal probability and the worst risk drops to $1/2$. A prior putting equal mass on hidden counts $(2,1)$ and $(0,2)$ proves the lower bound. For the 90-and-ten example near the 5% decision, the optimal mixture risks with certain required passage and $f=0$ are 7.1253%, 5.9498%, and 4.9365% at 22, 23 and 24 inspections.

## Adaptive inspection can help despite strategic refusals

Here $k=3,f=1$. The custodian can withhold a valid vacancy proof even for an empty unit. An unresolved occupied unit can always decline. The auditor can decide the next class after seeing whether a proof arrived. Within-class units have no other public distinguishing features. A favorable all-empty plan with at most one refusal must pass with certainty. The chance of a false pass below refers to an unsafe **coverage** claim. The illustrative small games are far from a 5% certificate.

Consider three low units of capacity one and three high units of capacity three. It takes $L=6$ hidden cases to violate the coverage promise. The optimal nonadaptive mixture has risk $1/2$. The following three-inspection rule has **exact minimax risk $1/3$** even if custodians coordinate and strategically withhold vacancy proofs.

1. Choose a high unit uniformly.
2. If its vacancy is proved, inspect two different low units. Fail only when neither proves vacancy.
3. If its vacancy is unresolved, inspect the other two high units. Fail if either fails to prove vacancy.

Stop early when the decision is fixed. With all three lows and one high occupied the unsafe pass probability is at most $1/3$. With at least two highs occupied, it is also at most $1/3$. These cases exhaust the minimal unsafe configurations. For example, when a truly empty first high pretends to be unresolved, the remaining highs include an occupied unit in either case. Strategic silence there cannot force a pass.

For the converse, half prior mass on hidden counts $(3,1)$ and half on $(0,2)$ suffices. Place these units uniformly and decline only at occupied positions. Enumerate deterministic policies, since any private random strategy is a mixture of them before the experiment. There are at most $2^5$ class choices that matter, indexed by observation histories empty string, `0`, `?`, `0?` and `?0`. Here `0` means vacancy was proved. The remaining histories have irrevocably passed or failed. Conditional on a current class, the chance of hitting occupancy is remaining occupied count divided by remaining class size. Backward evaluation gives expected risk at least $1/3$ for **every** policy under this prior. [adaptive.py](adaptive.py) verifies the inequality in exact fractions. Past actions can be recovered from the deterministic policy and the response history. Under the symmetric prior, names within a class supply only additional randomization.

A second example shows why strategic withholding matters even for the choice of design. With four low and four high units, capacities one and three, $L=8$, the best nonadaptive risk is $1/2$. The adaptive game in which only occupied units withhold has value $9/20$. Allowing voluntary withholding by empty units raises the optimal adaptive risk to **$6/13$**. The code checks a matching mixed strategy and adversarial prior. A policy designed for the narrower game does not acquire its lower risk merely because nobody was required to answer.

**Why the small private game is exact.** At the second draw, if the first response was clear, another clear forces a pass regardless of the final response. If the first was unresolved, another unresolved forces a failure. Thus falsely withholding on an empty second or third draw cannot help a custodian obtain a false pass. Only the decision at the first empty draw can help. For a fixed private mixture the custodian sees the class drawn first and its occupancy. In an exchangeable design the best first-empty response can be encoded in two bits, one per class, for each hidden configuration. Solve the matrix over all $2^5$ audit policies and all hidden counts with those two additional adversarial bits. A mixture over those columns gives a lower bound against all policies by symmetry. A mixture over the rows samples uniformly within each class, attaining its upper bound even for a custodian who knows all true locations. Neither player sees the other's unrevealed random choices. The program also checks the saddle inequalities on the original matrix after eliminating dominated rows and columns. This finite enumeration is specific to three inspections and one allowed refusal.
