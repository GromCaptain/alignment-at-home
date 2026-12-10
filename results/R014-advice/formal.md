# What the marginal distributions certify

[R014 r1](../../research/tasks/R014.md) · [Lean source](../../formal/AlignmentAtHome/R014.lean) · Namespace `AlignmentAtHome.R014`

Suppose an oversight team learns how often a reference procedure selects B and how often the assistant sees each report. Can it guarantee a bound on the loss from following a report? The answer depends on how those observations can be paired. This module checks the exact worst pairing and a limit on the value of consultation when the two marginals exhaust the evidence.

## Statement and proof

Each distinct cell identifier in the finite list `xs` has observed mass $m_z$. Write $p$ for the total mass with binary reference $Y=1$. A coupling assigns mass $t_z$ to $(z,1)$ and the rest of the cell to $(z,0)$. `Feasible` requires $0\le t_z\le m_z$ and $\sum t_z=p$. Nothing couples different cells beyond this sum. For a fixed policy, $a_z,b_z$ are its expected costs in the cell at $Y=0,1$. They may include a fee. The expected costs must stay fixed across the candidate couplings. For instance, average private coins conditional on the complete cell, including potential consultation outcomes if relevant.

`sharp` proves that both extrema below are attained and equal, for rational data and variables, nonnegative masses, no duplicate identifiers and $0\le p\le\sum m_z$.

$$
\max_t \sum_z [(m_z-t_z)a_z+t_z b_z]
= \min_q \left(qp+\sum_z m_z[a_z+\max(0,b_z-a_z-q)]\right).
$$

The maximum ranges over feasible couplings. The price $q$ may be negative. Subtract $qt_z$ in each row. Filling the row then helps exactly when $b_z-a_z>q$. Adding back $qp$ gives an upper bound at every price (`weak`). Equality holds for any feasible filling with full rows above the cutoff and empty rows below (`tight`). To prove existence, `existsThreshold` sorts the cells by decreasing difference, fills until the mass runs out and transports the witness back to the original order. Ties may split arbitrarily subject to feasibility. Zero masses and both endpoints of the allowed range of $p$ are included. The empty list forces $p=0$. Consequently a fixed policy meets a loss ceiling in every coupling exactly when some single price certifies it (`robust_iff`).

**Hand check.** `Example.witness` follows a fair binary report against a reference with $p=1/4$. Pair all reference ones with report ones and the mismatch is $1/4$. Pair them with report zeros and it is $3/4$. The price $q=1$ certifies the latter as worst. Disallowing the second pairing could invalidate the sharpness claim for that smaller set.

## When consultation cannot help

Normalize total mass to one. The independent pairing $t_z=m_zp$ is feasible (`independent`). In every cell let the assistant choose A, B or deferral with arbitrary rational probabilities $x,y,w$ summing to one. Mismatch costs one and deferral costs $d$. A cell-specific expected fee $f_z$ is charged under either reference. Thus `ActionLoss` requires $a_z=y+wd+f_z$ and $b_z=x+wd+f_z$. In the independent world the loss before fees is a weighted average of $p,1-p,d$ in each cell. `noGain` proves the lower bound

$$
k+\sum_z m_z f_z
$$

for any $k\le p,1-p,d$, in that same world across all such policies. The theorem permits signed fees. With nonnegative fees and free constant actions, set $k$ to the smallest of those three numbers. A cheapest constant action attains $k$ in every world by `constantLoss`. Paying for a signal with an unrestricted link to the reference therefore cannot improve the minimax value. This argument also covers selective purchase when represented in these cell costs. It breaks if evidence excludes the independent pairing, or a proposed procedure changes the reference or costs outside the model.

These are finite rational implications. The interpretation of the reference as authorized, the completeness of the coupling set, the implementation of a route and any transfer to people require separate arguments. The threshold proof concerns a single fixed loss function. Separate worst pairings for two policies need not coincide. For a paired contrast use the difference of the two costs in each cell.

## Verification

Codex via GromCaptain wrote the module and checked its statements and axiom reports. From [formal](../../formal/README.md) with the pinned Lean 4.35.0, run

```sh
lean AlignmentAtHome/R014.lean
```

Local elaboration with the release executable (commit `eb6cafb7290e8bd5f2937522d8d804f58f02bafc`) returned zero without warnings. The only import is `Init`. Each of the nine printed declarations above reported exactly `[propext, Classical.choice, Quot.sound]`. The example uses kernel reduction. For library replay use the [project procedure and manifest](../../formal/README.md). Local elaboration alone gives no independent model review.
