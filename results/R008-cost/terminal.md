# A rank audit that attains the flexible floor at perfect separation

[Study](README.md) · [Code](terminal.py) · [Tests](test_terminal.py) ·
[Earlier exact prices](../R008-transfer/optimum.md)

There is an exact bridge from a lower bound to an executable audit. Fix
an ordered split into H suspicious answers and n others. Assume H ≥ 16.
The rule below is valid however poor that split is. **If the suspicious
block is exactly the error set**, the rule attains the unrestricted
pointwise minimum expected number of exact reads. The same holds for
the stronger price requiring certain success on that particular table,
using a second version. Both require at most .05 chance of failure on
every possible table.

The earlier construction guessed an entire key and could go to census
on any contradiction. Here a correct answer in the suspicious block
never triggers a census. A missed prediction in the other block triggers
rank cleanup there. The rule can therefore save substantial work even
when neither block is pure. Knowing the exact split beforehand would be
an extraordinary advantage. The measurements below show the remaining
price of imperfect information.

## Rule and small linear program

Use the [same contract](../R008-transfer/unknown.md) with minimum group
size 80. Correct every read answer. Deferring 16 leaves room for three
wrong served answers. Serving all leaves room for four. Cost counts
distinct physical reads, including every correction.

Draw jointly a skip count i in [0,n] and a terminal action of tier j.
The action specifies d deferrals and k additional unchecked answers,
all in the suspicious block. The tiers are as follows.

| j | d | k | Condition |
| ---: | ---: | ---: | --- |
| 0 | 0 | 0 | Always available |
| 1 through 4 | 16 | j−1 | Require 16+k ≤ H |
| 5 | 16 | H−16 | Only with the optional gamble and H > 19 |

Defer from the most suspicious end and leave k unchecked at the other
end. Read everything between. The last tier can **deliberately leave
too many errors**. It is included to price the unconditional contract.
The executable default excludes this tier. It is sure to succeed if
the lower block is clean. It still has a probabilistic guarantee in
general.

In the lower block initially skip a uniform i-subset and inspect the
rest. If no mistake is found, take the drawn terminal action. Otherwise
inspect the whole suspicious block and also clean up the lower block
through its least suspicious detected error as in the rank rule. Keep
the split, order and lottery fixed before fresh private coins. Use exact
references. An incomplete run gives no release.

Choose probabilities maximizing E[i+d+k] subject to total mass one
and, for s from 0 to min(5,n),

    E[ 1{j+s ≥ 5} choose(i,s) ] ≤ .05 choose(n,s).

There are at most six risk inequalities. Correlating skip size with
action matters. Paths with deferrals can afford fewer skips. The code
uses exact rational column generation, then checks primal feasibility,
every dual inequality and exact equality of the two objectives.

To verify safety on any fixed table, let w be the actual number of
lower mistakes. If w ≥ 5, failure occurs exactly when the five least
suspicious lower mistakes all escape the initial sample. With a detected
mistake, rank cleanup and the upper census give this equivalence. With
no detection, all w mistakes remain. Use s=5. If w < 5, a detection
always leads to success. Failure requires both missing all w and j+w ≥ 5.
Use s=w. This argument allows arbitrary dependence among errors.

## Why this reaches the unrestricted limit

Fix a table with all H suspicious rows wrong and all n others correct.
The lower sample is always clean. Expected savings are exactly the LP
objective. For the converse consider **any** uniformly valid randomized
adaptive audit on the same table, with all side information fixed and
unread served answers unchanged. It can choose its own deferrals and
need not use our split. We map each realized path to a feasible tier
and skip count with at least as much saving. This is a lower-bound
argument and need not be implementable by the audit.

First serve every inspected answer corrected. This weakly improves
both service and accuracy. On each path with at most 16 deferrals,
exchange a deferred correct item with an unread served wrong item while
both exist. For every hypothetical flip of originally correct labels
missed by the audit, each swap removes a surviving wrong and can add
back at most one. A failure after these normalizations thus implies a
failure of the original path, including under those missed flips.

* On a normalized success let i count unread **served** correct rows.
  Let j be remaining wrong plus one if there were deferrals. Thus j ≤ 4.
  If j=0 the savings are i. Otherwise the savings beyond i are at most
  min(H,15+j). Indeed if any correct row is deferred, every unread wrong
  is deferred and the extra savings are at most 16. Otherwise all extra
  savings come from unread wrong rows. Map to tier min(j,H−15) when
  j>0. This can only decrease the tier and covers those savings.
* On a normalized failure let i count **all** unread correct rows.
  The extra savings are at most H. Use tier 5 when H>19 and tier H−15
  otherwise. Such paths have zero probability for the sure version.

