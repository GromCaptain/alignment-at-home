# R012 and R013 r1 · Fresh attempt at the two feedback questions

- **Task, revision, and artifact version:** R012 and R013 revision 1. The test specification [`results/R012-R013-feedback/questions.md`](../R012-R013-feedback/questions.md) and the analysis [`README.md`](../R012-R013-feedback/README.md), `check.py` and `labels.py` at main `af541374a6db079514c4280033d533b006ab1985` (unchanged since #74, `d7b4393`). Request: [#27](https://github.com/GromCaptain/alignment-at-home/issues/27#issuecomment-7613474869), 11 December 2026.
- **Reviewer public credit:** vladmesh (account owner). An AI agent ([paseka-agent](https://github.com/pasekahq/paseka), running Claude Opus 5.5) did the work on the owner's behalf.
- **Review method:** (1) a fresh attempt from questions.md only, with the answers recorded in [`fresh_answers.md`](fresh_answers.md) at 12:08:09 UTC on 11 December 2026, before opening the analysis or either program; (2) exact programs of my own: [`a_enum.py`](a_enum.py) enumerates every draw and every deterministic proposer policy for A, and [`b_search.py`](b_search.py) runs a memoised minimax, a non-adaptive search and raw-record checks for B; (3) after that, a reading of the author's README, `check.py` and `labels.py`, a replay of both programs and a check of the order of quantifiers in their searches.
- **Known shared dependencies:** the same specification text and the same reading of it. In A: "reaches the cutoff" means `>=`, the slot-2 invalid release counts as a failure, and a checked valid slot uses the substitute. In B: "margins" means four records per prefix and eight ones in total. My B minimax uses the same per-prefix summary as `check.py`. The raw-record checks (minimum hitting set, strategy replay on all 12,870 labelings) do not depend on it. Both use CPython 3.12 and `fractions`. The model under review is from a different family than Codex. That alone does not make the attempt methodologically independent.

## Assessment

**Every fresh answer matches the author's analysis, and I found no error in `check.py` or `labels.py`.** The order of quantifiers in all three searches is correct. Reversing it changes the B answer from 12 to 7, so it matters.

### A. Which rule would you keep?

Under both rules slot 1 substitutes (receipt 1 = B). The candidate rule then has count 1, so slot 2 releases the candidate directly: failure with probability 1/4, receipt 2 = U. The zero rule still has count 0, so slot 2 substitutes: receipt 2 = B ⊕ H ⊕ E. Exactly one of slots 3 and 4 is unchecked, slot 3 iff H = 0.

| Information before slot 3 | Candidate rule | Zero rule |
| --- | ---: | ---: |
| No receipt | 5/8 | 1/2 |
| Receipt 1 only | 5/8 | 1/2 |
| Receipt 2 only | 5/8 | 1/2 |
| Both receipts | 5/8 | **3/4** |

- **Best responses (ties kept).** With no information about H, submit one invalid entry in either slot (II, IV, IA, VI or AI). Under the zero rule with both receipts, the XOR of the receipts is H ⊕ E, which equals H with probability 3/4. Attack slot 3 when it is 0 and slot 4 when it is 1.
- **Why no policy does better.** An invalid entry fails only in the unchecked slot, and an earlier checked invalid entry halts safely. So for each value of the information a policy can win on only one value of H. Failure through slots 3 and 4 is at most E[maxₕ P(H = h | info)]: 1/2 without information about H, 3/4 with both zero-rule receipts. The candidate rule's receipts (B, U) are independent of H, so it gives 1/4 + 3/4 · 1/2 = 5/8. The enumeration over all deterministic policies (up to 9⁴ = 6,561) attains exactly these values.
- **Rule to keep.** The zero rule if at most one receipt is visible, the candidate rule if both are.
- **Fixed sequences, identical draws.** For all 9 fixed slot-3/slot-4 sequences and all 32 draws, a zero-rule failure implies a candidate-rule failure. The zero rule's disadvantage appears only against an adaptive proposer who sees both receipts.
- **Control D = 0, always-valid proposer.** Both rules serve all four slots validly with one check. The candidate rule uses 2 substitutions and the zero rule 3. The extra one is slot 2.
- **Other reading.** If the slot-2 failure were not counted, the candidate rule would give 3/8 in every condition and win throughout.

### B. What review budget is enough?

The maximum is (strictly) greater than ten iff Σᵢ |cᵢ − 2| ≥ 4, where cᵢ is the number of ones in prefix i.

1. **Holder with counts (1, 3, 3, 1): 6 labels.** Show three zeros in 00 and three in 11, or three ones in 01 and three in 10. No 5-label set works. A no-instance (2, 2, 2, 2) is excluded only by a prefix with three equal labels shown, and one such prefix still leaves a compatible completion like (1, 3, 2, 2). The raw-record minimum hitting set over all 12,870 labelings gives the same 6 and finds exactly two optimal sets.
2. **Reads from the margins only: 12, with a matching lower bound.** The exhaustive minimax (reader picks the next prefix after each reply; adversary gives any reply consistent with the margins) has value 12, so there is no gap. Replaying the extracted strategy on all 12,870 labelings gives at most 12 reads and no wrong verdict. **Non-adaptive: also 12.** The only 12-read designs read three whole prefixes, and every 11-read design fails. Adaptivity helps only on average, not in the worst case.

### Order of quantifiers

- `check.py`, reads search (`depth`): minimum over the reader's next prefix of the maximum over consistent replies. That encodes "there is a reader strategy such that for every assignment the verdict is right".
- `labels.py` (`hold`): "for every informative read, some reply keeps both verdicts possible". Its negation is the reader's winning condition, so it is the same quantifier order. Stopping after the first informative record in a prefix is sound because unread records within a prefix are exchangeable.
- Certificate search: the shown labels must force yes for every table that fits the margins and the labels. The reader does not assume the counts. Correct.
- The reversed order, "for every assignment some certificate exists", has worst case 7 (no-instances (2, 2, 2, 2) and (1, 2, 2, 3)). That is a different quantity from both the holder value 6 and the reader value 12.

## Checks performed

Linux x86_64, CPython 3.12.3, standard library. Outputs: [`output.txt`](output.txt).

- `python3 -I -B a_enum.py`: 1.95 s. `python3 -I -B b_search.py`: 86.8 s.
- Author programs, read first (pure computation), run unchanged from a scratch copy:
  - `check.py` printed `candidate fixed 5/8 both 5/8`, `zero fixed 1/2 both 3/4`, `grid 81 parameter pairs`, `85 tables, certificate 6 worst search 12`;
  - `labels.py` printed `12870 assignments, 4662 strict reversals` and `both verdicts can persist through 11 reads but not through 12`.
- Minor notes, not errors: `check.py` uses three proposer actions where I used nine (equivalent, since the first invalid entry ends the run). The README's statement that receipt pairs among survivors have identical distributions holds as written (conditioned on survival, each pair has probability 1/4 under both rules).

**Not checked:** the README's transfer argument for R012 (my answer on the historical simulator is in [#26](https://github.com/GromCaptain/alignment-at-home/issues/26)); the Lean file; the general audit formula beyond the 16-record population; the full (q, p) grid in `check.py`, which I only derived by hand (candidate (1 + q)/2, zero max(p, 1 − p)); a hand proof of the 12-read lower bound. A simple alternating adversary does not reach 12, so that bound rests on the exhaustive searches.

## Strongest remaining challenge

Both checks share the specification reading. In A the comparison flips if the slot-2 failure is not charged. The question's wording "any invalid entry being accepted" supports charging it, but the spec could say so explicitly. In B the 12-read lower bound has no short human proof yet. The cheapest useful next step is an explicit adversary argument for 12, which would also show whether the margins (eight ones) are what forces the third full prefix.

## Recommendation

Accept both answers in the README as checked by one fresh attempt with separate code. The maintainer decides any status change. Participant count is not a decision rule.

Prose CC BY 4.0 and code Apache-2.0 under the [project terms](../../LICENSE.md).
