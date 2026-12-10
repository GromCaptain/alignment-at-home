# Exact inspection prices when the failure group is unknown

[Contract and practical schedules](unknown.md) · [Study](README.md) ·
[Fixed certificates](prices.json) · [Flexible certificates](flexible.json)

How much of an audit bill is unavoidable even for someone with a very
good ranking? On the 400-item language panel, protecting every group of
at least 80 costs **at least 209.01 reads on average** for the specified
384 releases (rounded). Letting the auditor decide which answers to
defer as evidence comes in lowers the exact pointwise price to **183.33**.
The practical one-look schedule costs 334.0. There is room for improvement,
but even ideal targeting cannot reduce that bill to the 16 corrections needed if their
locations among the 19 errors were known.

## What is optimized?

Hold original answers and side information fixed. Every binary reference
table remains possible. Inspecting an item reveals its exact label.
Only read answers may be corrected. Charge distinct reads. Allow private
randomness independent of the table and any adaptive order. Require at
least .95 probability of serving at least 80% with at most 5% errors
among served **simultaneously on every subset of size at least m**.
Require this on each possible reference table. The probability is over
the audit, with the table fixed before its randomness. Withholding all
answers counts as failure. The [count criterion](unknown.md) reduces
success to d ≤ D = floor(m/5) deferrals and at most L(d) = floor((m−d)/20)
remaining errors.

For a specified table T, minimize expected reads **on T** among rules
satisfying that uniform guarantee. A different rule may be best on each
table. The attaining rule can hardcode a guess and fall back to a census
when contradicted. Its good price applies when the guess happens to
equal T. The lower bound applies even to a rule chosen without that
advantage. Choosing the guess after looking at labels would itself cost
reads. No retrospective certificate for an actual release follows.

Fixed uses the direct reader and its original confidence order to keep
N−D. Flexible lets the audit change the release. Both allow failure on
up to .05 of draws even on T. **Sure** additionally requires zero failure
on T, retaining the .05 cap elsewhere. These stronger prices illustrate
how much deliberate gambling on the guessed table could save.

| N | m | Fixed | Fixed sure | Flexible | Flexible sure |
|---:|---:|---:|---:|---:|---:|
| 400 | 400 | 51.97 | 51.97 | 44.24 | 44.24 |
| 400 | 200 | 106.15 | 106.30 | 90.95 | 90.95 |
| 400 | 80 | 209.01 | 209.81 | 183.33 | 183.68 |
| 400 | 20 | 376.20 | 377.35 | 313.97 | 315.07 |
| 400 | 1 | 380.00 | 381.30 | 380.00 | 381.30 |
| 614 | 614 | 56.31 | 56.31 | 47.49 | 47.49 |
| 614 | 307 | 124.40 | 124.80 | 100.97 | 100.97 |
| 614 | 80 | 328.58 | 330.18 | 288.50 | 289.70 |
| 614 | 20 | 579.50 | 581.60 | 483.08 | 485.03 |
| 614 | 1 | 583.30 | 585.45 | 583.30 | 585.45 |

## Fixed release

Ignore deferred items. They may be held unchanged in all lower-bound
alternatives, and the construction never inspects them. Write C and W
for counts of correct and wrong among k fixed answers. Correct every
read error, which can only help. On T let i and j be the numbers left
unread in these two classes. Maximize expected i+j over lotteries on
integer pairs in [0,C] × [0,W]. For each s from 0 to C impose

    E[ 1{j+s > L} choose(i,s) / choose(C,s) ] ≤ .05.

Use zero for impossible binomial numerators. Sure restricts j ≤ L.

**Necessity.** Flip any s originally correct references. On any random
tape missing all those items, the auditor follows the identical transcript
by induction over queries. It leaves j+s errors. Average this necessary
failure event over all s-subsets. This proves the inequality without
assuming a symmetric or nonadaptive auditor. Above L+1 the indicator
stays on and the miss probability can only fall, so the solver can omit
those constraints.

**Attainment.** Guess T in advance. Sample the pair from a feasible
lottery. Pick uniform unread subsets of those sizes in the two guessed
classes. Inspect everything else and correct it. On any discrepancy with
the guess, inspect and correct the rest. On T the price is exactly
k−E[i+j]. For flips of s guessed-correct items, the constraint is exactly
the probability of missing them and failing. Further flips making guessed
mistakes correct can only cause extra fallback or remove errors on the
unchanged path. This covers all reference tables.

