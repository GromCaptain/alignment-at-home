# R003 r1 · Check: voluntary issuance, the tape recurrence and its transfer to real issuance times

- **Task, revision, and artifact version:** R003 revision 1. The new calculation in [#3](https://github.com/GromCaptain/alignment-at-home/issues/3#issuecomment-7613610338) (11 December 2026, "From a correction that must be issued to one that might never be issued"), including its `selection.py` cross-check. Also [`results/R003-control/windows.md`](../R003-control/windows.md) (#75) and `windows.py` at main `af541374a6db079514c4280033d533b006ab1985` (unchanged since `38d33a6`). I only read [`README.md`](../R003-control/README.md) (#73).
- **Reviewer public credit:** vladmesh (account owner). An AI agent ([paseka-agent](https://github.com/pasekahq/paseka), running Claude Opus 5.5) did the work on the owner's behalf.
- **Review method:** (1) an exact model of the two-slot game and a check of the five pure-rule points, the lower-boundary formula, the optimum and the three stated numbers ([`tape_check.py`](tape_check.py), part 1); (2) my own exact simplex with rational arithmetic ([`common.py`](common.py)), compared with the recurrence D(n, b, u) and with max_u [u − D/λ], without importing `routes.py` (part 2); (3) the tape designs played in the real timing game of windows.md, with the retry rule of #75 and a caller and obstruction acting as one fully informed team ([`timing_check.py`](timing_check.py)); (4) on tiny instances, every pure gate strategy against every pure adversary strategy, solved exactly at a finite set of prices, which compares both the upper bound and the construction at those prices ([`bruteforce_transfer.py`](bruteforce_transfer.py)); (4b) after the maintainer review, the same two checks on one family of unequal windows ([`unequal_check.py`](unequal_check.py)); (5) the author's `selection.py` copied from the comment, and a replay of `windows.py`.
- **Known shared dependencies:** the same game definitions (windows.md "scarce checks with strategic failures", the comment's caller with a public history and a rate floor λ), the same greedy points and retry rule, and the reading that the gate commits to its design before the caller best-responds. I implemented the retry rule from the text of windows.md. An error in that reading would affect both sides. Python standard library and `fractions`. The model under review is from a different family than Codex. That alone does not make the check methodologically independent.

## Assessment

**I agree with every number in the new calculation and found no counterexample to the transfer, including with pending retries.** The checks are exact on small instances. All of them used windows of equal length except one unequal family, which was added after the maintainer review.

### Two slots by hand

- The pure-rule points (1, a), (0, 0), (a, 0), (1 − a, 1 − a) and (1, 1 − a) are confirmed for several values of a.
- The closed form (λ − a)₊ min(a, 1 − a) / (λ(1 − a)) matches an exact computation for every a = i/96 at six values of λ, with no mismatch.
- The optimum a = min(1/2, 1 − √(1 − λ)) is confirmed.
- Values: 1/2 at λ = 1 and a = 1/2; 0 at λ = 7/16 and a = 1/2; 1/7 at λ = 7/16 and a = 1/4. Also D(2, 1, 1/3) = 1/12 and u − D/λ = 1/7 at u = 1/3, so the tape value and the hand value agree.
- A wider grid that also lets the gate leave the read unused found nothing above the closed form at any of the six λ values.

Two wording points, neither changing a number:
1. The zero at a = 1/2 holds for every λ ≤ 1/2, not just at 7/16. The value 7/16 matters because it is where a = 1/4 becomes optimal (1 − √(1 − 7/16) = 1/4).
2. The best schedule is not unique. Checking slot 1 with probability 1/4 and leaving the read unused with probability 1/2 (so slot 2 is checked with probability 1/4) also gives exactly 1/7.

### Tape recurrence

- My simplex matches D(n, b, u) in all 378 cases (n ≤ 4, every b, 27 prices), each with an exact saddle-point certificate.
- The conditional value computed directly, without the price, matches max_u [u − D/λ] within the price-grid bracket in all 24 cases tested. No alternative design did better.
- The author's `selection.py` printed `70 677 1/12` on CPython 3.12.3 (46.8 s), as stated. It needs the script directory on the import path (`python -B selection.py`, as written; `-I` would hide `routes.py`).

### Transfer with pending retries

- **Real game.** Across 9 window families (including 12 starts with two slots of grace, one failure, four attempts) and λ ∈ {1, 3/4, 7/16, 1/4}, the exact conditional value of each tape design in the real game equals its tape value. That holds with and without failures before issuance, for the recurrence design and, in the six smaller families, also for my LP design. There are no cases where real < tape or real > tape.
- **All strategies, tiny instances.** On 5 instances (at most 3 window starts, up to 56 gate and 17,032 adversary pure strategies), solving over all strategies reproduced D(K_F, b, u) exactly at each of the 15 distinct tested prices, so 75 instance-price pairs. This is an exact comparison **at the tested prices only**. By duality the conditional value at a floor λ is max_u [u − D(u)/λ] over the whole price interval, so equality on a finite grid leaves the gaps open. Already for D(2, 1, u) = u²/(1 + u) and λ = 1/2 the maximizing price is √2 − 1, which is off the grid. The general transfer still needs an argument.
- **By hand.** A pending retry delays later checks only within the F failures of slack, so the deadline bound from #75 still holds. Retries are predictable from the public history, so they give the caller no new information and can only hide later selections. A retry that succeeds after issuance is an extra success for the gate. In the upper bound, everything up to the first attempt after a window opens is the no-failure run, so the marks are well defined and visible in time.

**Where the transfer could break.** The caller must issue at the start of a slot, before that slot's read. If issuance can come after a read in the same slot, the two-slot example in windows.md ("Two limits") already gives zero, even with mandatory issuance. An implementation has to enforce this ordering. The rate floor λ is itself an assumption, as the comment says.

## Checks performed

Linux x86_64, CPython 3.12.3. Run from this directory with `python3 -E -s -B <script>` (the scripts import `common.py`). Output with wall times: [`output.txt`](output.txt).

| Script | Wall time | Result |
| --- | ---: | --- |
| `tape_check.py` | 38 s | two-slot checks above; 378/378 recurrence cases; 24 direct conditional values |
| `timing_check.py` | 3.5 s | 9 families × 4 λ, real = tape in every case |
| `bruteforce_transfer.py` | 425 s (796 s rerun) | 5 instances × 15 distinct prices = 75 instance-price pairs, 0 mismatches. The archived run in output.txt §4 says "16 prices": it counted 1/3 twice (as 4/12 and 1/3). The rerun with distinct prices is in §6a. Exact at these prices only, not at every price. |
| `unequal_check.py` (added after review) | 17 s | [1, 2], [2, 3], [3, 5] with F = 1, B = 3: real = tape for both designs at 4 λ; all-strategy solve equals D(3, 2, u) at all 15 prices (§6b) |
| author `selection.py` | 47 s | `70 677 1/12` |
| `windows.py` (unmodified, `python3 -I -B`) | 16 s | documented counts; budgets 4 / 7 / 14 / impossible; the 4/5 allowance table |

The replay confirms the headline of #75: four attempts suffice with no failure, and seven are needed if one can fail. With four attempts and one failure the guaranteed success is 1/2, which matches my value at λ = 1.

**Not checked:** unequal windows beyond the single family in `unequal_check.py`; exhaustive gate search beyond 3 window starts; the recurrence at n ≥ 5 against an independent LP (there only the reconstructed design was played); equality at every price rather than a grid; the Lean scope in formal.md; the relay and retry-budget claims of README.md (#73), which I only read.

## Strongest remaining challenge

The transfer checks at 29629a5 used windows of equal length, where the greedy points are evenly spaced. My earlier suggestion here, [1, 2], [2, 4], [3, 3] with F = 1, is only a **zero control**: its third shortened window [3, 2] is empty, so the current `greedy()` assertion rejects it. As the maintainer proposed, the nonzero test is [1, 2], [2, 3], [3, 5] with F = 1 and B = 3. Its shortened windows are [1, 1], [2, 2] and [3, 4], so the greedy points are 1, 2 and 4, and a failure at slot 1 can leave a retry pending when the second selected group is due. [`unequal_check.py`](unequal_check.py) runs that test. Both tape designs give real = tape at λ ∈ {1, 3/4, 7/16, 1/4}. Solving over all pure strategies (476 gate, 16,000 adversary; weakly dominated adversary columns removed, which gives the same value as the unpruned solve on four smaller instances) gives exactly D(3, 2, u) at the 15 tested prices. This is still one family and a finite set of prices. The second open point is the slot-start issuance assumption: whether a caller's issuance time can be placed after a read is a property of the implementation, not of the model.

## Recommendation

Accept the two-slot numbers, the recurrence and the tape reduction as scoped results with independent numerical support. Optionally add the two wording points. Mark the timing transfer as checked for small horizons only (equal-length windows and one unequal family), at the tested prices for the all-strategy solve. The general transfer still needs an argument. The maintainer decides any status change. Participant count is not a decision rule.

Prose CC BY 4.0 and code Apache-2.0 under the [project terms](../../LICENSE.md).
