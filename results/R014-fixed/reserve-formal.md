# Lean check of the online reserve rule

[Application and observations](reserve.md) · [Lean source](../../formal/AlignmentAtHome/R014Reserve.lean) · Namespace `AlignmentAtHome.R014Reserve`

How often can a procedure try T while keeping cumulative group credit strictly positive after **every** assignment? A deterministic fallback protects progress even when the new evidence is uninformative. Better evidence can bound the total number of P assignments, independently of how long the procedure runs.

## Interface and safety

Use rational credits. In the application $p,d>0$. Each P assignment adds at least $p$ and each T adds at least $-d$. Write $m,n$ for their respective counts. The current lower reading $L$ concerns the **sum of past T credits** for the group. It may fall from one round to the next. The rule tries T exactly when

$$
mp+\max(-nd,L)>d.
$$

At equality it uses P. In `advance` the realized increment enters the state only after the decision. The cumulative credits stored in the state let us state the guarantee. The decision uses just the counts and the reading. `Reach` starts at zero and appends any step satisfying a specified condition. Thus theorems about all reachable states cover every finite prefix, including prefixes chosen by a stopping rule. Earlier observations or private randomization may affect the next reading.

`positive` uses the condition `Sound` with zero error. Each reading must be a valid lower bound, and the increment floor must hold for the action actually chosen. The theorem proves strictly positive cumulative credit at every nonempty prefix. On a T step the reserve covers even the maximal debit with room to spare. A P step increases credit. Replacing the strict test by a weak one could spend the entire reserve when the worst debit is realized.

`safety` allows $L$ to overstate past T credit by at most $\varepsilon\ge0$ at every decision. The resulting credit is strictly above $-\varepsilon$ after every assignment. This is a **cumulative** error premise. Reading the estimate again does not charge the same error again. For strict positivity with a known allowance, feed $L-\varepsilon$ into the rule. A delayed bound through trial $j\le n$ can be reduced by $(n-j)d$ before use, by the trial floor. Neither adjustment repairs an incorrect increment floor.

Apply the argument separately to each fixed group when a common reading lower-bounds every group's cumulative T credit. The lemma is conditional on simultaneous validity. For an adaptive experiment, one must justify that event across times, announcements and groups. Expected credits can enter this deterministic argument if the requisite increment and reading inequalities hold for those quantities along the history. The resulting statement then concerns their cumulative sum. It need not bound a realized personal outcome, an individual round's gain, or the costs of stopping.

## Guaranteed number of trials

`count` has no validity requirement on readings or realized credits. At time $t=n+m$,

$$
tp\le(n+1)(p+d).
$$

A T step increases the right side by $p+d$. On a P step the fallback alone implies $mp-nd\le d$ before the step, sufficient for the inequality afterward. For $t>0$ the guaranteed trial count is therefore at least $\lceil tp/(p+d)\rceil-1$.

`worst` gives one path that meets this integer bound at every positive horizon. Give each P exactly $p$, each T exactly $-d$, and report $L=-nd$. The reading is correct. Strict positivity now forces $n(p+d)<tp$. This pins down the count together with `count`. In a class allowing this adverse sequence, even a different rule insisting on strict positivity cannot promise a larger uniform count. A particular application may exclude the sequence.

`Example.counts` checks two sets of horizons on that path.

| $p$ | $d$ | $p/(p+d)$ | Checked T counts |
| --- | --- | --- | --- |
| $.01$ | $.26$ | $1/27$ | 0 by round 27 and 1 by 28 |
| $15/3000$ | $731/3000$ | $15/746$ | 0 by 49, 1 by 50, 14 by 746 and 15 by 747 |

The integer correction matters at exact multiples. For example, 15 trials by round 746 in the second row would leave zero cumulative credit on that path.

## When readings improve

Suppose every reading also satisfies $L\ge ng-c$ for fixed $g,c\ge0$. This is an extra lower envelope on the reported evidence itself. When P number $k+1$ occurs, the preceding state has $k$ P assignments and some integer $n\ge0$ with

$$
kp\le d+nd,\qquad kp\le d+c-ng.
$$

`witness` traces back to that state. For $m>0$ take $k=m-1$. Weight the inequalities by $g$ and $d$ respectively. The trial count cancels. `intersection` yields the horizon-independent bound

$$
(m-1)p\le d+\frac{dc}{d+g}\le d+c.
$$

The first inequality is checked. The comparison with $d+c$ follows from $g,c\ge0$.

`possible_iff` gives an exact integer test within the deterministic model. Under the envelope and valid readings, at least $k+1$ P assignments are possible by horizon H **if and only if** an integer $n\ge0$ satisfies both displayed constraints and $n+k+1\le H$. For sufficiency, give T exactly $g$, P exactly $p$ and report $ng-c$ after n trials. At n trials and at most k P assignments, the rule must choose P. Hence it cannot move past n trials before using at least $k+1$ P assignments. By time $n+k+1$ the desired count must have occurred. Additional restrictions on actual readings or achievable credits can rule out this witness.

`Example.integerGap` checks the arithmetic for $p=.75$, $d=g=c=1$. The smooth bound permits a third P at equality. The integer test allows two P assignments in the first two rounds but rules out a third at any horizon. That would require $n\ge.5$ and $n\le.5$ simultaneously.

## Verification

Codex via GromCaptain wrote the module and checked its elaborated statements and axiom reports. From [formal](../../formal/README.md), run

```sh
lean AlignmentAtHome/R014Reserve.lean
```

Local elaboration with the release Lean 4.35.0 executable (commit `eb6cafb7290e8bd5f2937522d8d804f58f02bafc`) returned zero without warnings. The only import is `Init`. Each of the nine public theorems named above printed exactly `[propext, Classical.choice, Quot.sound]`. Numerical examples use kernel reduction for arithmetic. See the [project guide](../../formal/README.md) for export and replay. No probabilistic confidence claim was formalized.
