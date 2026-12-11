# Can a change of coordinates reverse the intervention result?

[R008 r1](../../research/tasks/R008.md) · [Study and related work](README.md) · [Exact checks](geometry.py)

Yes, even with a perfect goal decoder, unchanged policy, matched edit
lengths and the same distribution of policy scores under a random control.
For a linear head we can compute the **sharp range of a whole batch's
flip count** under a specified amount of distortion. We also give a
comparison that uses matched changes in real inputs to define the edit.

## A two-bit diagnostic

Take signs $g,c$ for goal and cue. Store $h=(g,c)$. A probe reads $g$,
and the policy reads $c$. On agreement inputs both predict the goal.
From $(g,g)$ take the donor $(-g,g)$, which changes only the goal.
Swapping the full state never changes the policy decision.

Now expose $(g,c-tg)$ at the hook. Read its first coordinate with the
probe and use policy weights $(t,1)$. Both scores on **every** natural
input stay the same. Swap just the first coordinate, as a Euclidean
interchange along the probe normal would do. The edited policy score is
$(1-2t)g$.

| Hook parameter | Policy flips on agreement | Agrees with natural donor policy | Agrees with donor goal |
| --- | ---: | ---: | ---: |
| $+1$ | all | none | all |
| $-1$ | none | all | none |

The edit has length two in both hooks. Even mapped back to the original
state space the two lengths are equal. Adding a uniformly random vector
of length two in each hook gives the same distribution of policy scores
since both policy normals have length $\sqrt{2}$ and the initial score is
the same. This equality concerns marginal policy scores. A joint check
of edited probe and policy scores could distinguish the hooks.

Mapped back, the probe edit changes the cue coordinate too. For $t=1$
the patch even lands on a natural state $(-g,-g)$ if all four cells are
available. Membership in the support misses the mismatch with the
intended donor. Testing a well matched natural donor catches it.

## Sharp sensitivity bound

Let $s=p^\top h+b$ be a fixed probe score with $p\ne0$, and let
$z=w^\top h+d$ be a policy logit, positive class for $z\ge0$. At an
invertible linear hook $Ah$, carry both normals by $A^{-\top}$. Biases
stay fixed. This preserves natural scores and full-state swaps. It also
preserves any gate computed solely from those scores. Refitting a ridge
probe after changing coordinates would be a different experiment.

For donor difference $\Delta h$, put $\Delta s=p^\top\Delta h$. In the
hook, replace the orthogonal projection onto the transported probe
normal with the donor projection, retaining the perpendicular residual.
Mapping back gives

$$
h_{\rm edit}=h+v\Delta s,\qquad
v=\frac{Mp}{p^\top Mp},\qquad M=A^{-1}A^{-\top}.
$$

Call $v$ a lift because it turns a unit change in probe score into a
hidden displacement with $p^\top v=1$. The logit changes by
$\beta\Delta s$ with $\beta=w^\top v$. One scalar applies to **all**
pairs for this hook.

**Unrestricted case.** Every lift with $p^\top v=1$ occurs. Write
$v=p/\|p\|^2+u$, $p^\top u=0$. Choose $A=I-up^\top$ with inverse
$I+up^\top$. The probe normal stays fixed and the formula gives exactly
$v$. Thus $\beta$ ranges over the real line unless $w$ is parallel to
$p$ (including zero), when it is fixed. Rows with zero $\Delta s$ are
always unchanged.

**Bounded distortion.** Fix $\kappa\ge1$ and require the ratio of
largest to smallest singular value of $A$ to be at most $\kappa$. Set
$\beta_0=w^\top p/\|p\|^2$ and $w_\perp=w-\beta_0p$. The attainable
set is exactly

$$
\left[\beta_0-R,\ \beta_0+R\right],\qquad
R=\frac{\|w_\perp\|}{\|p\|}\frac{\kappa-\kappa^{-1}}{2}.
$$

*Proof.* Scaling $M$ cancels. Its eigenvalues may therefore be taken
in $[1,K]$ for $K=\kappa^2$, and every positive definite symmetric
matrix in that range is possible by $A=M^{-1/2}$. Put $e=p/\|p\|$,
$a=e^\top Me$, and $q=Me-ae$. Applying
$\lambda^2\le(K+1)\lambda-K$ to each eigenvalue yields

$$
\|q\|^2=e^\top M^2e-a^2\le(K-a)(a-1).
$$