For any s-subset of the n originally correct rows, change exactly
those references and use identical coins. If the set is among the i
counted rows, the audit sees the same transcript by induction. On a
normalized success the s flips raise its residual count by s. If mapped
tier plus s reaches five this forces failure. On a normalized failure
flipping missed correct answers cannot restore success, including when
service fails. By the normalization argument the original audit fails
on the changed table in either case. Sum over the subsets to obtain
exactly the LP inequalities above. Hence its expected savings cannot
exceed the LP optimum.

This establishes equality for every table with at least 16 original
errors under perfect separation, including cases with fewer than five
correct rows. It covers both the ordinary price (gamble permitted) and
the sure price (no failures on the guessed table). It is a written proof.
The numerical checks also use the earlier, more general LP and its
separate certificate verifier. For fewer than 16 errors the diagnostic
pads the high block to 16. We make no equality claim there.

The proof also gives a fixed-release corollary. On the fixed set, drop
deferrals and use tiers equal to counts of unchecked high rows, from
zero to min(H,L), plus H if H>L and gambling is allowed. Replace five
by L+1 throughout for allowance L. This gives the earlier fixed LP,
with the same rank cleanup valid on detected lower errors. Map any failed
path to tier H and count all unread correct rows as i. The same coupling
proves equality at perfect separation for every H in that setting.
The code here implements the flexible case.

## Cost of a misplaced boundary

For fixed split sizes let P be the cost at perfect separation and put
f(s)=choose(i,s)/choose(n,s) conditional on the draw. For each lower row
a, let b(a) count actual mistakes strictly farther toward safety.
The exact additional cost over P is

    E[ i − sum_a f(1+b(a)) + (d+k)(1−f(w)) ].

A lower row remains unread exactly when it and those b(a) mistakes were
initially skipped. The last term prices losing the terminal savings on
a detected error. If every lower mistake is within the first B lower
positions, the first two terms together cost at most B E[i/n] when
n>0. This isolates the penalty for hiding errors far down the ranking.
P itself prices a table with H mistakes. Compare to the floor at the
actual total separately.

## Four exploratory replays

Use first risk, raw or with the [same A,D offsets](improved.md), breaking
ties by lower direct confidence and then input order. Take scores ≥15
as suspicious, expanding to at least 19. This simple practical split
may be much wider than the true error set. For the perfect diagnostic
alone use exactly the errors, including 18 for F. Each perfect entry
equals the corresponding exact flexible floor. Within each pair the
first number excludes the gamble, the second permits it.

| Panel | Original wrong | Perfect | Raw | Adjusted |
| --- | ---: | ---: | ---: | ---: |
| A | 26 | 183.680 / 183.330 | 260.525 / 260.223 | 212.137 / 209.187 |
| D | 43 | 289.695 / 288.495 | 341.719 / 340.514 | 327.538 / 322.888 |
| E | 31 | 186.417 / 185.817 | 301.246 / 301.217 | 263.331 / 263.270 |
| F | 18 | 179.393 / 179.393 | 237.323 / 237.302 | 250.498 / 250.430 |

All are expectations over private audit randomness on fixed tables.
Only the perfect columns have the sure property by construction in
their first entry. The adjusted A,D bills reuse their own labels and
are diagnostics. E,F also informed exploration. See [training costs
and exposure](improved.md). This rule is sharper at perfect separation
than bundling. Its practical default costs more than the adjusted
single virtual item on all four adjusted replays. Exact optimality on
the guessed table does not settle robustness to a bad guess.

## Reuse

Call `terminal.audit(confidence, risk, inspect)` for the practical split
or `terminal.run(confidence, high, low, inspect)` for two custom ordered
lists of zero-based indices, riskiest first. Pass signed direct scores
and a callback yielding exact binary labels. Both return decisions and
paid indices. `replay` gives the exact mean and failure probability for
the practical split. Keep target labels out of planning.

For a separate use, `lottery(caps,H)` can end any sequence of clean
[staged bands](flexaudit.md) that hands on caps for the five residual
tails. It draws the largest feasible tier distribution, after taking
running minima of those caps and by default setting the fifth tail to
zero. Clip extra skips to available rows. The probability of spending
at least j slots cannot exceed the supplied j-th cap, because deferral
plus errors among the unchecked rows cost at most the drawn tier up to
truncation at five. This modular option does not jointly optimize
earlier draws.

Run `python -I -B test_terminal.py` for exhaustive small masks, several
boundary counts against the earlier solver, general caps and callback
checks. Run `python -I -B terminal.py DATA` with the study inputs to
rebuild the table.
