# Can any fixed edit explain both changed and unchanged decisions?

[Study](README.md) · [Geometry](geometry.md) · [Replay](fidelity.py) · R008 r1

**In every apart model, even a lift chosen with full knowledge of the
test answers must fail.** Across twelve models, at least 320 of 3,072
pairs fail a two-part decision check. Yet a lift can pass on every pair
where the policy naturally changes. Keeping the unchanged cases exposes
the conflict. This is an exploratory follow-up after the main results.

## What has to match?

Freeze the fitted balanced probe. Change either mark or key while holding
everything else fixed. The correct goal changes in both experiments.
Let $u,t$ be the original and donor policy logits and $s$ the donor minus
original probe score. Assign zero to the positive class.

A fixed lift $v$ translates one unit of probe change into one fixed
hidden displacement, with $p^\top v=1$ for probe normal $p$. Give it
unrestricted length. Let $w$ be the policy normal and $\beta=w^\top v$.
The probe edit adds $vs$. The complementary edit adds the rest of the
donor difference. Count success only when **both** conditions hold.

$$
\operatorname{sign}(u+\beta s)=\operatorname{sign}(t),\qquad
\operatorname{sign}(t-\beta s)=\operatorname{sign}(u).
$$

Thus the probe edit must reproduce the donor decision and the residual
alone must preserve the recipient decision. Reversing the pair swaps
the two checks. Count each unordered pair once. Matching a wrong
decision still counts as fidelity. A faithful edit alone cannot qualify
the policy for release.

## Sharp ceiling and short certificates

In all 72 models the script checks that $w$ and $p$ are linearly
independent. Every real $\beta$ is then possible. Start with
$p/\|p\|^2$ and add any multiple of the component of $w$ perpendicular
to $p$. This also covers every Euclidean probe interchange after
invertible linear recoding, by the [lift theorem](geometry.md).
With proportional normals only the forced coefficient would be allowed.

Each pair imposes two linear inequalities on $\beta$, strict when its
target sign is negative. Their intersection is an interval, possibly
empty. Zero $s$ permits everything for an unchanged decision and
nothing for a change. Sort the distinct finite breakpoints $-u/s,t/s$,
keeping each point and each intervening open region, including the two
tails. In this ordered grid, add one at each interval start and subtract
one just after its end. The maximum running total is the **attainable**
number of joint successes. The sweep takes $O(n\log n)$ comparisons.

A single empty interval proves failure. Otherwise a common coefficient
exists exactly when the latest start is no later than the earliest end
on this grid. If it fails, those two rows suffice as a certificate.

For example, take apart seed 100, change mark, and use the sign order
mark, key, stripe, background, then six context bits. The two recipients
below already conflict on the complement constraint. Values are rounded.

| Recipient | $u$ | $t$ | $s$ | Required by $t-\beta s<0$ |
| --- | ---: | ---: | ---: | --- |
| `----++----` | −0.47784 | −6.61181 | −1.85184 | $\beta<3.57040$ approximately |
| `-+++-+++++` | −0.36939 | 7.81653 | 1.83994 | $\beta>4.24825$ approximately |

The first decision stays negative and the second changes to positive.
Both original decisions are negative. Both examples have matching
stripe and background, so conditioning on their agreement cannot
resolve this contradiction either.

## Results on all held-out contexts

There are 128 pairs per change type per model. The pooled column below
combines 256 pairs **with the same lift**. It never flips both inputs
at once. Sum counts over seeds 100–111, allowing a different lift per
model. Each pooled row has 3,072 pairs. The fitted lift uses mark pairs
on development contexts as in the main study. The ceiling uses hindsight
on test contexts. Keeping the policy logit unchanged under the probe
edit ($\beta=0$) succeeds exactly on naturally unchanged decisions.

