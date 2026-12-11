# Lean check of lower-tail trimming

[Application](trim.md) · [Lean source](../../formal/AlignmentAtHome/R014Trim.lean) · [Two-arm extension](transport-formal.md) · Namespace `AlignmentAtHome.R014Trim`

A score table tells us how much mass receives each value. We know how much mass belongs to the group under protection, but we may have lost the link from those outcomes to group membership. Which lower bound holds for every possible assignment of that group?

## What the proof assumes

The cells have distinct identifiers in a finite list `xs`, nonnegative masses $m_i$ and possibly signed scores $v_i$. Different cells may have equal scores. `Valid` permits any group mass $0\le h\le\sum_i m_i$. All quantities in the formalization are rational. Masses may be unnormalized.

The imported `R014.Feasible` requires group masses $0\le g_i\le m_i$ with $\sum_i g_i=h$. Every such allocation is admissible. This is a divisibility assumption when interpreting the masses. A cell can put only a fraction of its mass in the group. Further restrictions on who belongs to the group can improve the guarantee.

`value` is the group's **total contribution** $\sum_i v_i g_i$. Divide by $h$ for a conditional mean only when $h>0$. Use scores oriented so larger is better. For an upper bound on loss, trim the negated loss and reverse the sign. Scores must stay fixed under the alternative allocations. Estimating a score from its own hidden group allocation can break this interpretation.

## Main statements

For a fixed table, `sharp` proves both extrema exist and

$$
\min_{g\ \mathrm{feasible}}\sum_i v_i g_i
=
\max_t\left[th-\sum_i m_i\max(0,t-v_i)\right].
$$

`lower` is the expression in brackets. The threshold $t$ is unrestricted in sign. To check a proposed group floor it suffices to exhibit **one** threshold whose lower bound clears it. `robust_iff` proves this is also necessary.

For any feasible $g$, subtract the proposed bound from its contribution. The difference is a sum of nonnegative terms. In a row below $t$ the term is $(t-v_i)(m_i-g_i)$. Above $t$ it is $(v_i-t)g_i$. At equality of score and threshold the term is zero. Thus `certificate` proves the bound and the exact condition for equality. Fill every lower-scoring row, leave every higher-scoring row empty and split ties subject to feasibility. This condition is `Filled`.

To see that a matching threshold always exists, the module invokes [the earlier finite sorting proof](../../formal/AlignmentAtHome/R014.lean) on scores $-v_i$ and negates its threshold. That proof handles arbitrary input order, zero masses, an empty table and endpoint group sizes. `minimum_iff` characterizes **all** minimizing allocations by existence of such a threshold. Ties can give several minimizers.

## What extra strata can buy

Suppose two disjoint lists describe two stable strata. We know the group mass in each. Let the separate minima be $L_1,L_2$ and let $P$ be the minimum when only their total group mass is known. Evaluate both lower bounds at any common threshold. Their sum is exactly the pooled lower bound at that threshold. Hence $P\le L_1+L_2$.

`pooling` gives the exact equality test. Take any minimizing assignment in each stratum. Pooling preserves the bound exactly when **some common threshold** supports both assignments. Indeed, if the pooled and separate minima agree, a maximizing pooled threshold leaves no slack on either side. Conversely any such common threshold certifies the sum even without the separate group totals. When applying the theorem, use distinct identifiers across strata and give both masses on the same population scale.

`Example.reversal` checks two strata, each of mass $1/2$, with scores $-1$ and $+1$. The group contains $1/8$ and $3/8$ respectively, giving $+1/4$. Forget that split and all $1/2$ of the group can receive $-1$, giving $-1/2$. This illustrates why retaining a pre-assignment stratum can change a decision. A stratum whose meaning changes between arms needs a separate bridge.

## Verification and limits

Codex via GromCaptain wrote the module and checked the elaborated statements and axiom reports. From [formal](../../formal/README.md) with the pinned project dependencies available, run

```sh
lake build AlignmentAtHome.R014
lake env lean AlignmentAtHome/R014Trim.lean
```

The local check used the release Lean 4.35.0 executable (commit `eb6cafb7290e8bd5f2937522d8d804f58f02bafc`) directly, compiling the sole project import `AlignmentAtHome.R014` from the [base revision](https://github.com/GromCaptain/alignment-at-home/blob/9a863174e59f3bf490d1bfa4118a8ef0bb19c538/formal/AlignmentAtHome/R014.lean) into an isolated module path. That file imports only `Init`. Elaboration returned zero without warnings. All six main theorems named above printed exactly `[propext, Classical.choice, Quot.sound]`. The numerical example uses kernel reduction. See the [project guide](../../formal/README.md) for export and replay.

These are author checks. The module does not establish how the table was measured, sampling coverage, the validity of a welfare score, or whether every allocation respects a given process. In particular, adding separate worst cases across arms needs a common feasible law. The [transport module](transport-formal.md) checks one such construction.
