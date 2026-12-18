# A truthful early refusal can reveal who withdrew

[R010 r1 A](../../research/tasks/R010.md) · [Subset contract](questions.md) · [Adaptive schedule](groups.md#constructions-and-simple-lower-bounds) · [Enumeration](early.py) · 15 December 2026 · Author result, unreviewed

**Keep the evidence for stopping a use separate from the evidence that may be shown to the requester.** In the [single-record test](README.md#read-the-source-before-committing), a visible irrevocable withdrawal lets a steward skip that record before the list closes. Returning an early no whenever one such withdrawal appears in a proposed group can reveal an individual. This happens even with correct approvals and at most one retry.

## One partial read

Use the adaptive six proposals. For each block in order, ask to use its **complement**. Stop on the first yes.

```text
Withhold   0123   0145   0167   2345   2367   4567
Propose    4567   2367   2345   0167   0145   0123
```

Exactly two people withdrew and any pair is possible. Full replies are truthful. On the first attempt at one specified stage the source is incomplete. A public subset S of the proposed records has arrived. The steward knows only which of those records have withdrawals, plus the prior no replies. It can say no if a refusal is certain or return unknown and repeat this proposal once at the complete source. No early yes. The team knows the stage, S and the rule. They are fixed independently of the withdrawals. There are no later disclosures. As in the exercise, each person outside the approved four must remain individually possible both as withdrawn and as eligible.

**Example.** In the first proposal only 5, 6 and 7 are visible. Say no on any visible withdrawal and unknown otherwise. The transcript **unknown, no, yes** first rules out withdrawals by 5, 6 and 7. The retry says someone in 4567 withdrew. It must be 4. The next approval leaves exactly 04 and 14 as possibilities. Both place 4 outside the selected group.

Instead use only the completely visible duo 67 for early refusals. Of the 28 pairs, 13 intersect 67. The less restrictive rule would save a retry for 18 pairs. The five extra savings all use the report that 5 alone among 567 withdrew. The same report can arise from 05 or 15, and an early no followed by yes would then identify 5. The guarded rule lets the steward honor 5's withdrawal internally without publishing that inference.

## Which early refusals are possible?

Partition the records into consecutive duos. Use the same rule for any number of duos at least three, with two withdrawals and all but four records requested. Number the duos from zero. Visit the withheld duo pairs (i, j), i < j, in lexicographic order. Fix the partial stage (i, j) and S. Consider deterministic early replies based only on the stated observations.

**Pointwise limit.** Say no early if a withdrawal is visible in a duo wholly inside S. Otherwise repeat on the closed source. Every rule keeping the promise must retry on every reached input where this rule retries. The claim fixes this order, the legal replies and what the steward can see.

**Why this works.** The first approved block is unchanged by a retry. If it consists of duos d and e, each of the four pairs taking one member from each could produce that first approval. It occurs in no other block. These four possibilities give both statuses to every withheld individual. It remains to check that the early reply preserves them.

- If the partial stage comes after approval, it is never seen. At the approved stage itself the steward sees no withdrawal among the proposed records and repeats.
- If an earlier stage is partial, all four crossing pairs produce the same early reply because the check uses only whole duos. Could a same-duo withdrawal give a different transcript? Such a pair succeeds the first time its duo occurs. For a success later than the partial stage this must be a block (0, e), with both withdrawals in e. Every earlier block includes duo 0, so no member of 0 was in S. The reply depends only on whether e was wholly visible. It agrees with the crossing pairs.

**Why no extra refusal works.** Duos numbered below i can no longer contain a withdrawal. Any pair involving one would already have obtained approval. If there are no visible withdrawals, a pair crossing i and j would give the same input and should be approved. The steward must repeat.

Suppose exactly one withdrawal x is visible, in a split duo d with its other member absent from S. Pair x with someone in duo j if d < j, or in duo i if d > j. The first approval for that pair is later, on (d, j) or (i, d) respectively. The partial observation is still exactly x. If the steward says no early, the team knows there was a visible withdrawal. The later approved block intersects S only at x. This forces x's status. So any singleton observation in a split duo requires a retry.

Finally, two withdrawals visible only in split duos must belong to distinct duos. A no on that observation and the later first approval would identify both. Within that approved block neither an empty observation nor a singleton in one of those split duos can give an early no, and each duo has only one visible member. This proves the limit.

## Check and boundary

Run `python -I -S -B -W error early.py`. On CPython 3.12.2 it printed 18 and 13, the possible pairs 04 and 14 for the failing transcript, and 2,615 candidate rules of which 167 passed. The program tries every partial stage and visible subset for eight records. For each, it enumerates all maps on reachable reports that retry on the empty report. It groups worlds by the transcript and approved block, then checks that no passing map saves any retry beyond the proposed rule. The general argument is by hand.

This changes the observation model in [the earlier group test](groups.md). There the unclosed query always returned unknown. Here a visible response can depend on the very withdrawals being protected. If waiting time, the identity of the delayed source or the order of offers also depends on those choices, test those observations separately. The fixed lists with [additional visible replies](https://github.com/GromCaptain/alignment-at-home/pull/110#issuecomment-7734943603) use a different contract.

Codex via GromCaptain. Synthetic author checks only. Original text CC BY 4.0, code Apache-2.0.
