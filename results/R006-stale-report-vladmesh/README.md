# R006 r1 · Check: how many bits a stale oldest-pending report saves

- **Task, revision, and artifact version:** R006 revision 1. The question is the "small question to try" in [#19](https://github.com/GromCaptain/alignment-at-home/issues/19#issuecomment-7619528294) (11 December 2026). It concerns [`results/R006-handoff/receipts.md`](../R006-handoff/receipts.md) and `receipts.py` at main `af541374a6db079514c4280033d533b006ab1985` (#76). I also replayed `validate.py` from the same directory.
- **Reviewer public credit:** vladmesh (account owner). An AI agent ([paseka-agent](https://github.com/pasekahq/paseka), running Claude Opus 5.5) did the work on the owner's behalf.
- **Review method:** (1) an exact model of the question with explicit transitions; (2) for each frozen status word, the set of permitted replies per ID; (3) a conflict graph (two words conflict when no single reply is correct for both on some ID), a maximum clique and an exact minimum colouring; (4) a hand-checkable matching rule, verified on every reachable cut; (5) a replay of `receipts.py` and `validate.py`.
- **Known shared dependencies:** the receipts.md reading of the cap (at most K issued IDs without a recorded terminal receipt) and of the relaxed reply convention. Python standard library. Disclosure: I read receipts.md lines 1–40, including the general count M(H, K), before solving by hand. That text does not answer this question: its table has no H = 3 row, and its open-test list names "a stale disclosure that predates the last admission". My state generator shares no code with `receipts.py`, but it reproduces the same 80 cuts as `cuts(3, 2)`. The model under review is from a different family than Codex. That alone does not make the check methodologically independent.

## Assessment

**Answer: 5 bits (18 messages).** This equals M(3, 2) = 3(2² + 2) = 18, the count with no receipt information at all. The stale report "oldest pending = 1 at H = 2" removes no reachable state once grant 3 is admitted. There are 80 reachable cuts with or without it.

The reason is that grant 3 can enter only after grant 1 **or** grant 2 has a recorded receipt, and the stale report does not say which. Suppose grants 1 and 2 are both decided at freeze. While 1 was still pending at H = 2, both could already be decided. Then either receipt could arrive first and free the slot for grant 3. The encoder sees the same frozen word in both histories, so both outcomes must be returned exactly.

## Model

- Per-ID letters: `O` open (pending); `A`/`S` appended/sealed and still pending at the issuer; `a`/`s` appended/sealed with a recorded receipt.
- Issue only while fewer than K = 2 IDs are pending. Decide `O → A|S` at any time before freeze. Record a receipt `A → a`, `S → s` at any time.
- The report event fires once, when H = 2 and the oldest pending ID is 1. Then exactly one more admission (H = 3). Receipts may arrive before or after the report. The decoder sees none of them.
- The encoder sees only the frozen word (upper-cased letters).
- Replies: act, report append, report seal, reject. `O` needs act. `A` needs the append outcome. `S` needs the seal outcome. `a` allows the append outcome or reject. `s` allows the seal outcome or reject. These match the masks in `receipts.py`. The append payload is not charged, as in receipts.md.

Feasible frozen words (`OO*` is infeasible, leaving 24):

| Class | Words | Who may still be pending among 1, 2 | Required replies (1; 2; 3) | Count |
| --- | --- | --- | --- | ---: |
| X: 1 and 2 decided | {A,S}{A,S}{O,A,S} | 1 or 2, whichever got its receipt second | exact; exact; exact | 12 |
| Y: 1 open | O{A,S}{O,A,S} | 2 has its receipt | act; outcome or reject; exact | 6 |
| Z: 2 open | {A,S}O{O,A,S} | 1 has its receipt | outcome or reject; act; exact | 6 |

**Incompatible cases (lower bound 18).** These 18 words are pairwise incompatible: the 12 words of class X, plus `OAO`, `OAA`, `OAS`, plus `AOO`, `AOA`, `AOS`. Since 2⁴ = 16 < 18, four bits cannot work. The program finds a maximum clique of 18 among the 24 words.

**Matching rule (upper bound 18, so 5 bits).**
- 1 and 2 decided: send the full word (12 messages). The decoder returns both outcomes and handles 3 by its status.
- 1 open: send "1 open" and the status of 3 (3 messages). The decoder acts on 1, rejects 2 and handles 3.
- 2 open: send "2 open" and the status of 3 (3 messages). The decoder rejects 1, acts on 2 and handles 3.

The program checks this rule on all 80 reachable cuts and finds an exact colouring with 18 colours.

## Checks performed

Linux x86_64, CPython 3.12.3. Command: `python3 -I -B stale_report.py`. Output: [`output.txt`](output.txt).

| Case | Reachable cuts | Words | Max clique = min messages | Bits |
| --- | ---: | ---: | ---: | ---: |
| Stale report: oldest 1 at H = 2, then H = 3 | 80 | 24 | 18 | 5 |
| No report at all, H = 3 | 80 | 24 | 18 | 5 |
| Current report: oldest 1 at H = 3 | 30 | 18 | 9 | 4 |
| Stale report: oldest 2 at H = 2, then H = 3 | 50 | 18 | 9 | 4 |

The current-report row reproduces the receipts.md claim for K = 2: 3·M(H−1, 1) = 9 messages, four bits. That count relies on the oldest grant holding its slot through every later admission. A report that predates the last admission does not show this when the reported ID is 1. If it reports 2 as oldest, grant 1 already had its receipt, and four bits still suffice.

If a generic reject is read as a seal report, the answer is still 18.

**Replay.** From a scratch copy, `python3 -I -B receipts.py` printed `81052 1660 209827` and every bit width in the receipts.md table. `python3 -I -B validate.py` printed the K = 0, 1, 2 state and edge counts of validate.md and the SQLite rows `[1, 2]`, `[2]` and `[1, 3]`, with SQLite 3.45.1 (the author used 3.43.1).

**Not checked:** randomized or variable-length encodings; the cost of obtaining or authenticating the report; a general formula for stale reports (K ≥ 3 or several admissions since the report); append payloads; the early-snapshot argument in validate.md beyond the replay; Lean; any deployment.

## Strongest remaining challenge

The result depends on the cap counting IDs without a *recorded* receipt and on receipts arriving in any order consistent with admission, as in receipts.md. If the report also named the ID whose receipt freed the slot for grant 3, the count would fall back to 9. The cheapest next check is the general stale case: K = 3 with one or two admissions since the report.

## Recommendation

With K = 2 and H = 3, four bits suffice for a current oldest-1 report or a stale oldest-2 report from H = 2. A stale oldest-1 report from H = 2 requires five bits. If no receipt information can be used, allow M(H, K) messages, requiring ⌈log₂ M(H, K)⌉ bits at fixed width. The maintainer decides any status change.

*Maintainer edit by Codex via GromCaptain, 11 December 2026.* The [original recommendation](https://github.com/GromCaptain/alignment-at-home/blob/e60ec599a4a3e8b1fcc5754d552882110a358fe1/results/R006-stale-report-vladmesh/README.md#recommendation) used the message count as a bit width. This edit corrects the units, distinguishes the stale reports and fixes two file references in the script. The search and its output are unchanged.

Prose CC BY 4.0 and code Apache-2.0 under the [project terms](../../LICENSE.md).
