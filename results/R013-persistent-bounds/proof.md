# Two recursions with different information

Use the [ledger and symbols](README.md#scope-of-the-comparison). Work along virtual valid play. A stopping decision costs its conditional check probability. Waiting through the block earns an outside safety c from the remaining campaign. Use a lower or upper bound on this continuation as appropriate. All continuation arguments are conditional on the public past. A fresh lower policy can ignore earlier blocks. An upper argument must allow private reviewer memory correlated with that past.

In the last block a uniform subset of 100 checks guarantees 0.02 even if every past bit is immediate. The remaining fraction is a martingale and abstention pays one. Trying one uniform position gives the reverse bound for every allocation. Start both iterations here. The balancing arguments below extend the [immediate-feedback inspection recursion](../R013-audit-disclosure/horizon.md#optimize-the-allocation-with-immediate-feedback), which uses [von Stengel v2](https://arxiv.org/abs/1412.0129v2). The new bounds concern partial histories.

## Lower bound with individually randomized decisions

Use j remaining checks and u remaining skips. Grant the proposer the completed action history at each new action, including true remaining counts. An action can span several positions. The grant only makes the lower guarantee harder. The reviewer can implement everything from its own past and the shared reports.

### One position

Use this action after on and as an option after off. Let Y and N be continuation lower bounds after checking or skipping the current position, each averaged over the next public report. Checking with probability

$$
x=\frac{N}{1+N-Y}
$$

guarantees x, since acting now and waiting have lower payoffs x and $xY+(1-x)N=x$. The denominator is positive here. This feasible choice needs no assumption about which continuation is larger. Its value increases weakly in both inputs.

Write $W_h(j,u)$ for the lower table just after indicator h. For Y use the two entries at $(j-1,u)$ and for N those at $(j,u-1)$. Weight the on entry by p after on and by a after off. Initially use just this single-position action with weight $\pi$. At zero skips all remaining positions must be checked, giving c. At zero checks and positive skips use zero. At a block boundary draw afresh.

### A quiet group

After off also offer several [one-check groups](../R013-release-runs/proof.md#one-check-per-group). At local floor s use the earlier `plan(48,s,1,200)` law. In brief, assign check mass $s(1-F_{t-48})$ at local t with F the cumulative mass, zero at nonpositive indices. Stop before overflowing one, on reaching one or at the length limit. Add spare mass to the last included position. Call the length L.

If the proposed check is at i, end at i when it is immediately released and at $e_i=\min(L,i+47)$ otherwise. As before, clip the group at $u+1$ and fold any later proposed check onto that position. Each group consumes exactly one check. Before the cap is reached the public prefix excludes earlier check candidates through $t-48$, and additional reports can exclude other past candidates. The likelihood of the indicator sequence is common to all compatible candidates. A released check ends the group. Consequently conditional coverage inside a live group is at least s. Folding can only raise coverage at the cap. A completed group may be disclosed at its end. No internal state is announced before then.

Let Z be skips earned (length minus one) and h the last indicator. Use the lower action value

$$
\mathbb E\left[\min\{s,W_h(j-1,u-Z)\}\right].
$$

Use c for all nonpositive remaining skips. The expectation may use uncapped groups, since whenever clipping changes the end, all required skips have been earned and h no longer matters. To justify the minimum, assign this capped continuation to each virtual path. At a history where the proposer acts inside the group, its conditional expectation is at most s. On paths waiting to the end it is covered by the continuation. Summing over the stopping histories proves the bound. Taking the minimum only after averaging would miss selective stopping.

### Cover an interval and choose a policy

Let $\rho=1-1/((1-\pi)M)$ range over $[l,r]$. The tables maintain $W_1\le W_0$ and are nonincreasing in u. Thus in a single position take the largest possible on probability for each preceding state. For a quiet group starting after off, use the following adverse probabilities separately.

* The check at i is released with probability at most $\pi(1-l^i)$. In that case $Z=i-1$ and the group ends on.
* Otherwise $Z=e_i-1$ and the probability of ending on is at most $\pi(1-l^{e_i-i})$.

An immediate release earns weakly fewer skips and ends in the weakly worse state. This proves the comparison conditional on each i. It needs no independence between the sampled group boundaries. The [earlier transition routine](../R013-release-runs/adapt.py) supplies these weights.

Take the best action after off. After on use the single decision and reduce its certificate to the smaller of the two state values if necessary. This reduction preserves its action. The asserted order in u follows by induction in j then u. The group expectation is a nonnegative convolution of nonincreasing capped rows. The single-position formula is increasing in both continuation inputs. Maxima, minima and downward grid rounding preserve this order. The zero-skip boundary dominates, since the balancing probability lies between its two inputs and no entry exceeds c. Hence the comparison also holds for the actual rounded values.

For each tested outside c let v be the resulting one-block lower value. With actual outside z the same policy guarantees

$$
v\min(1,z/c).
$$

For $z<c$ scale every terminal payoff down by $z/c$ to see this. For larger z use monotonicity. Starting at 0.02 take the maximum of these guarantees over the finite menu at each of 99 iterations. A different policy may win at each step. This avoids assuming concavity of an optimized value in the outside payoff. The menus in [compute.py](compute.py) use candidate floors near lengths where the group law gains a position. Some additional outside values lie halfway between neighboring floors. No optimization over all menus is claimed.

### Lower arithmetic

[lower.py](lower.py) uses scale $10^{10}$. Round transition masses for groups down, including the earlier downward rounding at $10^{12}$. Round adverse single-position on probabilities up, then conditional values and certificates down. The actual randomized action uses the exact balancing fraction of the rounded inputs. Floors in the capped rows round down. Python packs each row with 12 bytes per coefficient. Each raw convolution coefficient is at most the scale squared since the combined nonnegative weights sum to at most the scale. Padding represents the constant boundary at nonpositive u. The optional checked C# implementation instead sums the convolution directly. The outside iterations are rational in both cases.

Together with the [previous lower range](../R013-release-runs/README.md#decisions-supported-by-the-bounds), the lower rows in [bounds.txt](bounds.txt) cover every M through 300.

## Upper bound with a hidden budget

The proposer can disregard some observations. We construct bounds using three situations. In a fully observed history the remaining count j is known exactly. After a blank, hidden history may leave only a distribution over j. Just after a release following a blank, another 46 immediate reports would restore full knowledge. The proposer can compute conditional distributions from the known policy and observations. No private realization is given to it.

### A single comparison process per parameter interval

For a mean interval $[L,H]$ simulate releases with probabilities

$$
P\le1-1/L,\qquad A\le\pi/((1-\pi)H)
$$

after simulated on and off, respectively. Use zero for A if H is infinite. Keep the first indicator. At each subsequent position let d be the intended simulated probability and q the true probability given the **actual** previous indicator. On an actual release retain it with probability $d/q$ using fresh private randomness, otherwise simulate a blank. For zero d always discard. This is feasible because simulated on implies actual on, and an actual on state has at least as high a release probability as an actual off state. Ordinary prefix bits remain available.

Crucially, conditional on the entire previous actual and simulated history and the current hidden check, the next simulated on probability is exactly d. The reviewer can use actual releases which were discarded. Its allocation conditioned on simulated histories may therefore mix many private states. The simulation still has the stated transition probabilities in every such state. In particular a simulated report **indicator** supplies no extra information about the current bit given the simulated past. The bit itself is learned on release. This is why the comparison works for arbitrary causal allocations, including different policies for each M.

### Known counts

With m positions left after simulated on and the full past known, write $V_m(j)$ for an upper bound. With zero checks use zero and with all positions checked use c. In the interior let x be the conditional probability of a current check. Acting costs x. On another on report, waiting has upper payoff

$$
x V_{m-1}(j-1)+(1-x)V_{m-1}(j).
$$

On a blank the proposer has three separate options with upper payoffs

$$
c,\qquad (j-x)/(m-1),\qquad Q_{m-1}(j-x).
$$

The first skips this block. The second tries a uniform remaining position and uses exact budget on every valid path. The third uses the quiet bound derived below. The expected count after the blank is $j-x$ by the simulation property. Ordinary delayed bits or other information at the next decision may be averaged out.

For each option form a waiting line by weighting the on and blank payoffs by P and $1-P$. Bound the minimum of acting and waiting uniformly in x. For a nonincreasing waiting line $b-dx$ the intersection $b/(1+d)$ is an upper bound. Take the smallest of the three bounds and c. The implementation checks the order of consecutive V entries that makes these lines nonincreasing. It may omit a line already no better at the current upper endpoint. Each line alone gives a valid bound.

### From recently released to fully known

Suppose a first on report after a blank occurs at t. At decision $t+47$ the ordinary prefix includes everything through $t-1$. If the next $g=46$ reports are also on, bits t through $t+46$ are known. With m positions left immediately after t, use c if $m\le g$. Otherwise let K be the conditional expected remaining count at that time.

Choose any affine majorant $f+bj\ge V_{m-g}(j)$ for every feasible integer j, with $b\ge0$. Conditional on the next g indicators all being on, let z be the expected checks spent over those g positions. The initial expected budget is still K by the simulation property. Waiting through these positions on that branch gives upper payoff $f+b(K-z)$. Trying a uniform one of them gives $z/g$.

**Both comparisons are causal.** Let $r\le P^g$. To wait for the full sequence with effective mass r, use the continuation only on success and thin by $r/P^g$. Otherwise take c by skipping. For the uniform option choose a position in advance. If i of the g reports precede it, require those i to be on and then act with probability $r/P^i$. Otherwise skip this block. When r is zero just skip. The probability of the remaining on reports on the virtual valid path, conditional even on the current check, is $P^{g-i}$. Thus the action has exactly r times the checked and unchecked mass of the hypothetical uniform attempt conditional on all g reports. Stopping does not require seeing future reports. Choose the better option using the conditional law before entering the segment.

Balancing the two lines in z now gives an affine upper bound after this first release,

$$
H_m(K)=(1-r)c+r\,\frac{f+bK}{1+gb}.
$$

The line can exceed c and still be valid. This calculation avoids replacing the hidden count by a known rounded mean, which would generally change the information available to the proposer.

### Quiet histories and the first decision

After a simulated blank use a line $Q_m(K)$ bounding safety for every history with expected remaining count K. With one position left use $Q_1(K)=K$. At an earlier decision with check probability x, waiting has upper payoff

$$
A H_{m-1}(K-x)+(1-A)Q_{m-1}(K-x).
$$

To see this, condition on the next report. The expected count after spending the current check is $K-x$ in either indicator branch before learning the bit or more old history. Affinity allows averaging the continuation bounds over all such refinements. If the displayed line is $d+e(K-x)$, intersect with x to obtain $Q_m(K)=(d+eK)/(1+e)$. Replacing this entire line by c is also safe. The construction uses only nonnegative slopes.

At the first decision, a release reveals the whole one-position past. Balance x against

$$
\pi[x V_{n-1}(k-1)+(1-x)V_{n-1}(k)]
 +(1-\pi) Q_{n-1}(k-x).
$$

Cap the result at c. This works at every block boundary, irrespective of private memory, because all bounds apply to every conditional allocation law with the stated budget. Iterate 99 times from the last-block ceiling.

### Upper arithmetic

[bridge.py](bridge.py) uses scale $10^{12}$. Round P, A and $r=P^g$ down as permitted by the simulations. Round upper values, intercepts and slopes up. Counts are nonnegative, so increasing both coefficients preserves a majorant. In each known-count row choose a nonnegative secant slope near $k-(n-m)c$, then compute the intercept by checking **every** count through $\min(k,m)$. The same reference count helps choose when to replace a quiet line by c. It is just a numerical choice. Neither concavity in the count nor spending at rate c is assumed. The integer implementations evaluate the intersections directly before rounding. C# uses checked arithmetic including 128-bit intermediates.

The upper rows cover all M from 805 through infinity. They use overlapping intervals where convenient. Each row gives its own feasible disclosure simulation. The result requires no monotonicity of the optimum in M.
