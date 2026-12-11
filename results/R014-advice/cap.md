# Lean check of the report-group frontier

[R014 r1](../../research/tasks/R014.md) · [Decision and derivation](frontier.md) · [Lean source](../../formal/AlignmentAtHome/R014Cap.lean) · Namespace `AlignmentAtHome.R014Cap`

The checked result covers **both directions** of the feasibility test for rational inputs, including zero gain, zero allowance and the boundary where consultation ceases to help.

## What was formalized

A `Row` holds the four joint masses in $(S,Y)$ order 00, 01, 10, 11 at one report $X$. The two rows together form the law. `Compatible` checks nonnegativity, the four $(X,S)$ masses $(.3,.3,.3,.1)$ and the two upper bounds $P(S\ne Y)\le .2+\delta$ and $P(X=1,Y=1)\le .1+\delta$. These assumptions imply total mass one.

`Route` has three immediate choices and nine plans that pay $c$ to see $S$ and specify an action at each reply. A `Lottery` is any finite list of routes with nonnegative rational weights summing to one. Each report gets its own lottery. The lottery is fixed across possible laws, and its weights apply unchanged within a report. A private randomized decision tree with rational probabilities can be represented by drawing all contingent actions in advance. This representation argument is informal.

`gain` measures savings against deferring, including the mass of the report. An A choice incurs the mass with $Y=1$, B incurs the mass with $Y=0$, and deferral costs a quarter of the mass. Consultation adds $c$ times the whole report mass even when it ends in deferral. In `Guarantees`, every compatible law must give joint gains at least $-.6h$ and $-.4h$ in the two groups, with total gain at least the target $v$. Dividing by the respective strictly positive group masses recovers the conditional limits.

For nonnegative rationals $c,\delta,h,v$, `frontier` proves that such lotteries exist exactly when

- $G>0$ and both $v\le G$ and $Kv\le G(.4h)$ hold, or
- $G\le0$ and $v=0$,

where $G=.05-.7c-\delta$ and $K=.025+.4c+\delta$. The source includes the exact declarations and definitions.

## How to inspect the proof

- `worlds` and `included` establish that the witness family is well formed and compatible for $G\ge0$. Check the order of the four masses within each row when comparing with the [table](frontier.md#why-no-policy-can-improve-it).
- `cap` needs only the floor for report B at $t=1$. At $T=.25+3c$ every route gains at most zero on report A and at most $G$ on report B. At the intermediate `pivot` no route gains on B. The proof checks each route, interpolates the two worlds and sums the inequalities with nonnegative lottery weights.
- `matching` works on **all** compatible laws. It consults with probabilities $f/2$ and $f$ on A and B. On A it follows the signal. On B it chooses A on signal A and defers otherwise. Unused probability goes to immediate deferral. In the region $G\ge0$ the checked bound is gain at least $fG$ whenever $0\le f\le1$ and $fK\le.4h$. For $G>0$, `positive_frontier` sets $f=v/G$.
- For $G\le0$, the private lemma `obstruction` takes the boundary price $k=\min(c,1/14)$ and slack $.05-.7k$. The corresponding witness at $T(k)$ remains compatible at the original slack. Raising price cannot help either group there. Always deferring attains zero.
- `nominal` specializes the result to $c=.05$, $\delta=0$, $h=.03$. Gain $.004$ is feasible and $.005$ is infeasible. This checks the direction of the inequalities and inclusion of the endpoint.

The proof covers rational laws, prices, targets and lottery weights. See the [paper argument](frontier.md) for real-valued arithmetic. The module does not verify the solver, empirical premises, uniqueness, alternative mandates or repeated use. In particular a conditional expectation guarantee permits losses in some histories. The right to act against a report remains an explicit assumption of this action menu.

## Reproduce

Codex via GromCaptain wrote and checked the module. From [formal](../../formal/README.md), run

```sh
lean AlignmentAtHome/R014Cap.lean
```

Local elaboration with the release Lean 4.35.0 executable (commit `eb6cafb7290e8bd5f2937522d8d804f58f02bafc`) returned zero without warnings. The only import is `Init`. Each of the seven public theorems named above printed the same complete axiom list, `[propext, Classical.choice, Quot.sound]`. The nominal arithmetic uses kernel reduction. For build, export and replay see the [project guide and pinned manifest](../../formal/README.md). These are author checks. A useful separate review would trace the information available at each decision and the two unconditional calibration bounds back to a proposed measurement procedure.
