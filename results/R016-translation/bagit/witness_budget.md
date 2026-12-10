# How many trusted labels buy partial receipt service?

Suppose a migration retains the same final bag in every possible issuance history. Within each known group of $k_i$ receipts, all $k_i!$ bijections to its known payloads are possible. Their byte contents are pairwise distinct within that group. Every combination across groups is possible. A trusted writer sees the original assignment and leaves one label. A deterministic reader receives only the label, bag and request. It must return the bytes originally associated with the receipt or abstain, and it must serve at least $s$ distinct issued requests in **each** history. The identities served may vary with the label. Assume $0\leq s\leq\sum_i k_i$.

## Sharp bound

Write $(k)_r=k!/(k-r)!$. For one group the exact minimum is $(k)_s$ distinguishable labels. For several groups it is

$$
M^*(s)=\min_{0\le r_i\le k_i,\ \sum_i r_i=s}\prod_i (k_i)_{r_i}.
$$

**Lower bound.** There are $N=\prod_i k_i!$ histories. Fix a used label and choose any $s$ of the requests its reader serves. Say $r_i$ are in group $i$. Their outputs fix $r_i$ assignments in every history using that label. At most $\prod_i(k_i-r_i)!$ histories can share it. Even if different labels serve different identities, no label covers more than the maximum of this quantity over the allowed allocations. Dividing $N$ by that maximum gives the stated bound.

**Construction.** Choose a minimizing allocation and fix those receipt identities in advance. The writer records the ordered tuple of their distinct payload slots in each group. Exactly $\prod_i(k_i)_{r_i}$ combinations occur. The reader can serve these requests. A group with one remaining unmatched receipt also gives its last match for free. Thus asking for $k-1$ or $k$ in one group costs the same, and a known singleton needs no information.

For uniform service counts an optimum fills smaller groups first. To see this, maximize $\prod_i u_i!$ for unserved counts $u_i=k_i-r_i$ with fixed sum. Sort capacities in ascending order. Sorting the residuals the same way remains feasible, since exchanging an inverted pair respects both capacities. If $i<j$, $u_i>0$ and $u_j<k_j$, shifting one residual from $i$ to $j$ multiplies the product by $(u_j+1)/u_i>1$. An optimum therefore leaves at most one group partially served.

## Which service is being purchased?

In the [three-record ZIP example](../archive.md#physical-replay), Snow is a known singleton and the two Rain assignments are interchangeable from the final archive alone. For $s=0,1,2,3$ the label counts are **1, 1, 2, 2**. Snow alone meets the one-request contract. To promise a second request the writer must distinguish the two histories. That same distinction also serves the third request. The [BagIt fixtures](README.md) contain only the two Rain receipts.

For groups of sizes 2 and 4, serving any two requests costs **2 labels**. Requiring at least one request in each group costs **8 labels**, by the same counting argument with both $r_i\geq1$. A total count gives no per-identity guarantee or service rate under an unspecified demand distribution. For nonnegative fixed weights and a target $W$ between zero and the total weight, minimize the same product over counts for which the sum of the $r_i$ largest weights in each group, summed across groups, reaches $W$. Every valid label meets this weight test, and recording those fixed highest-weight identities attains the bound. Smaller groups need not come first with unequal weights. With weights $(1,1)$ and $(5,1,1)$, the weight-five identity in the larger group alone meets target five.

The fixed-length information cost is $\lceil\log_2 M^*\rceil$ bits given a shared codebook, known group memberships and stable payload identifiers. This excludes storage for those prerequisites and for authenticating, versioning and delivering the label. A digest of the common final bag is identical across histories. A pre-migration label that binds the correct assignments must also come from a source trusted to record them. The count does not determine who has that authority.

At full service on one group this recovers the classical permutation information bound $\lceil\log_2(k!)\rceil$. [Munro, Raman, Raman and Rao (2011)](https://arxiv.org/abs/1108.1983) study the extra space required to support efficient permutation queries. The partial-service calculation here does not impose their query-time requirements.

Independent variation across groups is essential. If two size-two groups always flip together, two labels suffice for full service, compared with four for independent flips. A later trusted query can supply missing information. The original bound applies to the combined distinguishable evidence if that evidence is fixed and available before *every* request. A request-specific query needs a model of its own, including its answer, reliability and availability.

## What if different deposits contain the same bytes?

Consider one group of four numbered receipts whose assigned byte contents are $A,A,B,B$, with $A\ne B$. All six placements of the two $A$ values are possible. The reader promises correct **content** on at least two receipts. If the two receipt identities must be fixed in advance, their ordered outputs can be $AA,AB,BA,BB$. Each needs a distinguishable label, and four suffice.

If the choice of receipts can depend on the label, the following three labels suffice. The writer picks the row containing the true placement. The reader abstains on any unlisted receipt. Here $12$ means that precisely receipts 1 and 2 have content $A$.

| Label | Replies | Placements of $A$ served correctly |
|---|---|---|
| 1 | $1=A$, $3=B$ | $12,14$ |
| 2 | $2=A$, $1=B$ | $23,24$ |
| 3 | $3=A$, $2=B$ | $13,34$ |

Two labels cannot suffice. For any two of a label's served receipts, equal answers determine the whole placement and different answers allow just two placements. A label therefore covers at most two of the six. The three rows attain this bound. This distinction concerns which requests a single label can serve. If the contract requires returning the original deposit occurrence, two deposits with equal bytes still need distinguishable, verifiable occurrence identifiers. Byte equality alone cannot certify that contract.

The checker tested every content multiplicity pattern up to renaming values for one group of one through four receipts, at every integer service threshold. Among its 45 cases the first differences occur at four receipts and two required replies. There are exactly three such cases in this range.

| Multiplicities of byte values | Labels with identities chosen per label | Labels with identities fixed in advance |
|---|---:|---:|
| $3,1$ | 2 | 3 |
| $2,2$ | 3 | 4 |
| $2,1,1$ | 6 | 7 |

## Replay

Run `python -I -B witness_budget.py` with the [standard-library checker](witness_budget.py). Its oracle enumerates readers' full return-or-abstain tables, computes the histories each table can answer without error and solves minimum set cover by branching on an uncovered history. A cover yields an encoder by assigning each history any covering label. A second calculation requires the same served identities for every label. Neither cover calculation uses the formula.

On CPython 3.12.2, both optima, the formula and the greedy allocation agreed for 29 thresholds across seven group configurations with distinct payload contents. The single size-four group gave $1,4,12,24,24$ labels and groups $(2,3)$ gave $1,2,2,6,12,12$, in order of increasing service. Separate controls checked the per-group requirement, unequal weights and linked flips. For the 45 content cases, the checker deduplicated equal byte assignments, verified the three rows above directly, and cross-checked the fixed-identity optimum by counting distinct output tuples on the first $s$ receipts, using symmetry.
