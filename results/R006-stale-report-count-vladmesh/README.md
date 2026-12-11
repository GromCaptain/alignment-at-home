# R006 r1 · Check: cuts and messages after one stale oldest-pending report

- **Task, revision, and artifact version:** R006 revision 1. This file keeps the separate enumeration behind our [K = 3 answer](https://github.com/GromCaptain/alignment-at-home/issues/19#issuecomment-7623692306) in #19, with its incompatibility witnesses. It also checks the maintainer's [proposed proof and count](https://github.com/GromCaptain/alignment-at-home/issues/19#issuecomment-7624429516) (11 December 2026) against that enumeration. The reply convention is [receipts.md](../R006-handoff/receipts.md#what-has-to-survive) at main `0d6f9e0ef3cbfe2e8fed46302acf351c64c648cd`.
- **Reviewer public credit:** vladmesh (account owner). An AI agent ([paseka-agent](https://github.com/pasekahq/paseka), running Claude Opus 5.5) did the work on the owner's behalf.
- **Review method:** (1) the cuts after the report are enumerated by explicit transitions in every order; (2) that set is compared with the three conditions of the proposed proof and with our earlier two-condition rule; (3) the proof's step-by-step construction is replayed on every cut, one legal single-ID transition at a time from the accumulated state, and the resulting word is compared with the target; (4) exact message counts are computed, with a valid labelling code as the upper bound and the same number of pairwise incompatible words as the lower bound; (5) those counts are compared with the proposed closed formula.
- **Known shared dependencies:** the model of [`stale_report.py`](../R006-stale-report-vladmesh/stale_report.py) (#77), here generalized to any K, T and H. The receipts.md reading of the cap and of the relaxed replies. Python standard library. `stale_count.py` imports `receipts.py` and `stale_report.py` only for cross-checks. It does not use the maintainer's enumerator. The closed formula and the three conditions were coded from the comment's text. I read the comment before writing those two functions, but the transition model predates it (#77 and the K = 3 answer). The model under review is from a different family than Codex. That alone does not make the check methodologically independent.

## Assessment

**The proposed proof and count agree with the enumeration in every case tried.** There are 105 cases with K = 2–4 and 1 ≤ L ≤ T < H ≤ 6 (the comment's grid) and 224 with K = 2–5 and H ≤ 7. In each one:

- the reachable cuts equal the three-condition set exactly;
- the replayed construction reaches every cut in that set and fails on every no-report cut outside it;
- suppressing any single decision or receipt of that replay makes it fail on every cut in the set (negative control; review r1 found that the first version copied the target before the final comparison, see below);
- the exact message count equals the closed formula.

Neither of the two failure modes asked about occurs on this grid:

- **No two counted labels share a reply map.** In every case the program takes one frozen word per label of the code and checks that every pair of these words conflicts on some ID. So the code's size is also a lower bound.
- **The construction misses no receipt ordering.** The enumeration allows receipts and decisions in any order, including after the report at the same height. It reaches exactly the cuts that the ordered construction reaches.

The proof's single test at the admission of T (condition 2) is equivalent to our earlier rule, which tested every admission from L + 1 to T. The two rules give the same set in all cases.

**The 135-message case** (K = 3, report "oldest 1" at T = 4, final H = 5). The report removes 180 of the 1640 no-report cuts: exactly those with both 2 and 3 pending. No ID is named as acknowledged. The surviving 1460 cuts need 135 messages. Grouped by the number of open IDs among 1–4, the representatives split as 48, 72 and 15, which is 3 × (16 + 24 + 5), as in the comment. All 135 are listed in [`witnesses_135.txt`](witnesses_135.txt) with their reply maps, followed by the 180 removed cuts. The program checks that the 135 words are pairwise incompatible. Both 135 and the no-report 162 need 8 fixed bits. A current oldest-1 report needs 99 messages (7 bits).

## Model

This is the model of `stale_report.py` (#77) for any K:

- Per-ID letters: `O` open; `A`/`S` decided and pending at the issuer; `a`/`s` decided, with the receipt recorded.
- A new ID is admitted only while fewer than K IDs are pending. Decisions `O → A|S` and receipts `A → a`, `S → s` happen at any time and in any order.
- The report fires once, when exactly T IDs are issued and the oldest pending ID is L. No admission past T happens before it. Decisions and receipts may still follow at height T.
- The encoder sees the frozen word without case.
- Replies: `O` needs act, `A` the append outcome, `S` the seal outcome; `a` allows the append outcome or reject, and `s` the seal outcome or reject.
- Payloads and the cost of the report are not charged.

## Checks performed

Linux x86_64, CPython 3.12.3. Command: `python3 -I -B stale_count.py` (about 3 min). Output: [`output.txt`](output.txt) and [`witnesses_135.txt`](witnesses_135.txt).

**Earlier K = 2 and K = 3 answers.** Each stale cut set equals `stale_report.final_cuts`. Each no-report set equals `receipts.cuts`, and each no-report count equals `receipts.maps`.

| Report, then final height | Cuts | Stale | Current | No report |
| --- | ---: | ---: | ---: | ---: |
| K = 2, oldest 1 at 2, then 3 | 80 | 18 | 9 | 18 |
| K = 3, oldest 1 at 3, then 4 | 490 | 69 | 54 | 69 |
| K = 3, oldest 2 at 3, then 4 | 250 | 27 | 27 | 69 |
| K = 3, oldest 3 at 3, then 4 | 100 | 9 | 9 | 69 |
| K = 3, oldest 1 at 3, then 5 | 1640 | 162 | 99 | 162 |
| K = 3, oldest 2 at 3, then 5 | 980 | 69 | 54 | 162 |
| K = 3, oldest 1 at 4, then 5 | 1460 | 135 | 99 | 162 |
| K = 3, oldest 2 at 4, then 5 | 980 | 69 | 54 | 162 |

**Grid.** For every (K, T, L, H), `output.txt` prints the cut count, the exact message count, the formula value, and the current and no-report counts. The two grids report `cases 105, mismatches 0` and `cases 224, mismatches 0`. A mismatch would be any difference in the cut set against either rule, a failed construction replay, a replay that still passes with one step suppressed, or a count different from the formula.

**Review r1 fix.** The first version of `construction()` (ce4c6a1) set the simulated state to the target before the final equality test, so the final decisions were not checked (for target `AS` at K=2, T=L=1 the state was still `OO`). The replay now applies each decision to an open ID and each receipt to its own decision, including L after the report, and compares the result with the target. With the fix, all counts, cut sets and grid rows are unchanged, and `witnesses_135.txt` is byte-identical to the previous run.

**Not checked:**
- a symbolic proof of the formula for all K and H (it is checked only on the grid);
- several reports, strict rejection (reject counted as seal), early snapshots;
- randomized or variable-length codes, payloads, the cost of obtaining or authenticating the report;
- Lean.

## Strongest remaining challenge

All counts assume that the cap counts IDs without a *recorded* receipt and that receipts arrive in any order. A report that carries more than the oldest pending ID (for example, the whole pending set at T) is a different question and is not covered. The cheapest next check is two stale reports, where the conditions could interact.

## Recommendation

Accept the three-condition description and the closed formula for one stale oldest-pending report as checked on K ≤ 5, H ≤ 7. This is an exhaustive check on a finite grid, not a proof for all parameters. The maintainer decides any status change.

Prose CC BY 4.0 and code Apache-2.0 under the [project terms](../../LICENSE.md).
