# Spending one error slot on adaptive deferral

[Study](README.md) · [Code](improved.py) · [Tests](test_improved.py)

At minimum group size 80, serving everyone permits four remaining errors.
Deferring from one to sixteen answers permits three. This exchange rate lets
the audit decide whether to defer after it sees some labels. The following
construction converts that decision into one more item in a rank audit.
It uses exact reference reads and keeps the same unconditional guarantee
for every fixed binary reference table.

## One virtual mistake

Set aside the 16 most suspicious answers as a bundle. In the remaining
ordered list insert a **known wrong** virtual answer at any position. Freeze
both choices before sampling. Run the five-error rank audit on these
N−15 units, treating the virtual answer exactly like an error in deciding
which prefix to inspect. When asked to read it, inspect and correct all 16
bundle members. If it survives unread, defer all 16. Serve everything else,
correcting inspected answers only.

The number of errors left in the compressed list is exactly the number
left among served answers plus one if there are deferrals. Thus success
is equivalent to at most four compressed errors. The last five compressed
errors, when present, must all escape the initial sample for failure, and
that event suffices. Failure probability is exactly .05 if there are five
or more such errors and zero otherwise. The virtual answer contributes to
this count even if every bundle member is correct. The cost is distinct
physical reads. A paid virtual unit costs 16 and contributes zero extra
reads beyond those 16.

This works with arbitrary scores, including badly shifted ones. Freeze
all inputs before fresh private coins. The guarantees apply separately
to each batch. Run `audit(confidence, risk, inspect)` with signed direct
scores, integer suspicion scores, and a callback returning an exact
binary reference by zero-based index. It returns decisions (None for
deferral) and paid indices. An interrupted or invalid run gives no release.

## Exact accounting

Let b count compressed mistakes from the virtual position through the
least suspicious end, including the virtual one. If the ordinary compressed
audit reads t units and leaves e errors, those survivors are exactly the e
least suspicious errors. Thus when e ≥ b the physical outcome is t reads,
e−1 errors and 16 deferrals. Otherwise it is t+15 reads, e errors and
no deferrals. This gives the full physical law from [rank.py](rank.py).
The deferral probability is E[choose(U,b)/choose(N−15,b)] over the two
possible initial skip counts U. Add 15 times the complementary probability
to the compressed mean to get the physical bill.

## Best placement under an optional planning model

Suppose real errors have independent prior probabilities p. Within this
specific scheme with a size-16 bundle, the expected bill is minimized by
bundling the 16 largest p, sorting the rest from largest to smallest p,
and inserting the virtual answer at **1/16**. This only optimizes order
and bundle membership under that prior. The safety result needs no prior.
Our empirical scores need not be calibrated probabilities.

To see the order claim, give each unit a value c equal to its physical
cost and maximize expected savings. The virtual pair (p,c) is (1,16).
For adjacent units i,j, condition on b actual mistakes farther toward the
safe end. Let S be the probability of initially skipping a specified set
of b+1 units and T the analogous probability for b+2, so S ≥ T. With i
first, the expected savings on this pair are

    c_i [S − p_j (S−T)] + c_j S.

Indeed, a unit survives if it and all mistakes farther toward safety are
initially skipped. Swapping the pair leaves all other survival events
unchanged under the same initial mask. Putting i first weakly wins exactly
when (p_i c_j − p_j c_i)(S−T) ≥ 0. Sorting by descending p/c therefore
suffices. For membership, replacing a retained item by a safer bundled
one at that same position can only improve savings. Couple the two errors
using the same uniform variate. Every formerly surviving unit still
survives if a mistake becomes correct. The virtual unit stays wrong.
Iterate, then sort again.

## An exploratory correction for underestimated risks

Use the first forecaster. In each cell, find the smallest risk on a
development mistake. If below 15, add its shortfall from 15 to every
future score in that cell, without clipping. Otherwise add zero, also
when no mistakes were seen. A cell combines source, RTE task code (empty
elsewhere), proposed sign, and whether at least half the distinct
hypothesis words occur in the premise. Words match `[a-z0-9]+` after
lowercasing. Ties put lower direct confidence first, then input order.
Insert the virtual answer immediately after all retained scores ≥15.
This heuristic tries to remember where the forecaster missed a dangerous
case. The cutoff is in score units. It is not the prior probability 1/16.

Here offsets use A,D only. **All four panels informed exploration**,
including individual E,F mistakes. We tried different thresholds, cell
definitions, overlap adjustments and forecaster combinations. The table
isolates the effect of this particular recipe. A,D rows for the adjusted
policy are in-sample diagnostics that use their own labels. Their low
bills cannot be obtained by learning those offsets for free on a new
batch. The two plain rank columns serve all. The other two permit deferral.

| Panel | Raw rank | Raw bundle | Adjusted rank | Adjusted bundle | Adjusted probability of deferral |
| --- | ---: | ---: | ---: | ---: | ---: |
| A | 259.992 | 259.227 | 213.788 | 208.815 | .552 |
| D | 341.626 | 340.178 | 331.990 | 325.656 | .551 |
| E | 300.764 | 300.698 | 262.791 | 262.668 | .015 |
| F | 236.686 | 236.636 | 249.383 | 249.477 | .015 |

Most of the change comes from the order. The offsets helped on E and
hurt on F. Bundling itself can also hurt. When overlooked mistakes lie
farther toward safety, the virtual unit often gets inspected anyway.
All four adjusted bundle failure probabilities equal .05.

Training used previously available references and one risk forecast
per development row. Reusing the resulting offsets across new audits
costs no further training reads. If these labels had to be bought, a
census would cost 1,014 for A,D or 1,814 for A,D,E,F. For this fixed
fit only, labels below score 15 suffice (851 or 1,523 reads respectively).
These smaller counts do not price exploratory design or evaluation.
Target inference additionally needs the direct judgments, task metadata,
texts and one first forecast per row. Counting only reference reads and
assuming the E,F differences repeated exactly, adjusted versus raw bundle
would save about 25.19 per such pair of batches. Recovering 851 training
reads would take 34 pairs. This is a sensitivity calculation with no
transfer guarantee. For the later transfer the procedure fits all four
development panels. See the [study](README.md) for its evaluation.

Run `python -I -B test_improved.py` for small exhaustive masks, callback
checks, and an enumeration of orders under an example prior. Run
`python -I -B improved.py DATA` with the study inputs to rebuild the
offsets and table. No target label is an input to `audit`. Keep training,
replay and a real audit separate.
