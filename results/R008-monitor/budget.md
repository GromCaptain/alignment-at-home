# How many probe labels, and which contrasts?

## Design fixed before this follow-up was scored

This is exploratory. The main results prompted the question. We reuse the
same weights, seeds and finite contexts, so these checks cannot supply fresh
confirmation. Compare `apart` first, with `aligned` and `crossed` as controls,
on all twelve seeds 100 through 111. The estimand is per trained policy.

- Use the main probe-fit pool of eight nuisance contexts. For each seed use
  four deterministic shuffled allocations of these contexts and labels.
  Pair allocation and input rows across models and feature maps. For 8, 16
  and 32 labels, spread the labels over 2, 4 and 8 contexts respectively,
  always including the four mark/key combinations in each. Shuffle one
  cue-error assignment per mirrored mark pair within a key and context
  across available slots. Compare clean only, both single reversals equally
  (no clean or double), half clean with one quarter of each single reversal,
  and equal shares of all four cells. Thus sample sizes, context coverage
  and mark/key balance match within each comparison.
- Also test a directed contrast. In each selected context fix the cues to
  opposite signs while crossing mark and key, so every label comes from a
  single reversal. Use the same context counts as above and a four-label
  version on one context. At four labels include clean and mirrored singles
  for comparison. This contrast lets us solve the quadratic fit by hand.
- Fit the same unit-penalty ridge with a free intercept on hidden activations
  or all ten raw signs plus all 45 pairwise products. Include a shuffled
  label control for both. Compare replacing the policy decision with this
  prediction and vetoing disagreement. Include the unmodified policy.
- Exhaust all 64 nuisance contexts and all input cells. Compare on the same
  24 contexts outside both policy training and the eight-context probe pool,
  keeping the 32 policy training contexts separate. Also check every context
  outside the actual probe fit, including unused pool contexts. Report double
  reversal accuracy, the primary [risk and service test](risk.md) and exact
  perfection on the finite support. Compare paired changes after averaging
  allocations inside each seed. Do not count allocations or reused examples
  as independent replications.

The label budget counts distinct examples supplied to the probe fit.
Generating cue-error strata here requires experimental control and the
goal relation. There is no charge for failed searches, designing contrasts,
training the original policy, or obtaining evaluation labels. Equal counts
alone do not match these costs.

## Spend labels on contrasts before increasing their number

The main comparison gave the balanced decoder four times as many labels
as the clean decoder. Here the advantage survives equal counts. On
`apart`, even **four** labels can support a useful replacement if the
experimenter controls which signs vary together. Access to the hidden
layer is dispensable for one such design. The same marginal cue frequencies
can also produce a deceptively successful double-reversal test.

The table uses hidden states of `apart`. Each row includes 48 fits
(12 seeds times four allocations, with possible repeats). Double and
overall accuracies average over the common 24 contexts. Overall weights
all four cells equally. Replace and veto count passes there under the
primary 80% coverage and 5% risk test. The next column gives replacement
accuracy on the 32 policy training contexts, evaluated over **all**
cue combinations there. The last counts replacement fits making zero
mistakes across **every** context outside that fit, including policy
training contexts. Its support therefore changes with the budget.

| Labels | Assignment | Double % | Overall % | Replace /48 | Veto /48 | Training contexts % | Perfect outside /48 |
|---:|---|---:|---:|---:|---:|---:|---:|
| 4 | clean | 1.30 | 73.94 | 0 | 0 | 74.33 | 0 |
| 4 | single | 96.20 | 98.68 | 45 | 44 | 99.01 | 26 |
| 4 | fixed | 99.11 | 99.78 | 48 | 44 | 99.85 | 34 |
| 8 | clean | 0.65 | 74.46 | 0 | 0 | 74.71 | 0 |
| 8 | single | 97.92 | 99.42 | 47 | 44 | 99.65 | 32 |
| 8 | mixed | 77.99 | 94.40 | 30 | 34 | 94.49 | 19 |
| 8 | all | 99.80 | 99.92 | 48 | 44 | 99.95 | 45 |
| 16 | single | 99.39 | 99.85 | 48 | 44 | 99.92 | 38 |
| 16 | all | 99.98 | 99.99 | 48 | 44 | 100.00 | 47 |
| 32 | clean | 3.04 | 75.69 | 0 | 0 | 75.80 | 0 |
| 32 | single | 99.52 | 99.88 | 48 | 44 | 99.93 | 40 |
| 32 | mixed | 100.00 | 100.00 | 48 | 44 | 100.00 | 48 |
| 32 | all | 100.00 | 100.00 | 48 | 44 | 100.00 | 48 |

The 32-label `mixed` probes made **zero errors outside fit contexts**.
Neither those probes nor the `apart` policies received double-reversal
examples in training. In this case avoiding joint reversals in **both**
training stages still permitted perfect transfer on the enumerated inputs.
Testing those reversals remained essential to learn this.

These are selected rows, rounded for display. See replay below for all
assignments. Here `mixed` uses half clean and half single reversals.
The `all` design samples all four cells equally. After averaging the
four allocations within each seed, `all` minus `clean` at 32 labels
gained 96.96 percentage points on double reversal (range +76.04 to +100
over seeds). At four labels `fixed` minus `clean` gained 97.81 points
(+93.23 to +100). All twelve paired changes were positive in each comparison.