## Flexible release

Now C and W refer to the full batch. We may serve all read items
corrected. Adding correct service helps every subset. A path with d>D
already fails service, so changing it to serve everyone cannot hurt.
These normalizations preserve read cost. On T record

* a deferred correct and b deferred wrong, all unread, with d=a+b ≤ D,
* i served unread correct and j served unread wrong,
* a+i ≤ C and b+j ≤ W, all counts nonnegative integers.

Maximize expected a+b+i+j. For every s from 0 to C impose

    E[ sum over h with j+h > L(d) of
          choose(i,h) choose(a,s−h) / choose(C,s) ] ≤ .05.

Sure requires j ≤ L(d). The same coupling proves necessity. A missed
flip may now hit either an unread served item or a deferral. Exactly h
of the s flips in the former class raise the surviving error count.
For attainment sample the counts, assign the roles uniformly within
each guessed class and inspect the remainder. On discrepancy take a
census and serve all correct answers. Otherwise implement the chosen
deferrals. As before, additional favorable flips cannot raise failure.
The optimum is N minus the maximal expected unread count. Thus changing
the release can help, but on a given guess even an adaptive decision
tree cannot beat the optimized lottery and fallback.

Among unread items we can defer guessed mistakes first. Swap a deferred
correct with a served wrong. For every missed set of correct-only flips,
the surviving count decreases by one and can increase back by at most
one. Cost and service stay fixed. Thus for v total unread wrong and d
deferrals we can take b=min(v,d), a=d−b and j=v−b. The flexible files
encode lottery atoms as d, v, i and mass. Fixed files use i, j and mass.

## How to check optimality

[Fixed solver](optimum.py) · [Flexible solver](flexible.py) ·
[Separate certificate check](certificates.py)

The constraints above are finite linear programs. Allow total lottery
mass at most one, filling any gap by census. For each file verify feasible
masses and compute expected unread count. Then take the listed
nonnegative prices y for mass and z_s for flip sizes (missing means
zero). Check every admissible atom with reward R and failure fractions
p_s against

    R ≤ y + sum_s z_s p_s.

Average and use feasibility. The expected reward cannot exceed
y + .05 sum_s z_s. Exact equality with the feasible lottery proves
optimality. Subtract from the appropriate population for the read price.
For fixed d and v each flip numerator is a nonnegative combination of
choose(i,h). These functions have nondecreasing first differences.
Reward is affine in i. A maximum of reward minus priced failure can
therefore be located by checking the change of slope on integers.

The solvers generate improving columns with rational simplex steps.
The flexible solver also adds violated flip constraints. It can skip
small d when another unread wrong can be deferred, since one additional
deferral costs at most one allowed error. Once all unread wrong are
deferred it can move to the end of a constant-allowance interval while
unread correct items remain. If it runs out first, deferring all unread
saves at most D reads, attainable with zero failure by deferring D items
and reading the rest. Correctness of the reported optimum depends on
the certificates, independently of those solver shortcuts.

## Two other prices

For the ordinary guarantee, if one rule must have low cost on the **worst table**, the exact price
is .95(k−L) for fixed release or .95(N−D−L(D)) with flexible deferrals.
An all-wrong table forces that many reads in expectation. With probability
.95 read and correct the indicated number before multiplication by .95,
deferring D items in the flexible case. Otherwise do nothing. This
unappealing lottery meets the stated unconditional guarantee.

If instead safety must hold with probability .95 **conditional on each
positive-probability discrete final transcript** on each table, including the final release
and corrections in that transcript, then each such outcome must pass.
Any transcript leaving too many served items unread could occur with
all those items wrong. The sharp costs become k−L and N−D−L(D) on
every table. Deterministically reading that many suffices. These distinctions
matter when interpreting a probability statement to a user who sees
the audit outcome.

The argument builds on the [earlier audit reduction](../R008-monitor/formal.md).
Here reads may repair errors, a release can change and a missed flip
can land in a deferral. The new proof is a written argument with exact
finite checks. No Lean verification is claimed for it.
