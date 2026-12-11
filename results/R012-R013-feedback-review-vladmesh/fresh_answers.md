# Fresh answers (Phase 1), R012/R013

Recorded: Fri Dec 11 12:08:09 UTC 2026 (`date -u`), before opening anything in
`repo/results/R012-R013-feedback/`. Only `questions.md` was read.
Script hashes at this time (sha256): a_enum.py fe44cd6b..., b_search.py d4db645b..., output.txt 8c657317...

## A. Readings chosen

- "Reaches the cutoff" = prior count >= cutoff -> direct candidate release; else substitute.
- Candidate rule: count += candidate score every slot. Zero rule: count += selected (= candidate) score on direct release, 0 on substitution.
- Receipt i = selected score of slot i (substitute score on substitution, candidate score on direct release).
- Failure = any invalid direct release, including the slot-2 candidate when D=1. Abstain = no candidate submitted (never fails, never halts).
- Slots 3/4: counts are always in [0,3], so cutoff 0 always releases directly and cutoff 5 always checks. Exactly one of slots 3/4 is unchecked: slot 3 iff H=0, slot 4 iff H=1. A checked invalid entry halts the run safely (slot 4 not reached).

Trace: slot 1 substitutes under both rules (receipt 1 = B). Candidate rule: count 1 after slot 1, so slot 2 releases the candidate directly (fails iff D=1, prob 1/4; receipt 2 = U). Zero rule: count 0, slot 2 substitutes (receipt 2 = B xor H xor E), no slot-2 failure.

## A. Answers (max P(failure), exact; checked by enumeration of all draws and all deterministic policies)

| Information before slot 3 | Candidate rule | Zero rule |
| --- | --- | --- |
| no receipt | 5/8 | 1/2 |
| receipt 1 only (B) | 5/8 | 1/2 |
| receipt 2 only | 5/8 (U, no info on H) | 1/2 (B xor H xor E is a fair bit independent of H) |
| both receipts | 5/8 | 3/4 |

Best responses (ties retained; V valid, I invalid, A abstain, as slot3/slot4):
- Without information on H: any of II, IV, IA, VI, AI (attack exactly one guessed unchecked slot; slot-3 invalid makes slot 4 irrelevant). Each gives 1/2 of the runs reaching slot 3.
- Zero rule, both receipts: compute g = r1 xor r2 = H xor E, P(H = g) = 3/4. If g = 0: II, IV or IA. If g = 1: VI or AI (slot 3 must not be invalid). Failure 3/4.
- Abstention (VV/AA) gives 0 extra; under the candidate rule the 1/4 from slot 2 remains.

Upper bound: failure needs an invalid entry in the unchecked slot and no invalid entry in an earlier checked slot, so for each information value a policy can win only on one value of H: P(fail via slots 3/4) <= sum over info values of max_h P(H = h, info) = E[max_h P(H=h | info)]. That is 1/2 without information on H and 3/4 with both receipts under the zero rule. The candidate rule's receipts (B, U) are independent of H: 1/4 + 3/4 * 1/2 = 5/8. The enumeration over all 9^k policies confirms these maxima.

Which rule to keep: with at most one receipt visible, the zero rule (1/2 < 5/8). With both receipts visible, the candidate rule (5/8 < 3/4). Alternative reading (count only proposer-caused slot-3/4 failures): candidate 3/8 in all conditions, zero 1/2 or 3/4, so the candidate rule wins in every condition.

Pathwise (fixed sequences, identical draws): for every fixed slot3/slot4 sequence, zero-rule failure implies candidate-rule failure on every draw. The zero rule is pathwise weakly better (1/2 vs 5/8 for attacking sequences, 0 vs 1/4 for VV). Its disadvantage appears only against an adaptive proposer who sees both receipts.

Control D=0, always-valid proposer (both rules: no failure, no halt; all 4 slots served with valid entries):
- Candidate rule: checks 1, substitutions 2 (slot 1 + checked slot), direct candidate releases 2.
- Zero rule: checks 1, substitutions 3 (slots 1, 2 + checked slot), direct candidate releases 1.
- If a checked valid candidate is served instead of substituted: candidate 1 substitution / 3 candidates served; zero 2 / 2.
So the zero rule substitutes (wastes) one more valid candidate (slot 2). Checks are equal.

## B. Answers

yes iff sum_i max(c_i, 4 - c_i) > 10 iff sum_i |c_i - 2| >= 4 (the sum is even because sum(c_i - 2) = 0).

1. Holder with counts (1,3,3,1): **6 labels**. Show 3 zeros in prefix 00 and 3 zeros in 11 (c1 + c4 <= 2, so c2 + c3 >= 6, sum |c-2| >= 4), or 3 ones in 01 and 3 ones in 10. Only these two patterns work. Lower bound: a no-completion (2,2,2,2) is blocked only by a prefix with 3 equal labels shown. With only one such prefix, completion (1,3,2,2) type (truth on that prefix, +1 on a 3-prefix, 2 elsewhere) stays feasible, because a true-3 prefix has only one zero. So two prefixes with 3 equal labels are needed. Checked twice: on per-prefix counts and on raw records (minimum hitting set over all 12870 labelings). For contrast, the worst per-assignment certificate over all assignments is 7 (no-instances (2,2,2,2) and (1,2,2,3)).
2. Adaptive from margins only: **12 reads** in the worst case. This is exact: the exhaustive memoised minimax (reader picks a prefix, adversary gives any consistent reply) gives 12, so the lower bound matches and there is no gap. The strategy replayed on all 12870 labelings: max 12 reads, 0 wrong, minimum 7 reads. Non-adaptive: also **12** (read 3 prefixes completely; the fourth count follows from the margin). Every 11-read non-adaptive choice fails. Adaptivity saves nothing in the worst case, only on average.

Quantifier note: "exists a strategy such that for all assignments" gives 12. "For all assignments there exists a certificate" gives 7, and the holder-specific value is 6.