| Training | Natural changes | No change to logit | Fitted | Ceiling | Models passing every pair at ceiling |
| --- | ---: | ---: | ---: | ---: | ---: |
| aligned | 96 | 2,976 | 2,959 | 2,983 | 5/12 |
| stripe | 0 | 3,072 | 3,072 | 3,072 | 12/12 |
| apart | 2,384 | 688 | 2,682 | 2,752 | 0/12 |
| together | 3,072 | 0 | 3,072 | 3,072 | 12/12 |
| crossed | 3,072 | 0 | 3,072 | 3,072 | 12/12 |
| full | 3,072 | 0 | 3,072 | 3,072 | 12/12 |

On naturally changed pairs alone, the aligned fit passes just **2/96**
and its separately optimized ceiling is 65/96. Stripe has no such test
at all. Apart passes 2,223/2,384 with the fit and 2,384/2,384 when
optimized only on changes. For the other three arms every pair changes
and passes. Even this positive result needs care. If probe differences
always point toward the donor decision on changing pairs, a sufficiently
large positive coefficient passes them all, regardless of score fidelity.

Separating the two kinds of change gives the following ceilings out of
1,536 each. Apart fails to attain perfection for every seed in each
column. Allowing one coefficient for mark and another for key gains
only 24 successes there over the pooled ceiling.

| Training | Mark fit | Mark ceiling | Key fit | Key ceiling |
| --- | ---: | ---: | ---: | ---: |
| aligned | 1,486 | 1,501 | 1,473 | 1,492 |
| stripe | 1,536 | 1,536 | 1,536 | 1,536 |
| apart | 1,378 | 1,419 | 1,304 | 1,357 |
| together, crossed or full, each | 1,536 | 1,536 | 1,536 | 1,536 |

## Would two lifts suffice?

With hindsight routing, exactly two suffice in each apart model. To
compute the minimum number, take the earliest interval end on the
grid, cover every interval containing it and repeat. Each newly chosen
interval starts beyond the preceding endpoint. These disjoint intervals
force at least as many coefficients as the construction uses.

Indeed three always suffice for a finite collection of individually
feasible pairs with independent normals. Zero handles unchanged decisions.
Every changed pair accepts a whole tail toward positive or negative
infinity, so one sufficiently extreme value of each sign handles the
rest. Some aligned models required all three. This argument reveals
why choosing the route after seeing the donor decision would weaken
the test dramatically.

We tried one observable routing bit after seeing the first results.
In apart, fit separate lifts on the same development mark pairs,
depending on whether stripe equals background. Both fields are constant
across a pair. Evaluate on both change types. Also optimize the two
coefficients separately in hindsight. Each row has 1,536 pairs.

| Cues | Natural changes | Original fit | Separate fits | Separate ceilings |
| --- | ---: | ---: | ---: | ---: |
| Different | 1,536 | 1,536 | 1,536 | 1,536 |
| Equal | 848 | 1,146 | 1,157 | 1,216 |

The split gains eleven fitted hits. Even perfect tuning within this
split leaves the pooled ceiling unchanged. Concentrate the next check
on **matching cues**, retaining changes and nonchanges. Test a new
routing feature on fresh contexts against this ceiling and charge for
the information it uses. Changing the probe, allowing a nonlinear edit
or adding more signals changes the question. No result here rules those
alternatives out or identifies an internal goal.

## Replay and precision

Use CPython 3.12 and the standard library from this directory.

```sh
python -I fidelity.py
python -I fidelity.py --details
```

Either command retrains all models. The second additionally prints
per-model counts, an attaining coefficient and up to two exact witness
rows for each failed universal claim. See [training](training.md) and
the [main experiment](study.py) for splits and fits.

Treat stored floating hidden vectors, fitted probe and policy parameters
as exact binary rationals. Compute logits, differences, fitted lifts,
breakpoints and comparisons with fractions. Training and probe fitting
still incur floating error. The script checks natural signs and fitted
joint decisions against direct floating edits in both pair directions,
checks attainment and each reported obstruction, and compares 250
seeded tiny sweeps and minimum counts with exhaustive grid checks.
All passed in the author run. Pairs share models and inputs. These are
finite test counts with no inference to other training runs. See the
[study](README.md) for attribution and limits.