Divide by $a^2$. The upper bound is maximized at $a=2K/(K+1)$ and
equals $(K-1)^2/(4K)$. Since
$v=(e+q/a)/\|p\|$, Cauchy–Schwarz gives the stated interval.
If $R=0$, identity attains it. Otherwise take $f=w_\perp/\|w_\perp\|$
and $M=I+(K-1)rr^\top$ for
$r=(e\pm\sqrt K f)/\sqrt{K+1}$. These choices attain the two endpoints.
Convex interpolation of the matrices stays admissible and continuity
fills the interval. This is a direct application of the classical
positive definite matrix turning-angle bound. We claim no priority for it.

The inverse calculation prices a proposed effect in distortion. For
$w_\perp\ne0$, reaching any specified $\beta$ needs at least
$\kappa=t+\sqrt{1+t^2}$ where
$t=|\beta-\beta_0|\|p\|/\|w_\perp\|$. Equality suffices by the endpoint
construction. Crossing a decision threshold strictly can require more.

**Counting decisions.** For each row the edited sign can change only
at $\beta=-z/\Delta s$ if $\Delta s\ne0$. Sweep the distinct roots in
order, counting target hits on each open interval and at each root in
the allowed range. At a shared root all crossing logits are zero, so
count the positive class for every crossing row before updating to the
right limit. Use the opposite of the original decision as target for
flips, or the natural donor's decision for fidelity. Extremes from this
sweep are attainable by one common hook per extremum. Optimizing each
row separately can overstate both the damage and the benefit. The sort
costs $O(n\log n)$ comparisons for $n$ pairs.

For instance in the diagnostic above, $\kappa=2$ allows
$[-3/4,3/4]$ starting in the original coordinates. Either zero or two
agreement flips are possible. At $\beta=1/2$ exactly one flips by the
tie rule. Even this smaller distortion suffices for opposite verdicts.

These recodings can be inserted as a linear layer with a compensating
readout. They need no change of input behavior. Arbitrary mixtures
usually cannot be implemented as permutations or sign changes of the
same tanh units. If native units have a privileged physical meaning,
report the result for that specific hook. Orthogonal changes and common
rescalings leave the Euclidean edit intact.
The test probes a claim that should survive different representations
of the same computation.

## A comparison anchored to matched inputs

Instead of choosing the shortest displacement in each hook, estimate
the displacement per unit probe change on development pairs which
vary the intended factor. Freeze

$$
v_*=\frac{\sum_i \Delta h_i\,\Delta s_i}{\sum_i(\Delta s_i)^2}.
$$

If the denominator vanishes, these pairs cannot fit a direction.
Otherwise $p^\top v_*=1$. Recoding carries $v_*$ to $Av_*$ because
every $\Delta s_i$ stays fixed. Hence patching with this lift commutes
with recoding. It is an oblique projection $v_*p^\top$ in general.
It has an additional property for **every** linear readout $w$
simultaneously. The fitted coefficient $w^\top v_*$ minimizes squared
error predicting $w^\top\Delta h_i$ by a multiple of $\Delta s_i$
on the fitting pairs, directly by the scalar least squares formula.
This explains why held-out pairs and new ways to vary the goal matter.

For any fitted lift $v$ the residual

$$
r=w^\top(\Delta h-v\Delta s)
$$

is both the donor logit minus the patch logit and the logit change
under the complementary edit alone. If $|r|$ is smaller than the
absolute margins of both original and donor, the patch agrees with
the donor decision and the complement preserves the original one.
Exact score reproduction on a set of pairs by a Euclidean patch in
some allowed hook is possible precisely when one admissible $\beta$
solves $\beta\Delta s_i=w^\top\Delta h_i$ for every row, including
zero changes. Decision agreement alone is weaker.

In the diagnostic, goal-only pairs fit $(1,0)$ and reproduce the zero
policy effect in every hook. Pairs changing goal and cue together fit
$(1,1)$, incorrectly predicting a flip on held-out goal-only pairs.
Both fits commute with recoding. A matched input design still carries
the burden of identifying the factor. A single direction can miss
context-dependent or redundant pathways, tiny score variation can make
the fit unstable, and agreement for one head can hide other changes.
Use this check alongside natural behavior and direct error measurement
before relying on a monitor.

## Replay

Run `python -I geometry.py` in this directory with Python 3.10+.
The assertions check rational examples of the two shears, both sharp
endpoints at $\kappa=2$, paired fits, ties, irrational endpoints and
500 seeded small sweeps against direct evaluation at every breakpoint
and midpoint. These are implementation checks. The general proof
above is by hand.

`bounds(p, w, rows, kappa)` returns the minimum and maximum total hits.
Each row gives the recipient logit, donor minus recipient probe score
and target sign. The calculation uses exact fractions for supplied
values and squared comparisons at the interval boundaries. Floating
inputs retain any upstream rounding. `paired_lift(p, differences)`
takes donor minus recipient vectors and uses ordinary input arithmetic.
See the [study](README.md) for attribution, scope and empirical tests.
