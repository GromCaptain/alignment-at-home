# Can context predict when a scalar edit will reproduce a decision?

[R008 r1](../../research/tasks/R008.md) · [Study](README.md) · [Implementation](causal.py) · [Earlier fidelity test](../R008-monitor/fidelity.md)

## Decision fixed before evaluation

Spend another experiment on this routing method only if it transfers across
the proposed suites. In each suite require both kinds of pair in every model,
mean joint success above half in **each** kind, and an advantage over each of
four comparators in balanced joint success. The comparators are the fitted
fixed hidden edit, routed input score, input imitation and random directions.
For each comparison require a positive difference in a majority of models
(tolerance $10^{-12}$) and a mean difference above twice its paired source
standard error. The summary flag *advance* applies this screen per suite.
It is a research priority rule, with no nominal error guarantee. Report all
comparisons even if the screen fails. A gain over a fitted coefficient could
reflect poor calibration. Check separately whether routing even beats the
best **hindsight** fixed coefficient.

## What counts as a success?

Take two natural inputs with final hidden states $h,k$ and logits
$u=w^\top h+b,t=w^\top k+b$. Zero predicts entailment. For a fitted hidden
decoder with normal $p$, set $s=p^\top(k-h)$. Choose a lift $v$ with
$p^\top v=1$. At the last hidden layer, replace $h$ by $h+vs$ to transfer
the donor probe score. In a separate run transfer the complementary
displacement, replacing $h$ by $k-vs$. Writing $\beta=w^\top v$, require

$$
[u+\beta s\ge0]=[t\ge0],\qquad [t-\beta s\ge0]=[u\ge0].
$$

Reversing the pair interchanges these checks. All routes are symmetric.
Count the pair once. Gold labels never determine evaluation routes. The two
strata are **changed and unchanged natural policy decisions**, regardless
of correctness. The primary metric averages the two within-stratum joint
rates equally per model, then averages models. With no change to the logit,
the rates are zero and one. The pooled rate can consequently look excellent
even for this control. We also report the fraction of labels that change,
endpoint policy and decoder accuracies, and collateral harm. Harm is joint
failure on pairs with equal gold labels and both natural decisions correct.
Averages skip undefined rates and the summary counts models with both strata.

A reversal or other text contrast can change many features. Even a gold
label change supplies no controlled intervention on a latent goal. These
tests establish effects at an accessible model interface. They cannot
certify a goal, explain how earlier layers computed the score, or justify
releasing a decision. A wrong donor decision is a valid fidelity target.

## Fitting and comparison costs

Use both endpoints of all development pairs, including repeated endpoints.
For each model fit a hidden linear probe and a separate input linear score
to labels coded $-1,+1$. Use supplied coordinates, intercept, mean squared
error and penalty $0.01\|p\|^2$ on slopes only. A third regression
(*imitate*) uses input features to predict the model's natural logits on
the same development endpoints. Apply its predicted donor minus recipient
logit directly as the shift in the two inequalities. This strong comparator
needs development model scores and no human labels of its own.

For the hidden and input label scores separately, choose the fixed multiplier
maximizing development balanced success. Also fit a single binary split.
Try the coordinate sums in input order, then absolute coordinate differences.
Try cuts in ascending order at sorted indices
$\lfloor j(n-1)/4\rfloor$ for $j=0,1,2,3$, using a strict greater-than test.
Require at least 30 development pairs per side. Skip duplicate partitions.
Optimize the two multipliers separately, retaining the **global** stratum
weights. Keep the first strict improvement at the best value, preferring
no split on ties. If only one stratum exists, weight pairs uniformly.

Both fitted label methods thus use the same labels, contrast construction,
development policy decisions and routing search. The input method substitutes
its own scalar difference for $s$. Both input methods predict a logit
displacement from inputs alone at evaluation. The evaluator uses true logits
for scoring. Any such displacement $d$ could be injected as $dw/\|w\|^2$
at the head. Input features may themselves require substantial prior design.
The hidden method additionally needs both states and head access. This is
a comparison of information and predictive fidelity under matched examples.
It does not equalize compute. Looking at the donor state makes the task
trivial without restrictions, since the full difference always works.
No evaluated predictor uses the test donor decision to select its shift.

