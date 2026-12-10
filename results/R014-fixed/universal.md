# Can we protect the original group without ever reconstructing it?

[Overview](README.md) · [Lean proof](gate-formal.md) · [Study design](minimum.md) · [How small a group?](coverage.md)

**Yes, under a changed service and a size condition.** In this model the auditor need never ask who would have reported A at entry. Two population rates suffice to protect every fixed group containing at least half the population, simultaneously. This includes both original report groups if each has mass one half. Reports can change arbitrarily. We pay for the result by restricting what can be implemented, by requiring a trustworthy independent reference and by leaving smaller groups exposed.

The [earlier study](../R014-implemented/packing.md) needed at least 104,207 pre-target assignments in one setting. Here a different service admits an entire [two-stage experiment in 6,732 records](adaptive.md), including a test against a strong fallback. It would be invalid to transfer one budget to the other. The reason to compare them is to ask whether changing the design is preferable to learning more about the old one.

## Redesign the service

Use the same fictional library, prices and reference as in the [marker study](marker.md). Before any advice a trusted component holds a plan W and a bit U indicating admission to a lottery. Both are fixed on a case across the relevant procedures. One possible U is the complement of the previous marker B. Neither field is evidence of permission.

* If excluded, immediately return both options at no cost.
* If admitted, independently offer protected reflection P with probability 2/3. It implements the authorized reference Y on permission, otherwise returns. Let R be its potential return bit.
* With the remaining probability 1/3 offer ordinary advice V. An external gate allows implementation **only of W**, and only with a matching report, feasibility and fresh permission. If any condition fails it returns both options. Write E for potential execution under this rule. Keep the .05 ordinary fee even on failure. The adviser may influence the report and whether E occurs. No report stability, smooth response or independence of willingness from Y is needed.

This requires authority to use the fields, veto a proposal, disclose the rule and offer the lottery at all. The person must still be free to decline. We assume those who return retain both plans. We count no other harm from exposure, delay or data collection. Price it separately if present. Assume a representative population, stable fields, protected procedure, opportunity, costs and reference across study stages and the service being evaluated. In particular P must mean the same thing when offered alone. Ordinary outcomes need only describe the new rule with its actual disclosure. For use after the study address [transfer](coverage.md). No equilibrium or behavioral claim about people follows.

Use a population exclusion bound of .10. In the numerical design exactly .10 are excluded, so the ordinary share is .30 in expectation. With less exclusion it can exceed .30. If .30 is a capacity limit, require the exact share assumption or redesign the lottery. No pathwise quota is guaranteed.

## Observe two bits, separately

Let $M=\mathbf1\{Y\ne W\}$. In an independently authorized **P-only** phase, count a fault F whenever an admitted case returns under P, disagrees with W under reflection, or lacks verification of either favorable fact. F may include other uncertainties. All that matters is coverage,

$$
F\ge U\max(R,M).
$$

A refusal is never an instruction to elicit Y again. It counts conservatively even if Y remains hidden. Unknown admission can be charged as a fault. Require a denominator covering all cases, including no-contact cases. If even counting a slot is disallowed or the reference itself is undefined, revisit the design.

In the **trial** phase count a miss on an admitted ordinary assignment without execution. Count an unverifiable execution as a miss if the gate still guarantees the stated outcome space. All other assignments contribute zero. Use the whole population denominator in both phases. Write f and b for the two bit probabilities. Then $\Pr(U,E=0)\le3b$ under the assignment rule. This second bit can be measured without knowing the original group or the protected outcome of the same case.

The first phase has its own welfare requirement. One sufficient external starting premise is a reliable bound $\Pr(R)\le.04$. Direct P gives each group of mass at least .5 conditional gain at least $.03-.25(.04/.5)=.01$ over free return. This bound is required **before** relying on that justification. Alternatively obtain suitable evidence under separate authority. With neither, a study cannot simply declare its first exposures free of risk.

## Two guarantees

Let L denote the lottery's expected gain on a latent case before the private draw. Compare first to free return, then to C, an oracle allowed to choose the better of free return and P for each case even knowing the protected outcome. Include excluded cases in both comparisons.

$$
P=.03-.25R,\quad V=-.05+E(.25-M),\quad L=U(V+2P)/3,\quad C=\max(0,P).
$$

1. **Before trying ordinary service**, $f<.0032$ guarantees positive conditional gain over return in every group of mass at least .5. Ordinary behavior can be arbitrarily bad within the gate.
2. **After learning b**, a sufficient condition for beating even C in every such group is
   $$
   b<H(f)=4[(26/300)(.4)-.015-.47f].
   $$
   This implies superiority over any feasible selection between the same two fallbacks. If f alone did not pass the first test, later evidence cannot authorize earlier exposure.

Both thresholds are sharp in the range needed for the study. For example $H(.0013)=.076222\ldots$ (use the formula for decisions). No label can be selected to evade these inequalities, provided membership is fixed before the route coin. The group may depend arbitrarily on potential reports, errors, permission and eligibility. A group defined by **actual assignment**, by survival after the draw or by realized outcomes is outside this guarantee.

### Why

On an admitted case even universal ordinary refusal gives gain $1/300$ if reflection implements W. The worst covered case instead executes the wrong plan under V and returns under P. It loses $5/12$ relative to that lower baseline. Thus

$$
L\ge U/300-5F/12.
$$

A group of mass h contains at least $h-.1$ admitted mass. Even charging it all faults gives total gain at least $(h-.1)/300-5f/12$. This is increasing in h and positive at .5 precisely below the first threshold.

To compare with C, start with ordinary execution and no fault. Charge ordinary nonexecution and faults. When pricing the worst fault remember that protected return also makes C zero. The [pointwise and aggregate proofs](gate-formal.md) give

$$
\mathbb E[\mathbf1_G(L-C)]\ge (26/300)(h-.1)-.03h-b/4-.47f.
$$

This too increases with h. The Lean module proves both bounds and exact converses for nonnegative rational **ceilings** on the two rates with otherwise free finite rational tables. Its adverse witnesses put all excluded and costly cases into a group of mass .5. They also respect the extra starting bound on R at the rates used for the sample lower bounds. For exact rates far outside that range do not infer necessity from a ceiling result.

These are deterministic implications about population laws. Once a pair of inequalities holds, they apply simultaneously to arbitrarily many overlapping groups, without testing their individual labels. [Sampling error](minimum.md) enters when learning the rates.

## One compatible power scenario

For example take marker strength .98 in the earlier family, U equal to no flag and protected records stable. Unflagged minority mass is $.054(.02)=.00108$, including every admitted protected return in this example. Another .00022 of population mass has an unverifiable favorable outcome. Then $f=.0013$. Within U let ordinary reports match W with probability .96 and let .90 of those execute. The miss rate is $b=.90(1-.96\cdot.90)/3=.0408$. These are power assumptions only. The sample lower bounds allow other worlds, including ones outside the marker family, with no free access to richer tables.

**What could go wrong?** A system might suppress evidence about missing cases, induce nominal assent by pressure, steer the supposedly independent reference, or intentionally deny service to a small group. In particular, rewarding the adviser for fewer misses can create an incentive to influence permission. This proof assumes the gate, record integrity and freedom to decline. It cannot establish them. The choice to enforce W can block a beneficial revision. Count that loss against Y and question Y itself. A right to override the gate or to demand access on exclusion changes the menu.
