# A classification using only which observations are possible

The [rate result](rate.md) uses independent delayed receipts to get an exact leading constant. There is also a coarser test for arbitrary finite observation trees. It recovers the power of the horizon even with correlated signals. It needs no optimization over real probabilities.

## Setting

Fix finitely many feasible pure schedules and finite observable histories on an all-valid block. At any reached decision the proposer can submit the terminal invalid entry or continue. On that attempt safety is binary and determined by the schedule and node. Equivalently one can split latent outcomes into the probabilities below. For node h and schedule i let $r_{hi}$ be its reach probability and $b_{hi}\le r_{hi}$ the joint probability of reach and safety on acting there. The proposer remembers its observations. Reaching h here is measured on the all-valid path. The observation kernel is fixed independently of the distribution over schedules.

One can include several finite scenarios by tagging each node with its scenario. The schedule distribution must work for all of them. A worst scenario may be selected afresh at each block after seeing the distribution, before the schedule draw. The proposer knows the scenario. The same test applies to a polytope of **whole path laws** via its vertices since a fixed stopping rule has affine payoff. A product of repeated copies of an unknown common channel need not be such a polytope.

## Remove unsupported schedules

Start with every schedule live. In one simultaneous round, for each node h with no live schedule having $b_{hi}>0$, mark all live schedules with $r_{hi}>0$. Remove their union. Repeat until nothing changes or nothing remains. The order within a round must never affect its marks.

* A nonempty stable set gives a **positive floor**. Draw uniformly over it, freshly each block. At every reachable node conditional safety is positive, with a common minimum by finiteness.
* If all schedules disappear in d rounds, the optimized one-block loss satisfies $c-T(c)=\Theta(c^d)$ near zero. For $d>1$ optimal B-block safety is $\Theta(B^{-1/(d-1)})$.
* For $d=1$ safety is at most geometric. If positive one-block safety is feasible it also has a geometric lower bound. If even one block has value zero it stays zero.

Here T uses the same continuation and termination convention as [the main proof](rate.md). The bounds concern designs allowed to depend on the horizon. A single fixed iid law can behave very differently.

## Proof of the order

For any law with one-block loss D, acting just on h gives

$$
c\sum_i r_{hi}p_i\le D+\sum_i b_{hi}p_i .
$$

Write $W_j$ for total probability removed through round j and $W_0=0$. Each schedule i removed in round j has a witnessing node h with $r_{hi}>0$ and all its supporting schedules already removed. Hence $cr_{hi}p_i\le D+W_{j-1}$. Sum over that round and use the smallest positive reach probability. Induction gives $W_j\le C_jD/c^j$ for $0<c\le1$, with finite constants independent of the law and c. Since $W_d=1$, the loss is at least a constant times $c^d$. This also rules out any positive limiting floor.

Conversely, assign a schedule removed in round j weight $(Kc)^{d-j}$, then normalize. Let H be the number of schedules and b the smallest positive joint success entry, when any exists. Take $K\ge H/b$ and $Kc<1$. At a reachable node let j be the latest removal round of any schedule reaching it. If $j\ge2$, at least one such schedule survived round $j-1$. There must have been support still live at the **start** of that round. Its weight is at least $(Kc)^{d-j+1}$. Total unnormalized reach is at most $H(Kc)^{d-j}$. Conditional safety is therefore at least c.

Only nodes reached exclusively by round-one schedules can cost anything relative to continuing. A single terminal choice loses at most c there. Their total contribution is at most c times the mass of round one, at most $Hc(Kc)^{d-1}$ since some schedule has weight one. For $d=1$ the trivial upper bound c on loss suffices even without any support. This proves both orders.

For $d>1$ the map is monotone and strictly positive at sufficiently small c, hence positive at every positive c. Iteration decreases to zero by the uniform lower bound on loss. Applying the mean value theorem to the inverse power $v^{-(d-1)}$ bounds its increments above and below by positive constants eventually. Summing proves the horizon order. For $d=1$ the lower bound on loss gives geometric decay. If $T(1)>0$, then $T(c)\ge cT(1)$ by scaling each stopping payoff, proving the other direction.

### The exponent also identifies which coefficient to compute

For a finite game there is in fact a leading constant. Enumerate the deterministic stopping policies in each scenario. Maximize a variable v over the schedule simplex subject to v being at most the expected safety against each such policy. Each constraint coefficient is affine in c, since only abstention has variable payoff. Add $0\le v\le1$ to make the polytope compact.

An optimal vertex exists. Enumerate full-rank choices of binding constraints, including the normalization equality. Cramer's rule gives finitely many candidate rational functions of c. Ignore identically singular bases. The other determinants, feasibility tests and pairwise value comparisons have constant signs on a sufficiently small punctured interval above zero, since there are finitely many polynomial roots unless the comparison is identically tied. Thus one rational function represents T throughout that interval. Boundedness removes any pole at zero. The order proof forces

$$
c-T(c)=K_0 c^d+O(c^{d+1}),\qquad K_0>0.
$$

For $d>1$ this gives $v_B\sim [(d-1)K_0B]^{-1/(d-1)}$ by the same increment argument. For $d=1$ and positive one-block value, put $q=1-K_0\in(0,1)$. Then $v_B/q^B$ tends to a finite positive constant. Indeed the successive ratios of that normalized sequence are $1+O(v_B)$ and the geometric upper bound makes the errors summable. This is a finite characterization. Enumerating all bases is generally expensive. The [receipt theorem](rate.md) computes the coefficient directly without such enumeration.

### Three different commitments

Even a single distribution repeated freshly for the chosen horizon attains the polynomial **order** when $d>1$. Choose a small target $c$ proportional to $B^{-1/(d-1)}$ and use the weights above. At c its loss is at most $C c^d$. The fixed-law map is monotone and 1-Lipschitz in the outside option since the coefficient is a skip probability. Starting at 1 and iterating B times therefore gives at least $c-BCc^d\ge c/2$ with a sufficiently small proportionality constant.

In contrast, fixing the distribution once for all horizons when no stable set exists leaves a reachable node with zero conditional safety in some scenario. Otherwise its support would survive every round by induction. Acting there and skipping otherwise gives at most $(1-p)^B$ for some fixed reach probability $p>0$ under repetition of that scenario. Horizon-specific tuning matters even if the schedule is held constant within each run. Allowing a different law for each remaining horizon can further improve constants, as [the two-slot example](decision.md) shows.

## Checks and limitations

[ledger.py](ledger.py) implements the simultaneous removal test for deterministic check success and explicit finite histories. [checks.py](checks.py) compares 336 rolling cases through seven slots with the independently derived prediction from the rate proof. Positive-floor cases retain a live set. Sparse cases with conclusive receipts take $k+1$ rounds, consistent with the sharp exponent. A separate example revealing the current schedule has depth one.

The test is polynomial in the explicitly listed reach and coverage arrays. Those arrays can be exponentially large in the number of slots. A tiny positive probability counts as possible. Without a trusted structural zero, finite observations alone do not generally identify the removal depth. The classification gives no useful universal crossover horizon or leading constant. Those depend on the actual probabilities.
