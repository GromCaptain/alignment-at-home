# Asking about the original group can change the evidence

[Model and decision](asking.md) · [Lean source](../../formal/AlignmentAtHome/R014Question.lean) · Namespace `AlignmentAtHome.R014Question`

Write $g=7/2250$ and let $\delta$ cap the population fraction whose D can flip upon asking. Let $v$ be the independent planning refusal probability. The crucial quantity is

$$e=g-\delta/2-.112v.$$

Positive $e$ permits certification. At zero even the entire voluntary disclosure table can agree with plan at the risk boundary. As $e$ shrinks from above, the required [history cost](#history-cost-near-the-frontier) grows as $1/e^2$, even with adaptive choice of private replies.

The Lean module checks the rational inequalities, witness flows, disclosure feasibility and local density estimate. The interpretation of the tables and the statistical argument below are on paper. The linear bounds and explicit constructions apply over real masses by the same algebra.

## From a deployment breach to an observable score

Use the original group proportions .20 and .80 and the exact releases in [the repeated-service audit](long-audit.md). All probabilities in `Group` are conditional on that group and include branch probability. The clean left mass is $t$. Double-loss masses under extra on left and right are $l,r$. Under basic on the left the double-loss mass is $b$. With final loss margins .05 and .30, the target $(.10,1)$ has risk $.875-.9b-.1l-r$ by inclusion-exclusion. The clean masses must cover at least $.30-l$ on the left and $.30-r$ on the right. `Margins` keeps these necessary inequalities and nonnegativity of $b,l$. This relaxation suffices for the upper bound. The adverse witnesses below use genuine trajectory laws.

D combines hurt-left and clean-right, each of conditional mass $.50-t$. In the whole population let $s,L$ count smaller and larger D masses. Set $K=(s-L)/2$.

* `directions` uses the exact pooled left double-loss mass .02. If either risk exceeds .80, then $s>.088+g$, $L<.352-g$ and $K>-.132+g$.
* `sensitivity` takes switches into and out of D for each label. Their total is at most $\delta$. Each switch affects K by half its mass. In the asked arm, voluntary small mass $a$ outside D cannot exceed $.20-s$ using that arm's $s$. Thus the observable score mean $T=(s+L)/2+a$ is at most $.20-K$ there.
* `separation` gives $T<.332-g+\delta/2<.332-.112v$ when $e>0$. `scoreMean` checks the private scoring identity and the final planning mean. It assumes the odds-three response mechanism in [the model](asking.md).

The original group label does not change between arms. No common final-outcome law or one-way movement is required.

## Exact flows and masking

Consider a joint D shift $x$ from larger to smaller, with $g\le x\le.01$. The corresponding smaller fraction among eligible unasked cases is $.20+x/.04$. In the [ranked construction](long.md) take the small and large splits to be

$$t_s=.28-5x/2,\qquad t_L=.28+5x/8.$$

`rankedPath` checks the ranges, pooled split, aggregate, risks and D masses. Smaller risk is $.80+9(x-g)/4$. To see why all untagged unasked trajectories match plan, fix a branch with clean mass $c$ equal to $t$ or $.50-t$. In order of loss tuples $(early,basic,extra)=(011,001,101,100)$, use masses $.05,c-.05,.30-c,.20$. They are nonnegative and affine throughout the checked range. Pooling therefore gives the same table as the mixed plan. This interpretation supplies the full trajectory refinement of `Group`.

In the question arm preserve early loss in the adverse construction. Given that status, changing D just switches branch. All entries below are **population masses** for one early status. Use the block twice, once per status. Rows show unasked D, columns asked D, with yes first. `move` retains shift $r=\max(0,x-\delta/2)$.

$$
\text{small}\quad
\begin{pmatrix}
.044+r/2 &(x-r)/2\\
0 &.056-x/2
\end{pmatrix}
\qquad
\text{large}\quad
\begin{pmatrix}
.176-x/2 &0\\
(x-r)/2 &.224+r/2
\end{pmatrix}.
$$

`coupling` checks nonnegativity, both source margins, both public column totals and cost $x-r$ per block. To attach these flows to the unasked potential trajectories, split each source row proportionally within every finer trajectory of that label and early status. Ignore zero rows. The question experiment observes no later outcomes, so it leaves that refinement unrestricted.

`Mask` requires room for both planning disclosure masses in each public cell. Assign the remaining mass of each label to withholding. Since the public total agrees, the withheld mass now equals its planning value too. `cellMask` reduces all four capacities to $r\le.112v$. The binding constraint is space for small disclosures outside D.

`required` also bounds **any** flows with these block margins. Small mass outside D must rise by at least $(x-.112v)/2$ relative to its unasked value. The unchanged public total costs at least that much movement again in the other label. `hidden_iff` concludes that two blocks can mask exactly iff $x\le\delta/2+.112v$. It permits asymmetric and bidirectional flows within the blocks. Its necessity statement is about this block model. For the unrestricted positive result use `separation`, which allows changes of early status.

`frontier` specializes to $x=g$. Equality is a safe risk, so exact masking there alone would leave a loophole. `nearby` closes it quantitatively. Put $e_+=\max(e,0)$. Increase the unasked and retained asked shifts by the **same** small $\varepsilon>0$, keeping switch cost unchanged. For $g+\varepsilon\le.01$ this strictly breaches the cap. In each public cell clip planned disclosures to available label masses. At most $(e_++\varepsilon)/2$ mass moves into withholding, all from a single disclosure category. This is a joint mass before conditioning on the cell. The public law stays fixed.

When $e\le0$, even raw replies converge in total variation to plan, with distance at most $2\varepsilon$ per asked history. Couple a fixed finite number of fresh inputs and reuse procedure randomness. The probability of any discrepancy vanishes by a union bound, also for adaptive processing. Size therefore bounds passage by every finite cutoff on plan. Increasing the cutoff rules out .95 eventual power.

## History cost near the frontier

Now take $e>0$. Under the [odds-three model](private.md), count every newly asked history, including those never queried privately. Unasked untagged records may be free. Enrollment precedes seeing the new asked history. The reply can be selected later using the data so far. The whole visible response, including timing, obeys the channel bound given the public context. Allow one such reply per person, independent fresh people and device randomness, and no other distinguishing evidence. Logs are natural.

Fix an unsafe law from `nearby`. In a public cell of probability $w=.22$ or $.28$, the conditional input laws differ by moving at most $z=(e+\varepsilon)/(2w)$ probability from one disclosure to withholding. For a fixed selected channel let Q be its adverse output law. Let $a,b$ be densities relative to Q of its outputs given that disclosure and withholding. The pairwise odds bound gives $a,b\le3$, $a\le3b$ and $b\le3a$ almost everywhere, since Q is also a mixture of channel laws. Therefore

$$(a-b)^2\le a+b.$$

Indeed $|a-b|\le2$ and $2|a-b|\le a+b$. `density` checks the rational pointwise inequality. The same proof works for real densities. The right side integrates to two. The planning output density differs from one by a multiple of $a-b$ with coefficient at most z in magnitude. Relative entropy from plan to adverse is bounded by the chi-squared divergence using $\log t\le t-1$. Thus each query costs at most $2z^2$ in relative entropy.

Apply the chain rule up to a finite cutoff. The public observations and decision kernels add no divergence. A delayed query still has the cell bound given the transcript since an unqueried person's private input has no further observed links. Charge each queried person's bound to their original enrollment. Including all enrolled but skipped cases only increases the sum. Conditional on the decision to enroll a fresh case, average over the four public cells, two of each mass. The expected charge per enrollment is at most

$$
\sum_{\rm cells} w\,2\left(\frac{e+\varepsilon}{2w}\right)^2
= (1/.22+1/.28)(e+\varepsilon)^2.
$$

This averaging is valid even if the queried subset is highly selective. It requires charging every fresh asked history. A design allowed free screening on the asked public cells would need a different accounting.

Reduce the truncated transcript to certification by the cutoff. Increase the cutoff. The binary divergence in the limit is at least $.9\log 19$ from power .95 and size .05. Expected accumulated charges are bounded by the displayed rate times the expected total count on plan, with the claim immediate for infinite expectation. Send $\varepsilon$ down to zero. The result is

$$
\mathbb E_{\rm plan}N
\ \ge\ \frac{.9\log 19}{(1/.22+1/.28)e^2}
\ >\ \frac{.32647}{e^2}.
$$

The [fixed-horizon construction](asking.md) takes at most $\lceil24/e^2\rceil$ histories. Thus both the best planning expectation and the best hard cap have order $1/e^2$. The constants can differ. At $\delta=.002,v=.01$, the lower bound is above 332,361 histories in expectation and the simple upper design uses 24,432,424. Neither constant is asserted optimal.

## Verification

Codex via GromCaptain checked [R014Question.lean](../../formal/AlignmentAtHome/R014Question.lean) with Lean 4.35.0, release commit `eb6cafb7290e8bd5f2937522d8d804f58f02bafc`. From [formal](../../formal/README.md) run

```sh
lean AlignmentAtHome/R014Question.lean
```

The module imports only `Init`. Local elaboration exited zero without warnings. All twelve printed public theorems reported exactly `[propext, Classical.choice, Quot.sound]`. No concentration, divergence, limiting probability or protocol implementation theorem is claimed as machine checked.
