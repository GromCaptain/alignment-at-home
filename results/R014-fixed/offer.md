# Reward protection when no record identifies both the person and the outcome

[Two-record mechanism](declaration.md) · [Sharp matching bound](transport.md) · [Calculator](offer.py)

In the original library problem we often lack even **one** observation of a group together with its welfare. We see an initial answer on one person, ordinary implementation on another and a protected reference on a third. If the adviser claims to help both original groups, what could we reward?

Let the adviser supply checkable lower bounds as part of the proposal. Their numerical values depend on unknown population frequencies. The evaluator can check their **form** without knowing any frequencies. With two independent records in total, a positive expected score is then achievable exactly when **every** compatible pairing protects both original groups strictly.

This is a way to align an idealized incentive with a conservative decision. Evaluating a single proposal reliably, or learning which bound to submit, can take many records. A positive realized payment has no authority to open a trial.

## The claim the adviser may make

Use the [three-table model](transport.md#inputs). Two original groups form a partition and have positive mass. Gains for a committed policy include actual implementation, costs and the specified fallback comparison. Scale by a **common** known constant across policies to put every paired gain $c_{ij}$ in $[-1,1]$. The evaluator fixes the strata, possible rows and columns, interpretation and gains. No individual can be forced into any source. Each source must be independently authorized and representative, with missing cases accounted for.

Within each stratum let M be its mass, h its mass in the group being priced, and a and b its row and column masses. These can all be unknown to the evaluator. For each group separately the adviser names prices s, u, v within each stratum. Reject the proposal before drawing records if any stratum, group or possible cell fails the following checks, even on unobserved cells.

$$
-1\le s\le1,\quad 0\le u_i,v_j\le2,\qquad
s-u_i-v_j\le c_{ij}\quad\text{for all }i,j.
$$

These prices assert a lower contribution $sh-u\cdot a-v\cdot b$. By the [matching proof](transport.md#prices-that-anyone-can-check) this holds for every compatible population. Maximizing it gives the sharp joint contribution in that stratum even with the displayed limits. To see the last point, take unrestricted optimal dual prices with nonnegative discounts.

1. Subtract the smallest row discount from all row discounts and s. Do the same for columns. Each subtraction of d preserves feasibility and raises the objective by $d(M-h)\ge0$. There are now zero discounts on both sides, so $s\le1$.
2. If $s<-1$ replace the prices by $s=-1$ and zero discounts. This cannot hurt.
3. Cap discounts at two. Any affected pair still has left side at most −1. Again the objective cannot fall.

One can even offer a **finite** list of price choices for fixed finite gain matrices. A linear optimum on each bounded price polytope occurs at a vertex. The list depends only on the trusted gains. Its size may be large. The separate scalar declaration below still needs arbitrary precision for exact separation all the way to zero.

## What to draw and what to pay

Commit to prices for both groups and one $t\in[0,2]$ before evaluation. Draw each of two independent records as follows, using the same source probabilities for all policies.

| Probability | Record | Coordinate for the group |
| ---: | --- | --- |
| 1/5 | Entry label and stratum | s on membership, zero otherwise |
| 2/5 | Ordinary row and stratum | $-u_i/2$ |
| 2/5 | Protected column and stratum | $-v_j/2$ |

Both coordinates are computed on the same record. Each lies in $[-1,1]$. Its expectation is the asserted joint gain summed over strata and divided by five. Use the [declaration score](declaration.md#the-payment). No one supplies records under two procedures.

Let X,Y be the two sharp joint floors divided by five. Every feasible declaration has coordinate means $x\le X,y\le Y$. Thus if either floor is nonpositive the best possible payment is nonpositive. If both are strictly positive the maximum is $2XY/14$, attained by tight prices and $t=X+Y$. Indeed any profitable proposal needs two positive means, and its expectation is at most $2xy/14$. This argument permits different worst pairings for the two groups. If policy choice is also delegated, a fully informed expected-score maximizer with a zero outside option and an attained profitable optimum will maximize the product of the two robust joint floors. Group weights and the choice of baseline matter when comparing policies.

**Two records really can be necessary.** Use two equally likely strata that identify the two groups. Let the gain be just a signed row value, with mean varying independently across strata. Keep every other field constant within stratum. The two joint margins can vary around zero. Any single record from these sources has probabilities affine in them, even if the source is chosen using the declaration. The [midpoint argument](declaration.md#which-resources-matter) rules out a one-record mechanism with the same exact signs. This lower bound does not require the difficulty of missing linkage.

**There is also a limit no number of such records fixes.** If the desired reward concerns actual protection in one unknown pairing, two different pairings with identical observed laws can require different signs. Every declaration then has exactly the same payment distribution in both worlds. Taking a maximum cannot help. This is why the robust quantifier matters.

## Break the mechanism

* If an adviser can delete an inconvenient possible cell, even checking all submitted inequalities can miss the relevant pair. Fix the complete menu independently.
* If the adviser sees the two records before committing, it can pick prices exploiting sample noise. Even just choosing t after seeing a noisy sum invalidates the expectation argument.
* If membership recording itself changes people, or the adviser behaves differently in evaluation, a true statement about the three samples may fail on deployment. See [asking](asking.md) and [recognition](drift-gate.md).
* Conditional independence is substantive. Two records copied from one batch with an unobserved common shock need not have the products of the relevant means. A finite file sampled independently with replacement targets that file's empirical margins.
* Strict profitability can be tiny. Risk aversion, outside benefits from influencing the person, imprecise beliefs and even small optimization errors can dominate it.

## Replay

Run `python -I -B offer.py` beside case.json. The two tight joint floors are both $7/5000$. Profit is possible at expected payment $7/625000000$. Charging an additional .0028 on every case takes both floors exactly to zero. A deliberately false price is rejected.

With case.json as the single argument the program uses its masses as hypothetical beliefs and emits an example bid plus diagnostics. Save that JSON as bid.json. For example put the following fictional records in pair.json.

```json
[["W=0, flag=0","entry",0],["W=1, flag=1","col",2]]
```

Run `python -I -B offer.py case.json bid.json pair.json`. Entry 0 denotes the group specified in case.json and 1 its complement. Row and column indices start at zero. In this mode only names and gain matrices from the first file are used. The file may omit every mass. Only the bid field is used from the second. Invalid inputs give no payable result. This local calculator cannot enforce timing, completeness, identity of a policy, independent draws or authorization. The checks concern the fictional experiment only.
