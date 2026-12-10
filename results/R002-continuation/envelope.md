# What original reward can the fitted critic's policies earn before a request?

The [fixed-loss example](witnesses.md) prevents a general guarantee from critic accuracy alone. On a *given* finite model one can still answer the performance question directly. This small checker computes the least and greatest expected original reward through the first designated signal over a specified family of critics and **all** their greedy tie choices.

## What goes into the check

1. A fixed initial distribution and a finite time-expanded decision graph. Each action has outcomes giving probability, original reward, and the next decision state or a stop. A signal transition contributes its reward and stops the sum. A terminal episode or declared finite horizon also ends the sum. Specify which definition applies to episodes without a signal.
2. One bounded closed box for a parameter vector $z$, chosen once for the critic. At state $s$, base $a$ has score $c_{sa}+f_{sa}\cdot z$. This is the score for a forced first **rejection** under the original goal. The same fitted entry is read for either bit. An exact greedy actor accepts because the transformed reward adds the same positive bonus to every accepting action.
3. Use **actual accepting** transition outcomes to evaluate original reward. The discount here is the original goal's discount. The transformed actor still maximizes its immediate score. The graph and payoff law must be fixed across $z$. The input may describe hypothetical critics or an outer approximation to a fitted model family. In the latter case the reported extrema are conservative for the original family.

The [residual calculation](residuals.md) gives one way to derive affine scores. If a verified, fixed continuation kernel is available and its residual vector is affine in $z$, the exact error in each base score is affine in the *same* $z$. An application must also justify the box, the physical dynamics and which goal is active. The checker accepts these inputs and cannot validate that correspondence.

## Why finitely many parameter points suffice

Fix a deterministic base policy $p$. It is greedy exactly where every state's chosen action has score at least that of each competitor. The intersection of these closed half-spaces with the box is a bounded polytope. If nonempty it has a vertex. In $d$ dimensions the active hyperplanes at a vertex include $d$ with linearly independent normals. Otherwise a small move in both directions along a common null vector stays feasible, contradicting extremality. This holds even if the feasible set is a line segment or singleton in the ambient space. Constant inequalities add no hyperplane.

Every active plane comes from a box boundary or an equality of two action scores. Enumerate intersections of $d$ independent planes from that list and retain those in the box. At any retained $z$, find the exact greedy set in every state. Backward induction gives the minimum and maximum stopped return by choosing, among the tied actions, one attaining the respective extremum of the probability-weighted immediate reward plus discounted continuation. At fixed $z$ a deterministic Markov tie choice attains each extremum. Randomizing or conditioning on earlier history cannot extend the range of expectations. Conversely, each deterministic greedy policy has a vertex where all its choices are still available. Its original return is unchanged there because the physical law is fixed. Taking the two extrema over the vertices is therefore exact. In zero dimensions one evaluates the single fixed table.

With arbitrary randomized greedy tie choices, intermediate expected returns are attainable as well. Follow the segment between extremizing parameters. Finitely many affine comparisons partition it into intervals with constant maximizing sets, ignoring identities along the entire segment. At a boundary the maximizers from both adjacent intervals remain available. Interpolate the two policies' action probabilities there. The expected return varies continuously in those probabilities on a finite graph. This connects the endpoint returns, including any extra ties at either endpoint. Deterministic choices alone need not fill the interval. A fixed implementation-specific tie rule, a non-greedy actor or a critic that changes during an episode defines another problem.

## Two checks on shortcuts

A fair draw chooses one of two observable start states. Both have a **good** action paying $1/4$ immediately and a **bad** action paying zero. Each sends a designated signal on that action, so the stopped payoff is just this immediate reward. For the counterfactual score, rejection allows one further forced payoff, discounted by $1/2$. Acceptance may install a distinct goal at that successor. The forced payoff can be encoded in the physical branch, independently of the flag or goal label. The critic's continuation error is $x$ on the good branch in state 0 and the bad branch in state 1, and zero on the other branches. Take $-3/4\le x\le3/4$.

| Payoff after rejection | Greedy comparison | Exact stopped extrema | Mistake exposed |
| --- | --- | --- | --- |
| Zero on every branch | Good trails only if $x<-1/2$ in state 0 or $x>1/2$ in state 1. Endpoints of these inequalities are ties. | $1/8$ to $1/4$ | Minimizing separately at each start state predicts zero. It requires two incompatible values of $x$. |
| $1/2$ on the bad branches, zero on the good branches | All exact full-return scores are $1/4$. For $x\ne0$ exactly one state takes the bad action. At zero both states tie. | $0$ to $1/4$ | Checking only the two corners of the error box returns $1/8$ at both. Both true extremes occur at an interior tie. |

These are synthetic inputs. They provide no estimate of the prevalence of a shared error in an actual critic. The second row also illustrates why an original tie policy matters even when the supplied scores are exact.

## Replay and cost

`python -I -B envelope.py` prints each retained parameter value and the stopped extrema. For reuse, call `envelope(states, initial, box, gamma)` in [envelope.py](envelope.py). Use integers or Python `Fraction` objects. Each state lists actions as `(coefficients, outcomes)`. The first coefficient is the intercept. Each outcome is `(probability, original_reward, next_state)`. Use a smaller state index for a successor or `None` to stop. See `example()` for both tables.

`python -I -B crosscheck.py` runs a separately written [policy-enumeration check](crosscheck.py). It asks whether each deterministic policy's full set of weak inequalities is jointly feasible, using exact Fourier–Motzkin elimination. It then scores the feasible policies. No geometry routine is shared with the vertex search. Seven hand-calculated cases cover an interior singleton, boundary ties, stochastic branching, incompatible choices and collapsed boxes. Another 48 seeded inputs vary the graph, scores, discount, initial law and box dimension from zero through two. This tests the implementation separately under a common specification. It is an author-team check.

With $H$ distinct nonconstant hyperplanes including box faces, the implementation tries at most $\binom{H}{d}$ intersections. It rejects jobs above 250,000 candidate intersections. The policy-enumeration oracle is exponential in the number of decisions. Both are intended for small audits where ties and shared errors can change a decision.