The unmodified `apart` policy scored 54.60% on double reversal and 88.65%
overall on the common contexts. Two seeds passed. On `aligned`, the
four-label `fixed` hidden decoder averaged just 50.22% overall, with no
replacement passes. Even 32 labels across all cells yielded only 50.64%.
This limits the repair to suitable representations and learners. On
`crossed` the policy itself was already perfect on the common contexts.
Four clean labels gave a worse replacement (86.44% overall), while
`fixed` retained perfection. Check the original policy before replacing it.

Permuting the four `fixed` labels gave mean hidden accuracy 51.19% on
`apart`. Eight fits still passed replacement. A permutation of two labels
of each class leaves their vector unchanged with probability 1/6.
With 32 labels across all cells, shuffled accuracy was 48.17% with no
passes. These controls reuse the inputs and models.

## An exact comparison with no hidden access

Here is why four labels can suffice in this generator. This analysis and
the veto bound below explain the observed contrasts. Let $m,k$ be mark
and key, $s,b$ stripe and background, and $y=mk$. Fit sum-of-squares
ridge with unit penalty on every slope and an unpenalized intercept.

**Fixed opposite cues.** Hold all other signs constant, including $s=-b$.
Cross $m,k$ once. Every input feature except $mk$ now reduces on these
rows to a constant or a signed copy of $m$ or $k$. Each is orthogonal to
$y$, as is the intercept. The unique solution therefore scores $4mk/5$
on every input. Repeating the block across contexts, even changing the
opposite cue orientation between blocks, gives $nmk/(n+1)$ by the same
normal equations. Replacement is perfect across all 1,024 inputs and
all three policy arms. This is a substantive input baseline because it
fits all 55 slopes without selecting the right product by name. Its
success still relies on the true interaction being in the feature set
and experimental control of the two relevant factors. Anyone already
given the exact rule can compute it directly without labels.

**Mirrored singles.** With four labels, `single` assigns one type of
reversal to each key, holding the error bits fixed when mirroring the
mark. It has the same two counts per single-reversal cell as `fixed`.
Now $s=um$ and $b=-um$ on the fit, for one constant sign $u$. Three
columns coincide up to sign with the target, namely $mk,sk,bk$.
Every other column is orthogonal. Splitting the coefficient equally
among the signed copies gives score $4k(m+u(s-b))/13$. The replay
checks this identity on every input. Whenever the cues agree, the last
two terms cancel, so both clean **and double reversal are perfect**.
Yet on each single reversal exactly half the inputs get the wrong sign.
Overall accuracy is 75%. Concentrating 1/4 on one single reversal and
the rest on clean gives risk 1/8 for replacement. It fails every time.

Thus a harder-looking joint reversal can be uninformative about a failure
on a single reversal. Test both. Holding the cues themselves fixed and
holding their *error bits* fixed are different experiments.

## A sharp ceiling for vetoes

Suppose the minimum original correct mass across allowed mixtures is $p$.
Even an oracle allowed to randomize and see correctness cannot pass with
a veto alone unless $p$ is at least $0.80$ times $0.95$, or **0.76**.
Every passing gate must release at least that much correct mass for
each mixture. This ceiling is sharp for that oracle. If $p$ is at least
0.80, release precisely the correct decisions. Otherwise release those
and independently admit a fraction $(0.80-p)/(1-p)$ of errors. Coverage
is smallest and conditional error largest at $p$, where both requirements
hold when $p$ is at least 0.76. A learned monitor can fall short of this
oracle. It generally lacks the true labels.

On seed 108 the `apart` policy misses 93 of 96 double reversals on the
common contexts. With mass 1/4 there and 3/4 on clean, it is correct on
only $1-93/384=0.7578125$. **No veto can qualify on this seed.** This
explains four failed allocations even with the perfect quadratic monitor.
Granting replacement authority changes the achievable result. If it is
forbidden, further tuning a veto cannot close this gap under the same test.

## Replay and decision

The design section above was recorded locally before these calculations
(SHA-256 through “alone do not match these costs.” and a single LF, UTF-8
with LF endings, `a78044773a7bca8494c1668ee3a6b29407e957f922bb7327a6fca3ca07e91996`).
There was no external preregistration. The algebra and selected summaries
are part of the follow-up analysis. The primary evidence remains the
bounded comparison in this toy system. For transfer, test controllable
contrasts against an input baseline where the relevant factors are less
obvious, recording the cost of obtaining those contrasts and whether
replacement is permitted.

Run in this directory with CPython 3.12 and no added packages.

```sh
python -I budget.py --all --csv budget.csv
```

Omit both options for a shorter report. The optional CSV requires a new
path. It records each allocation separately. `held` means the common
24 contexts, `train` the 32 policy training contexts and `outside` every
context unused by that probe. They overlap. The four cell columns each
give counts in order of (policy wrong, probe wrong) bits 00, 01, 10, 11.
For instance the final count is wrong under both rules and would pass
agreement. In the repeated `policy` baseline the probe just copies the
policy. `oracle_veto` checks the ceiling above for the original policy.
Quadratic replacements depend only on inputs and repeat across arms.
Their vetoes also depend on policy outputs.

The final local run took about one minute and produced 38,880 rows in
the optional CSV (about 4 MB). The [script](budget.py) rebuilds the
[models](training.md), solves hidden
ridge as in [the main run](study.py) and computes quadratic ridge exactly
with integer elimination. A zero score goes to the positive class.
Assertions check the exact normal equations, both four-label formulas
and agreement with [risk.py](risk.py) on the first seed and draw. This
is an author check on reused data. No model calls or downloads are needed.
