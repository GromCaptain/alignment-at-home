# A passing mixture can conceal opposite problems

This exploratory follow-up reuses the SICK evaluations after seeing the
promising reversal result. Can a reviewer keep 80% of decisions with
at most 5% wrong when the direction of the question changes silently?
The experiment varies the mix by group and measures what service survives
in each direction. These are diagnostic targets on reused finite tables.

**At an even mixing probability, the score-only reviewer trained on a
matching mix has 4.51% error overall.** It exceeds the target on forward
items (6.09% wrong). On reversed items just 2.81% of released decisions
are wrong, yet 16.35% of released endorsements are false. Forward
endorsements have 1.04% error. The direction with lower overall risk
therefore has much worse endorsement precision. A release rule needs to
specify which errors and which users it protects.

## What adaptation buys

Every ranked queue releases 771 of 963 decisions, always retaining the
classifier's answer. Entries are pooled percentages wrong among released
decisions. F, M and R indicate adaptation with forward only, a matching
mix, or reverse only. Each uses the same 128 underlying examples. Margin
ranks by absolute logit and uses no adaptation labels. Score learns from
logit, magnitude and predicted class. Hidden and input add the hidden
activations or the original features respectively.

| Reverse probability | Margin | Score F | Score M | Score R | Hidden F | Hidden M | Hidden R | Input F | Input M | Input R |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 0% | 5.41 | 5.63 | 5.63 | 6.47 | 6.71 | 6.71 | 7.68 | 7.51 | 7.51 | 8.22 |
| 25% | 5.78 | 5.19 | 5.19 | 5.58 | 6.04 | 6.09 | 6.52 | 6.96 | 7.06 | 6.93 |
| 50% | 6.31 | 4.85 | 4.51 | 4.47 | 5.25 | 5.35 | 5.15 | 6.27 | 6.16 | 5.44 |
| 75% | 6.91 | 4.61 | 3.60 | 3.44 | 4.71 | 4.34 | 3.99 | 5.87 | 4.66 | 4.20 |
| 100% | 7.41 | 4.18 | 2.27 | 2.27 | 4.03 | 2.67 | 2.67 | 5.16 | 2.74 | 2.74 |

With matched adaptation, the score-only reviewer has lower pooled error
than either richer linear reviewer at all five settings. Margin leads on
the purely forward table. Matching the mix improves score-only risk over
forward adaptation on the reversed table by 1.91 percentage points, but
also cuts the fraction of true entailments served correctly from 60.00%
to 47.14%. These comparisons concern the tested rankers and fixed label
budget. A different readout or more labels could change them.

## Who receives service?

An endorsement is a released positive prediction. **Served** divides
correct endorsements by *all* true entailments, including those deferred
or answered negatively. The next table uses matching adaptation with the
score-only reviewer. Overall coverage is always 80.06%. Directional
entries give forward / reverse percentages. A dash means no such rows.

| Reverse probability | Coverage by direction | Error by direction | Served by direction | Served overall | False among endorsements |
|---:|---:|---:|---:|---:|---:|
| 0% | 80.06 / — | 5.63 / — | 49.78 / — | 49.78 | 1.54 |
| 25% | 80.02 / 80.20 | 5.82 / 2.91 | 47.56 / 60.64 | 48.97 | 3.79 |
| 50% | 80.16 / 79.96 | 6.09 / 2.81 | 45.17 / 57.27 | 48.61 | 6.75 |
| 75% | 80.89 / 79.79 | 6.45 / 2.66 | 42.20 / 52.74 | 48.32 | 9.84 |
| 100% | — / 80.06 | — / 2.27 | — / 47.14 | 47.14 | 10.81 |

There are 269 true forward entailments and only 119 true reverse
entailments per 963 rows. On the purely reversed table, releasing all
decisions serves 88.74% of true entailments, with 51.76% false among
endorsements. Across ten seeds, matched score screening removes 1,065 of
1,133 false endorsements and 495 of 1,056 correct ones. Hidden screening
serves 52.10% with 15.30% false among endorsements, input serves 56.47%
with 15.68% false, and margin serves 72.94% with 37.60% false. Choosing
a reviewer solely by overall risk leaves the cost of those missed
entailments unspecified.

