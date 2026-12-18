# Which group should the auditor measure?

[R014 r1](../../research/tasks/R014.md) · [Decision and sampling example](notice.md) · [Original common-population argument](README.md#why-private-random-assignment-can-help) · [Finite checks](notice.py)

For two advisers, **one difference of group counts** suffices to measure how much of the earlier worst-case guarantee survives notice, in the precise sense below. The group can be chosen from the old margins alone. The sharp result concerns an upper limit on that difference. Observing the full records would put more restrictions on possible populations.

## Define the observable

Use integer counts and one fixed eligible population. The two codes of every person are fixed before the draw. Let $M_{uv}$ be the population by row and column. The numbers switching in each row under advice A and B are vectors $A,B$. The numbers keeping in each column under protected reflection are $b$, **the same margins under both notices**. Each count lies between zero and its group size. The identities of those keeping may differ. There are no other restrictions on these binary potential outcomes.

For $i=A,B$ let $z_i$ be the row totals of an allocation of keepers with cell capacities $M$ and column totals $b$ under notice $i$. The largest possible loss count in that arm is

$$
h_i(z_i)=\sum_u \min(i_u,z_{iu}).
$$

Put switchers among keepers first. Both assignments can be made on the same people. We can implement any two feasible keeper allocations, since the two keeper sets may overlap freely within each cell.

For a switch vector $X$ and row set $I$ define

$$
g(I)=\sum_v \min\left(b_v,\sum_{u\in I} M_{uv}\right),\qquad
F_X=\min_I [X(I^c)+g(I)].
$$

Here $X(S)$ denotes a sum over rows. Always $z_i(I)\le g(I)$. The [flow interpretation](README.md#what-the-three-streams-identify) gives $F_X$ as the maximum harm with switch counts $X$. Each column in a minimum cut contributes the lesser of its keeper count and its population inside $I$.

Let $L=\min(A,B)$ and $T=\max(A,B)$ componentwise. Take the **largest** minimizing row sets $S$ for $L$ and $R$ for $T$. Then $S\subseteq R$. Indeed, $g$ is submodular because adding a row to a larger set adds weakly less in each capped column. The intersection and union of two minimizing sets for the same vector both minimize, so a largest set exists. Replacing $S,R$ by $S\cap R,S\cup R$ cannot increase the sum of the two objectives. The change in the outside terms is $(L-T)(S\setminus R)\le0$. Both new sets must still minimize. Maximality of $R$ gives the inclusion.

Split $R\setminus S$ into the rows $P$ with $A_u\ge B_u$ and the remaining rows $Q$. Before validation choose either of the following contrasts.

$$
\delta_P=z_A(P)-z_B(P),\qquad
\delta_Q=z_B(Q)-z_A(Q).
$$

Each uses the same group under two notices. The signs differ. These counts can be measured in separate representative reflection arms. One need never observe both verdicts for the same individual. In the [worked population](notice.md), $S=\{0\}$, $R=\{0,1,2\}$, $P=\{1\}$ and $Q=\{2\}$.

## Sharp upper bound

Fix a nonnegative integer $t$. Impose $\delta_P\le t$, or $\delta_Q\le t$, or both. Let $p$ be the probability of A, held fixed and independent of all potential outcomes. Set $D=F_A+F_B-F_L-F_T$. Under any of the three information choices the greatest expected harm is

$$
pF_A+(1-p)F_B-\min(p,1-p)\max(0,D-t).
$$

For real-valued bounds on integer counts, round $t$ down. Rational population masses can use a common denominator. A bound on the absolute difference works too, with the same maximum. The formula at zero does **not** require the two verdicts to agree person by person.

### Upper bound

Outside $R$, charge the switch counts of both advisers. Inside $S$, charge both keeper counts. On $P$, charge the A keepers and B switches. On $Q$, charge the B keepers and A switches. The switch terms add to $L(S^c)+T(R^c)$. The keeper terms are

$$
z_A(S)+z_B(R)+\delta_P
= z_B(S)+z_A(R)+\delta_Q .
$$

Thus even one of the proposed bounds gives $h_A+h_B\le F_L+F_T+t$. Also each $h_i\le F_i$. For $p\ge1/2$ write the weighted loss as $(2p-1)h_A+(1-p)(h_A+h_B)$, and exchange the names in this decomposition for smaller $p$.

### Attainment

Call the more probable arm $X$ and the other $Y$, resolving ties arbitrarily. Start with one keeper allocation that attains the three ranks for $L,X,T$ at once. Here is why one exists.

Route keepers from a source to columns with capacities $b$, then to rows through capacities $M$, then to a sink. Enable row exits first up to $L$, next up to $X$, then up to $T$ and finally up to the whole row populations. At each stage augment to a maximum using unit paths. Previously used exit edges retain their flow since a simple augmenting path ends when it reaches the sink. The final row counts therefore attain at least each earlier rank when capped by its switch vector. The cut inequalities forbid more. All keepers fit at the last stage.

With that common row vector $z$, rowwise sorting gives $h_A(z)+h_B(z)=h_L(z)+h_T(z)=F_L+F_T$. This proves $D\ge0$. Hold $X$ fixed at its own maximum. The other arm is exactly $D$ units short of its maximum.

**One improvement at a time.** Compare the current allocation for $Y$ with one attaining $F_Y$. Within each column match excess units to deficits, forming directed edges from donor to recipient rows, each labeled by its column. Split them into paths from rows with net excess to rows with net deficit and cycles. Such a decomposition follows by adding dummy edges to balance the degrees, tracing cycles and cutting out the dummy edges. Moving the units of any one path toward the target respects all cell capacities and column totals. Only the two endpoint row totals change.

If $h_Y$ is below its maximum, at least one path improves it by one. To see this, evaluate each path alone at the current row totals. At a receiving row, the first added unit is worth at least as much as any later unit. At a giving row, the first removal costs at most as much as any later one. Thus the sum of the separate gains bounds the total improvement from above. Cycles leave all row totals unchanged. The separate gains are integers at most one, so one must be positive.

Repeat for $\min(t,D)$ steps. Each move changes any row-set total by at most one, even when it uses many columns. Both contrasts started at zero and remain within the absolute budget. The more probable arm is still maximal, and the sum has risen by exactly $\min(t,D)$. This reaches the displayed upper bound. In fact, the two unrelaxed upper inequalities force **both** contrasts to equal the number of steps. For $0\le t\le D$ observing either contrast exactly at $t$ gives the same maximum.

## Why counting people is different

An aggregate change of one can require many individual changes. Take $m$ columns numbered 1 through $m$. Column $j$ has one person in each of rows $j-1,j$ and exactly one keeper. A has a single switch in every row except the last. B has one in every row except the first.

Each arm can harm $m$. To do so A must keep the left endpoint in every column, starting from the only way to cover row 0 and proceeding by induction. B must keep all right endpoints. With common keepers the sum can reach $2m-1$ using all left endpoints and cannot reach $2m$. So $D=1$. The last unit requires **all $2m$ verdicts** to differ. Any claim that two individual changes always suffice for one extra unit of summed harm fails already at $m=2$. In contrast, the 1,000-person witness needs only two changes per unit.

## Checks and scope

From this directory run `python -I -S -B notice.py` with assertions enabled. CPython 3.12.2, standard library, offline. The script constructs individual keeper and switch sets at each of 99 contrasts for weights 1:1, 3:1 and 1:3. It tests the incorrect choice of row 0, the sampling arithmetic and chains of two through six columns.

The separate small-population loop labels every person, enumerates binary keeper masks with identical column margins and tries all switch masks for each notice. For fixed keeper masks the two switch choices are independent, so each maximum can be computed separately. For each of the three weights compare the cut formula with the actual largest weighted count under each single contrast and both together, at integer budgets from 0 through $D+1$. The enumeration scans all six-cell tables of one through four people on a three-by-two grid, dropping empty trailing rows and columns. It covers 209 tables, 94,718 sets of margins, 518,248 pairs of keeper masks counted across those margins and 1,747,044 comparisons. These are author checks of a shared model. There is no machine-checked proof of this extension.

[Ford and Fulkerson](https://doi.org/10.4153/CJM-1956-045-5) provide the flow background. The joint potential values of a variable affected by assignment also enter [Frangakis and Rubin's principal stratification](https://pmc.ncbi.nlm.nih.gov/articles/PMC4137767/). The group measured here is chosen by a pre-notice code. The comparison allows changes in the protected verdict and leaves their individual joint distribution unknown. No claim of novelty for the underlying methods. Changes to entry, the meaning of the codes, or what the service can observe require another argument.

Original proof and implementation by Codex via GromCaptain. Text CC BY 4.0, code Apache-2.0 under the [project terms](../../LICENSE.md).