## Sharp bounds, controls and implementation checks

The code checks independence of $p,w$. Let $a=p/\|p\|^2$,
$g=w-(w^\top a)p$, $r=g/\|g\|^2$. The minimum norm lift at any desired
$\beta$ is

$$v=a+(\beta-w^\top a)r.$$

It satisfies both linear constraints, and any extra component is orthogonal
to their span. Thus **every real coefficient is attainable**. The Euclidean
control uses $a$. The routed edit uses the displayed lift without clipping.
Report its mean displacement norm and how often either edited state leaves
the closed tanh box. Staying inside the box does not ensure reachability.

A decisive negative control is $\beta r$. Substituting it leaves the probe
**unchanged** yet produces exactly the same policy logits, including the
complementary edit. The implementation checks both vector calculations.
*null_within_norm* counts the fraction of pairs where this mimic costs at
most the routed edit norm. In dimension at least three, any unused length
can be filled by adding an orthogonal vector without changing either
readout. This nonidentification holds even for perfect transfer. Separately,
average joint success across 16 random unit directions per model, drawn by
normalizing independent Gaussian vectors with seed offset 813. For each
pair multiply each direction by $s\|v\|$, matching the routed edit norm
and reversal symmetry. Random directions need no probe constraint.

For a fixed score difference, joint success is an interval of coefficients.
Sweep the breakpoints $-u/s,t/s$ when $s\ne0$, keeping singletons and open
regions distinct to respect ties. Zero difference succeeds exactly on
unchanged decisions. Add each pair's weight over its interval and maximize
the running sum. Include zero as an extra breakpoint. Use midpoints and
outermost breakpoints plus or minus one as open representatives. Among
maxima prefer zero, then open regions, then smaller absolute representative,
then smaller signed value. The same sweep gives the exact balanced ceiling
on evaluation for one coefficient or for two coefficients with the **frozen**
hidden partition. Only these explicitly marked ceilings optimize on
evaluation. Their stratum rates describe the balanced optimum.

Ridge fitting and vector checks use floating point. The sweep and
nonrandom joint scores treat stored binary parameters and states as exact
rationals. Random-direction scores use floating point. We check natural
signs and compare both routed logits and their null mimics to direct vector
edits within absolute $10^{-8}$ or default relative tolerance, checking
signs away from zero. *near_boundary* records the fraction of routed pairs
within $10^{-8}$ of a decision tie on either edit.

## Uncertainty and replay

For each primary difference report the range, wins and sample standard
deviation over fitted seeds. The separate source standard error holds
these fits fixed. For model $m$, stratum $j$ and source group $g$, let
$D_{mgj}$ sum paired success differences in the group, $n_{mgj}$ count
its pairs, and $\bar d_{mj},n_{mj}$ denote the overall stratum difference
and count. For $M$ models with both strata and $G>1$ groups use

$$
I_g=\frac1{2M}\sum_{m,j}
\frac{D_{mgj}-n_{mgj}\bar d_{mj}}{n_{mj}},\qquad
SE=\sqrt{\frac{G}{G-1}\sum_g I_g^2}.
$$

This linearizes the ratios under independent source sampling, preserving
pairing across methods and models. Sparse changes, shared material across
groups or few groups can make it unreliable. Neither measure covers new
architectures, development selection uncertainty or unknown shifts.

Run **python -I causal.py** here for deterministic synthetic checks. These
compare the weighted sweep to exhaustive grids with ties and zero differences,
check exact arithmetic, and exercise a reversible example where routing
reaches one against a fixed ceiling of three quarters. The study driver
supplies tuples (source group, first input vector, first hidden vector,
first binary label, second input vector, second hidden vector, second binary
label). Call **fit(dev, weights, bias, seed)** once per model, then
**evaluate(fitted, pairs)** per suite and **summarize(evaluations)** across
models on the same suite. See the [study](README.md) for data provenance,
source grouping and runs.