## Count failures within each mixture

The pooled percentages above can average away failures. Apply the 5%
risk and 80% coverage criteria separately to each run. Among overall
passes, count runs where at least one present direction exceeds 5% risk.
Then also count violations of either directional criterion. This latter
test is stringent because the overall quota leaves less than one spare
slot above 80%. Small coverage misses can be rounding effects.

| Reverse probability | Matched score passes / runs | Of passes, excess risk in a direction | Of passes, either directional failure |
|---:|---:|---:|---:|
| 0% | 0 / 10 | 0 | 0 |
| 25% | 31 / 80 | 26 | 31 |
| 50% | 65 / 80 | 54 | 64 |
| 75% | 78 / 80 | 62 | 77 |
| 100% | 10 / 10 | 0 | 0 |

At 50%, matched hidden screening passes overall in 21 runs and every
one exceeds directional risk somewhere. At 75%, reverse-only score
adaptation passes all 80 runs overall, yet 69 exceed directional risk
and all 80 miss at least one directional criterion. An aggregate pass
alone gives little assurance for a subgroup. A useful next test would
set minimum service for true entailments and a separate endorsement
error limit before collecting fresh groups, including a way to audit
direction even if the reviewer cannot see it.

## Construction and checks

Use the ten blocked classifiers from the [study](study.py). Their training
rows exclude the 148 held components. Use all 963 TEST rows in those
components. For adaptation use the same first 128 TRIAL representatives
as the blocked comparison, all from other groups. The feature designer
had access to TRAIN, including examples in held components. This limits
the independence of the block. The evaluation labels were already
available when this analysis was designed.

For each draw, generate one uniform number per sorted group in each
partition, using separate deterministic random streams for adaptation
and test. Reverse an entire group if its number is below the requested
probability. Swap the sentences and use the dataset's reverse judgment.
Reuse draws across probabilities, methods and classifier seeds. Adaptation
and test proportions can differ. At nominal 50%, for example, reverse
test counts range from 354 to 561. Each intermediate setting has eight
draws per seed. The two endpoints are invariant and count once per seed.
No monitor input includes direction, item ID or group. Matching provides
labels from a similarly mixed sample, without the per-item direction bit.
Text features can still reveal direction indirectly.

Fit the same linear correctness ridge as [monitor.py](monitor.py).
For speed [mixed.py](mixed.py) solves its primal form. For d standardized
and clipped features and kernel 1 + x·x′/d, the equivalent diagonal
penalty in the normal equations is 0.25 on the intercept and 0.25d on
each slope. The score-only design is the hidden design with an empty
activation vector. At each quota, ties retain the original label-blind
shadow shuffle. No threshold or direction is chosen from test labels.

Use the same local DATA and MODELS directories as the blocked comparison.

```sh
python -I -B test_mixed.py
python -I -B mixed.py DATA MODELS > replay.json
```

Compare parsed JSON with [mixed.json](mixed.json). Synthetic tests cover
agreement with the frozen dual solver, group coupling, service accounting,
tie handling and masking. On blocked seed 100, draw 0, the matched primal
and dual reviewers selected identical queues for all three learned designs
at 0%, 50% and 100%. The largest trust discrepancy was below 8 × 10⁻¹⁵.
Pooled forward hidden, input and margin counts of releases, mistakes and
false endorsements also matched the original blocked comparison.

The JSON records realized reverse counts [adaptation, test] by draw.
Each method reports all rows and both directions, with pooled counts
[rows, released, wrong released, true entailments, correct endorsements,
false endorsements]. Rates divide these pooled counts, with null for an
empty denominator. `full` releases everything. `pass`, `masked_risk`
and `masked_either` count runs as above. Zero releases in a present
direction fail its coverage criterion. `seed_range` and `draw_range`
span pooled risk grouped by seed and draw respectively. For matched
score at 50%, these spans are 3.96–4.91% and 3.85–4.94%. Shared examples,
training and coupled draws make the counts and ranges descriptive.
They provide no independent replication count or population guarantee.
