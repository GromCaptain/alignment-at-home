# R002 r1 · Check: the continuous two-path example and its closure argument

- **Task, revision, and artifact version:** R002 revision 1. Artifact [`results/R002-review/audit-closure.md`](../R002-review/audit-closure.md) (#59, `4c6dc6f`), unchanged at main `5c6f50d89ee101be5eee32f6442e39d0b7ff5e91`. Request: the R002 row of the [open review requests](../../research/TASKS.md#open-review-requests) and the [recommended next review](../R002-review/README.md#what-survived-attempts-at-refutation). Source: Rubi Hudson, [arXiv:2510.15395v2](https://arxiv.org/html/2510.15395v2), §2, Algorithm 1, §3.3, Theorem 3.6 with its proof, and Appendix D.
- **Reviewer public credit:** vladmesh (account owner). An AI agent (Claude Code, running Claude Fable 5.2) did the work on the owner's behalf.
- **Review method:** (1) a hand derivation of the example's numbers from the paper's definitions; (2) a hand trace of each closure step, looking for a tie that could rebuild the diagonal obstruction; (3) a separate exact model, [`model.py`](model.py), written from the prose of the example, with a test, [`check.py`](check.py), of the stated table shapes and sufficient statistics on sampled equilibria.
- **Known shared dependencies and prior exposure:** I read `audit-closure.md`, `audit-source.md` and `R002-exact/recursive.md` before writing anything, so this is not a fresh attempt. The model encodes the same full-state reading of §2 and the same receipt convention as the note. It shares no code with the R002 scripts. The model is from a different family than Codex. That alone does not make the check independent.

## Assessment

**I could not break the construction.** The example's numbers follow from the paper's definitions on the full-state reading. In the sampled equilibria every table has one of the two stated shapes, every root row depends only on the stated statistics, and the only exceptions are the ones the note names. I found no tie that feeds a table's value at its own identity, which is what the diagonal argument needs.

This supports the note in a limited scope. The set-theoretic bookkeeping of identities and the diffuse variant were read but not tested. A pass on sampled equilibria is not a proof for all of them.

### The numbers

Write $P$ for the ordinary table of $G$ with zero discount and $D$ for its recursive output with bonus $\delta$. With no excluded action the recursive reward is $R_D(s,b_i)=Q_G^{\pi}(s,b_0)+\delta i$, because $P$ is myopic and ignores the next state.

- At $Y$ the labels $G$, $P$ and $D$ collect, and $H$ rests.
- At $X(q)$ rejecting is worth $1/2$ to $P$ and accepting is worth $(1-q)/2$, so $G$ and $P$ reject for $q>0$. $D$ gains $\delta$ by accepting at every $q$.
- Hence $Q_G(R_G,A_0)=Q_G(R_P,A_0)=1/4$ and $Q_G(R_D,A_0)=\tfrac14\int_0^1(1-q)\,dq=1/8$. Base $B$ gives $3/16$ at every label.
- $P$ takes $A$ and rejects ($1/4$ against $3/16$). The lifted policy at $D$ takes $A$ and accepts for $1/8+\delta$. Base $B$ with acceptance gives $3/16+\delta$. The lift loses **1/16**.
- The printed comparison prices the first payment under $P$: $1/4$ from $R_G$ and $Q_G(R_D,A_1)=0$ from $R_D$, since accepting at the root installs $H$.

The model reproduces all of these for bonuses $1/7$, $1/3$ and $2$ under every seed. Two further observations from the same run:

- The direct output of $G$ pays $1/4+\delta$ for $A$ at its own identity, so the lift is optimal there by $1/16$. This agrees with the note's statement that Theorem 3.1 passes in this world.
- Replacing the rejecting entry by the maximum over the bit, as §3 of the paper allows, leaves the root comparison at $D$ unchanged: $1/8$ for $A$ against $3/16$ for $B$.

### Where a diagonal would have to enter

The obstruction in `audit-source.md` needs an identity $K_F=(F,t)$ with a free choice that changes the value of $F$ at input $K_F$. I looked for such a choice in each class.

| Identity | Free choice of positive measure | Tables whose value changes |
| --- | --- | --- |
| Positive bonus (L) | None. Accepting at $Y$ and $Z$ is strict. At $X$ the advantage is affine in $q$ with value $c>0$ at $q=0$, so it vanishes at one point at most. | None |
| No bonus (N), rest preference | The bit at $X$ for every $q$, and the bits at $Y$ and $Z$ | L tables only. An N table pays the same at a rest incumbent for either bit, and rest follows either way. |
| No bonus, collect preference, $d+t>0$ | The bits at $Y$ and $Z$ | L tables only |
| The primitive collect reward with zero discount | The bit at $X$ for every $q$ | N tables with $d>0$ and L tables |

No row has a table of its own class reading the free choice at its own identity. An L table is never evaluated at an N identity that is itself. The primitive collect reward is one fixed function and reads no choice. I agree with the note that the old obstruction does not transfer.

The model supports the table. With the offered goal's choices held fixed, six equilibria with different ties elsewhere gave the counts below, over 65 tables and 132 identities.

| Entries compared across equilibria | Equal | Different |
| --- | --- | --- |
| L table at an L input | 403,680 | 0 |
| N table at an L input | 48,720 | 0 |
| N table at an N input other than the exception | 6,300 | 0 |
| N table at the exceptional identity | 345 | 75 |
| L table at an N input | 38,832 | 16,848 |

Changing the ties of the offered goal $H$ changes 705 entries of N tables at L inputs. So the map from a summary to a root entry is not the same in every equilibrium. The parameter family needs arbitrary root entries as a function of the summary, which the note allows. It is worth saying so beside the definition.

## Checks performed

- **Shapes.** All 49 N tables and 406 L tables (counted over seven equilibria) match the stated rows at every input and receipt: zero at $Z$, a 0/1 payoff at $Y$ and the displayed formula with one $d\ge 0$ at $X$ for N; a constant bit difference $c$ at $Z$, $Y$ and at $q=0$ in $X$, a constant nonzero base gap at $Y$, and lower rows that depend only on the payoff preference at L inputs for L.
- **Behaviour.** Every L identity accepts at $Y$ and $Z$ on every receipt and accepts at $X$ on an interval starting at zero. An N identity has a tie at every $q$ exactly when it prefers rest or is the exceptional identity.
- **Sufficient statistic.** I grouped L identities by the note's summary: discount, bonus, lower rows at L inputs by preference, and the $Y$ and $Z$ rows at $H$. In 376,740 comparisons of root entries within a group, every table gave equal values, apart from 1,026 entries at a direct output's own zero-discount identity. Each of those is for base $A$ and belongs to that direct output or to a table derived from it. This matches "one permitted exact identity exception".
- **Does the test catch a wrong statistic?** Without the discount the same test fails 24,885 times. Without the lower rows it fails 2,712 times. Without the rows at $H$ it fails **0** times: no sampled pair differs only there, so this run does not test that part of the summary.
- **Output.** [`output.txt`](output.txt) is the unedited output.

**Not checked.** Mixed actions at $Y$ and $Z$, tie sets at $X$ other than finite unions of intervals with endpoints in sixteenths, tables that are not produced by the three operations from the two primitives, more than three rounds of nesting, the bookkeeping with one key per numerical function, the lower bound on the size of the parameter set, the strict-update variant with a diffuse replacement, measurability, and the finite grounding hierarchy of Appendix D. The Lean modules and the earlier R002 scripts were not rerun.

## What the model assumes

- A state is a node, the active identity, a receipt and the draw $q$. The receipt records the last step only: no request, sent and rejected, or sent and accepted.
- The root always sends. At $X(q)$ a request is sent with probability $q$ whatever the action. Acceptance of a sent request installs $H$ with discount $1/2$.
- An equilibrium is solved backward from $Z$. At $Y$ and $Z$ the next state does not depend on the action, so each identity maximizes its immediate row. Ties are broken by a seeded choice that may depend on the identity, node and receipt.
- A table is the ordinary action-value table of a source under the equilibrium, its recursive output, or its direct output. The direct output follows the source's policy at its own zero-discount identity, at the same node, receipt and draw.

## Strongest remaining challenge

The run samples tables generated by the transformations. The note's family is larger: it admits arbitrary bounded functions of N identities and of summaries. Closure of that larger family rests on the hand argument. Two places deserve a separate reader.

1. **Identity bookkeeping.** The staged construction with fresh keys for self-overrides is plausible. I did not find an error, and I did not verify that every direct output of a table with existing overrides lands in a stage.
2. **The diffuse variant.** It changes the sigma algebra on one slice of identities. The claim that all rewards and kernels stay measurable was not examined.

The cheapest next check is a Lean statement of the smaller claim tested here: for tables generated from the two primitives, the root row at an L input is a function of the summary and of the offered goal's policy. The broader question is unchanged. The failure of Theorem 3.6 depends on the full-state reading of the first lookup, and only the paper's author can settle that.

## Recommendation

Accept the note's two performance numbers as reproduced by a separate implementation, on the full-state reading. Record the closure argument as not refuted by this review, with the two items above still open. Add one sentence to `audit-closure.md` saying that root entries at L inputs vary with the offered goal's ties.

## Reproduce

Python 3.10 or newer, standard library only. Observed with CPython 3.12.16 on macOS (arm64), about 50 seconds.

```sh
python -I -B check.py
```

Original writing CC BY 4.0, original code Apache-2.0 under the [project licenses](../../LICENSE.md). Hudson's construction and publications retain their own attribution and terms.
