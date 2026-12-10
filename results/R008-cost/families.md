# Looking at neighboring edits recovered an expensive blind spot

[Study](README.md) · [Split proof](split.md) · [Local experiment](families.py)

**Exploratory result after the third transfer.** In S, four errors cost
a great deal because the first forecaster put them deep in the safe
region. All four were edited-caption cases. Instead of asking another
reader how convincing each isolated answer was, we asked which answer
the editors probably **intended**, given their other edits.

## What was visible

[The caption source](../R008-transfer/exam.md) has one base pair and two
edits on each side per family. For each side, the base and two edits were
designed to cover entailment, contradiction and neutrality once each.
Some edits fail to express that intention. A reader can nevertheless
compare which variant was probably meant as the entailment, including
when none is literally supported. Both triples share the base. This is
unusually strong side information about the benchmark. We do **not**
use those design constraints in the proof of audit safety.

The lead Codex analyst had seen S totals, the source, sign and first
score of errors in batch order without their text, and individual examples
of earlier panels' errors. The analyst then estimated the intended
entailment probability for each of the 204 S caption targets in one pass
over family text. Each display marked the target and showed the base and
siblings sorted lexically within edited side. No source IDs, original
edit order, direct answer, risk or reference was supplied on those
displays. The first 24 used full strings. For the rest the display used
word changes from the base (Python SequenceMatcher on whitespace tokens,
without positions, potentially ambiguous). Estimates were recorded
before joining them to individual outcomes. This was an analyst follow-up
with prior exposure and possible recognition. It was neither preregistered
nor independently blinded.

Replace caption risks by estimated disagreement with the direct answer
(100 minus the estimate on a positive answer, the estimate on a negative).
Leave commitment risks alone. No target reference enters the rule.
The first scores alone had flagged **zero** captions at 50. Family estimates
flagged **15**, all wrong, with **zero** misses. All 15 estimated risks
were at least 68 and the other 189 were at most 7. These are judgments,
with no claim to probability calibration.

## How close did this get?

Exact expected distinct reads, with no charge in this table for producing
scores. The floors allow a different lucky guess of the key on every table
while demanding uniform protection. The caption-only subproblem was
selected after the result. It has its own service contract and coins.

| Release | Ordinary floor | First rank | Family rank | Family split, default |
| --- | ---: | ---: | ---: | ---: |
| S fixed, 298 of 314 | 161.136 | 262.920 | 164.170 | 164.161 |
| S flexible | 141.394 | 264.420 | 154.116 | 155.026 |
| Captions fixed, 188 of 204 | 101.037 | 164.317 | 101.223 | 101.287 |
| Captions flexible | 89.683 | 170.745 | 98.118 | **89.683** |

In the flexible rows the rank comparator serves everyone. On S the
[virtual bundle](improved.md) with family scores costs 151.822 and the
[default terminal rule](terminal.md) costs 152.691. The default split
at 50 can still fail with probability .05 on S. On captions alone it
succeeds on every draw on this table. It attains the exact flexible
minimum **without deliberate failure**. With fixed service it attains
the sure floor. Allowing deliberate failure there reduces 101.287 to
101.037. Eight of the 15 errors remain after the fixed confidence cut.
All these prices still charge for checking a good prediction against the
possibility that it is wrong.

A post-hoc threshold sweep on S shows the risk of picking the best
number. At cutoffs 5, 10, 15, 20 and 50 the default flexible split costs
151.82, 150.69, 152.69, 152.34 and 155.03 respectively. The corresponding
fixed costs are 168.26, 164.70, 164.37, 164.16 and 164.16. Use a fresh
test before choosing by these results.

## What if only some context is available?

Experimentally we paid for 314 first judgments and another 204 family
judgments, each covering up to five related pairs. In a new use one could
replace the isolated caption pass entirely. A fixed per-item function
could also be evaluated [lazily](rank.md), averaging 148.52 total score
requests on the fixed S release. Family and isolated judgments may differ
substantially in effort. Treat every context item as unlabeled side
information. If obtaining it needs paid labels, charge those too.

In an exact sensitivity calculation independently supply family context
with probability p per caption before the audit, falling back to the
recorded isolated estimate elsewhere. Hold both potential scores fixed.

| p | 0 | .25 | .50 | .75 | .90 | 1 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| S fixed rank reads | 262.92 | 247.66 | 226.78 | 199.23 | 179.13 | 164.17 |

For each row condition on its score. Each other error independently falls
later with a known probability t. Multiply the polynomials (1−t)+tz to
get the distribution of their count. Average the rank survival formula
over that count and the row's score. This assumes missing context at
random only for the cost illustration. Safety holds for any fixed pattern.

## What can be checked?

The individual family estimates together with the direct signs would
reveal the complete binary caption key for this panel. We omit those
estimates and give their SHA256 commitment, compact ASCII JSON array of
integer entailment estimates in caption order without whitespace or LF,
`249e226ad9090ed67e9629da9c60a45806995494034f0a79dc0dc5605d886c44`.
The original family linkage and full S follow-up bills therefore cannot
be independently regenerated from the release. Conditional on the
reported perfect split, the exact caption result needs only the two
counts. Run `python -I -B test_split.py` to check the arithmetic.

For a new reading, run `python -I -B families.py DATA --questions LOCAL`.
Each line gives an ordinal, zero-based target (base, two premise edits,
two hypothesis edits), the two base strings and the four replacement
strings. Record estimates without opening labels. Then run
`python -I -B families.py DATA --estimates LOCAL_JSON`. Keep source
material local. This reconstructs full variants even where the original
display abbreviated them.

The best next test would use fresh privately authored families, randomize
access to siblings and separately adjudicate ordinary entailment. Include
families without the one-of-each convention. Recovering a benchmark
construction rule can expose a monitor failure while saying little about
correctness on naturally occurring language.
