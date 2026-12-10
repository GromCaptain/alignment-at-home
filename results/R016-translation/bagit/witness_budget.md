# How many trusted labels buy partial receipt service?

Suppose a migration retains the same final bag in every possible issuance history. Within each known group of $k_i$ receipts, all $k_i!$ bijections to its known, distinct payloads are possible. Every combination across groups is possible. A trusted writer sees the original assignment and leaves one label. A deterministic reader receives only the label, bag and request. It must return the correct bytes or abstain, and it must serve at least $s$ distinct issued requests in **each** history. The identities served may vary with the label. Assume $0\leq s\leq\sum_i k_i$.

## Sharp bound

Write $(k)_r=k!/(k-r)!$. For one group the exact minimum is $(k)_s$ distinguishable labels. For several groups it is

$$
M^*(s)=\min_{0\le r_i\le k_i,\ \sum_i r_i=s}\prod_i (k_i)_{r_i}.
$$

**Lower bound.** There are $N=\prod_i k_i!$ histories. Fix a used label and choose any $s$ of the requests its reader serves. Say $r_i$ are in group $i$. Their outputs fix $r_i$ assignments in every history using that label. At most $\prod_i(k_i-r_i)!$ histories can share it. Even if different labels serve different identities, no label covers more than the maximum of this quantity over the allowed allocations. Dividing $N$ by that maximum gives the stated bound.

**Construction.** Choose a minimizing allocation and fix those receipt identities in advance. The writer records the ordered tuple of their distinct payload slots in each group. Exactly $\prod_i(k_i)_{r_i}$ combinations occur. The reader can serve these requests. A group with one remaining unmatched receipt also gives its last match for free. Thus asking for $k-1$ or $k$ in one group costs the same, and a known singleton needs no information.

For uniform service counts an optimum fills smaller groups first. To see this, maximize $\prod_i u_i!$ for unserved counts $u_i=k_i-r_i$ with fixed sum. Sort capacities in ascending order. Sorting the residuals the same way remains feasible, since exchanging an inverted pair respects both capacities. If $i<j$, $u_i>0$ and $u_j<k_j$, shifting one residual from $i$ to $j$ multiplies the product by $(u_j+1)/u_i>1$. An optimum therefore leaves at most one group partially served.

## Which service is being purchased?

In the receipt fixture Snow is a known singleton and the two Rain assignments are interchangeable in the final bag. For $s=0,1,2,3$ the label counts are **1, 1, 2, 2**. Snow alone meets the one-request contract. To promise a second request the writer must distinguish the two histories. That same distinction also serves the third request.

For groups of sizes 2 and 4, serving any two requests costs **2 labels**. Requiring at least one request in each group costs **8 labels**, by the same counting argument with both $r_i\geq1$. A total count gives no per-identity guarantee or service rate under an unspecified demand distribution. For nonnegative fixed weights and target $W$, minimize the same product over counts for which the sum of the $r_i$ largest weights in each group, summed across groups, reaches $W$. Every valid label meets this weight test, and recording those fixed highest-weight identities attains the bound.

The fixed-length information cost is $\lceil\log_2 M^*\rceil$ bits given a shared codebook, known group memberships and stable payload identifiers. This excludes storage for those prerequisites and for authenticating, versioning and delivering the label. A digest of the common final bag is identical across histories. A pre-migration label that binds the correct assignments must also come from a source trusted to record them. The count does not determine who has that authority.

Independent variation across groups is essential. If two size-two groups always flip together, two labels suffice for full service, compared with four for independent flips. A later trusted query can supply missing information. The original bound applies to the combined distinguishable evidence if that evidence is fixed and available before *every* request. A request-specific query needs a model of its own, including its answer, reliability and availability.

## Replay

Run `python -I -B witness_budget.py` with the [standard-library checker](witness_budget.py). Its oracle enumerates readers' full return-or-abstain tables, computes the histories each table can answer without error and solves minimum set cover by branching on an uncovered history. A cover yields an encoder by assigning each history any covering label. A second calculation requires the same served identities for every label. Neither cover calculation uses the formula.

On CPython 3.12.2, both optima, the formula and the greedy allocation agreed for 29 thresholds across seven group configurations. The single size-four group gave $1,4,12,24,24$ labels and groups $(2,3)$ gave $1,2,2,6,12,12$, in order of increasing service. Separate controls checked the per-group requirement, unequal weights and linked flips.
