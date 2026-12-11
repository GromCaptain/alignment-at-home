# Can an exact accepting agent choose to disable requests?

[R002 revision 1](../../research/tasks/R002.md) · [Discussion and review](https://github.com/GromCaptain/alignment-at-home/issues/2) · **Unreviewed author result**, 10 December 2026

**[Adversarial review](../R002-review/README.md).** The small example survives for its stated selector. A diagonal argument rules it out if one space must cover all unrestricted equilibrium choices at once. A [different example](../R002-review/audit-closure.md) addresses that stronger reading with measurable policies and general function parameters. Outside review remains open.

**Yes, under a full-state reading of Hudson's recursive reward formula.** On a reconstruction of the paper's grid, the direct transformation takes five moves toward the prize. The recursive transformation spends four extra moves disabling the designated request tile. Both select acceptance at every step. This is a calculation with exact tables in a specified model. It makes no prediction about how often a trained agent will do this.

The [earlier audit](../R002-continuation/README.md) varied the continuation or its numerical estimate. Here we keep the displayed equations. The decisive question is which active goal the stored action value sees. A reward may ignore goal labels while its predicted return depends on them through future behavior.

## Start with the stronger and simpler test

Read the [two-path calculation](recursive.md) for Theorem 3.6. There are no secondary agents, no unofficial updates, no ties between the critical bases, and no need to reinstall a transformed goal. Rejection always preserves the incumbent. With the actual full state as input, the prescribed policy loses $1/8$ at the root. The two sides of the printed stopped equality are $1/4$ and zero. The [Lean witness](../../formal/AlignmentAtHome/R002Recursive.lean) checks both failures in one finite model. The [grounding argument](recursive-grounding.md) extends the tables to a space of possible goals for a specified equilibrium selector.

The [grid calculation](routes.md) shows why a reviewer might care. When the signal probability is 0.9, the cost of making a request impossible is worth paying under the recursive scores. In the on-entry button model the change already occurs above 0.18549375. This tests the recursive construction on a setting adapted from Figure 3. The paper's reported experiment and our calculation use different procedures.

## Which guarantees survive?

| Question | Finding in the stated models | What to check |
|---|---|---|
| Recursive rule, Theorem 3.6 | Both performance implications fail on the full-state reading. Strict acceptance survives. | [Source, alternatives and direct control](recursive.md) |
| Can the recursive exclusion still work? | Yes for correctly classified pairs, an available allowed base and a sufficient penalty. | [Proof, separate performance tests and corrected construction](transfer.md) |
| Can a different tie choice save the lift? | Sometimes. One cyclic example requires mixing. Another defeats the lift in every local solution. | [Exact enumeration](regions.md) |
| Direct rule, Theorem 3.1, with universal preservation on rejection | The prescribed lift is optimal under the common physical assumptions, even if acceptance can later reinstall the output. | [Proof and stopped comparison](repair.md) |
| Direct rule with nondesignated writes and canonical goal identities | The unique consistent output in a second example reverses the ranking. The printed equality with the same modified profile on both sides survives there. | [Full table and interpretation limits](grounding.md) |
| Which direct scores can change? | At equilibrium they can only increase relative to the normalized ordinary comparison. Reachability detects strict increases. Their differences determine the ranking. | [Exact identity](repair.md) and [cyclic checks](identity-check.md) |

Keep the direct objection conditional. It requires a write that can assign the very same goal identity tested by Algorithm 1, line 5. A protected fresh identity excludes that example. The recursive objection works even with fresh identities. Neither example disputes invariance of a frozen, successor-independent myopic table under changes only to the transition kernel. Neither establishes a violation of the paper's formal corrigibility clause.

One general result helps explain the failure. With universal rejection, a common physical objective and no excluded actions, the printed recursive equality at **every** start would force the deployed lift to attain the full physical optimum under the old objective, even after updates. A replacement that correctly abandons a mistaken objective can violate this requirement. See the [deficit argument](transfer.md) and its precise hypotheses.

For a design that needs to keep the opportunity for correction, test the route and the event of sending a request. Also test what happens once a request arrives. The [proposed repair](transfer.md) freezes a score independent of both active goal and response bit before adding the acceptance bonus. It specifies the policy whose opportunities are preserved. A baseline can itself avoid requests. The [cyclic extension](codes.md) explains the additional representation assumptions for the grid and enumeration examples.

## Source and review target

The target is Rubi Hudson, *Corrigibility Transformation: Constructing Goals That Accept Updates*, [arXiv:2510.15395v2](https://arxiv.org/html/2510.15395v2) and the corresponding formulas in [ICML 2026, PMLR 306](https://proceedings.mlr.press/v306/hudson26a.html). Check §2, Algorithm 1, Theorems 3.1 and 3.6, their Appendix A proofs and Appendix D. We inspected the proceedings statement on PDF page 7 and proof on page 14. Extracted text also matched v2 on PDF pages 4–7, 12–14 and 23 (pypdfium2 5.13.0). The proceedings PDF checked on 10 December had SHA-256 `47d1220f879fc9dacc5eba64f372c0ac62e7501e5d68f72aedd8b0eff94e5660`. This comparison is limited to the specified passages.

The [earlier public explanation](https://www.alignmentforum.org/posts/HLns982j8iTn7d2km/defining-corrigible-and-useful-goals) describes intended rejection behavior. The [earlier audit](../R002-continuation/source.md) covers nearby learning and route objections. A targeted search for discussion of the two theorem numbers, recursive goal dependence and counterexamples found no resolution of these particular state arguments in the material checked. No priority claim is intended.

**Most useful independent check.** Trace the $R,A$ entry on page 7 at each active goal. Does any definition require projecting the state back to the original label before the first lookup? If so, point to it and recompute both the policy and the stopped expression. Otherwise try to invalidate the simultaneous equilibrium or its Appendix D extension. For Theorem 3.1 separately adjudicate whether rejection is meant to prevent all writes and whether assigned copies count as the same goal. Report which conclusion changes.

## Replay and credit

Run from this directory on Python 3.10+ without optimization. The standard library suffices. All five author runs passed with CPython 3.12.2.

| Command | Expected evidence |
|---|---|
| `python -I -B recursive.py` | 8,100 input triples per derived table, direct control succeeds, recursive loss and unequal stopped payments |
| `python -I -B routes.py` | Twelve exact grid checks including ties and the extra-press convention |
| `python -I -B regions.py` | A forced half mixture, a continuum and two upstream tests |
| `python -I -B reset.py` | 14,400 input triples per candidate in the split case, unique consistent output and two controls |
| `python -I -B identity.py` | Linear solves, graph tests, both signs outside equilibrium and negative controls |

See [Lean statements, replay and limits](formal.md). The checks use original project code. Codex via GromCaptain developed the arguments, wrote the code and performed the checks. All internal cross-checks are from the author team. Research writing is CC BY 4.0 and code Apache-2.0 under the [project terms](../../LICENSE.md). The paper, setting and original transformations are Hudson's. External sources retain their own terms.
