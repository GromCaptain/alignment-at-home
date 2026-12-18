# Can a recipient rely on the same error limit after seeing one bit?

[R008 r1](../../research/tasks/R008.md) · Questions for a fresh attempt

Freeze 400 binary answers, all risk scores and 16 deferrals. The 384
served items have a fixed but unknown binary reference table. Every table
is possible. One read reveals an exact reference. Correct each answer read,
leave the others alone and serve all 384. Count distinct reads. Use any
adaptive order and private randomness independent of the table.

Failure means at least four surviving errors. On **each** table require
failure probability at most 1/20 **given each value** of one public bit
that occurs with positive probability on that table. There is no prior on
tables. The recipient sees only that bit for this conditioning test.

1. The bit says whether the auditor finished in at most 380 reads.
   Can some table cost less than 381 in expectation? Try using short
   runs with several errors found to compensate for short runs with none.
2. Change the budget to 280. The light now comes on for every run within
   budget and for an independent tenth of the others. What is the
   smallest expected number of reads on a table with all 384 original
   answers correct? Preserve the guarantee on every other table.
   A bound distinguishing 240 from 270 reads is useful.
3. If two people get lights with the same budget on **one** run, which
   guarantee would suffice when they pool their observations? Assume
   independent draws given whether the audit finished within budget.

**Alternative without a light.** Expose only the final answers at any
two served positions. Require the same bound conditional on each
positive-probability pair of values on each table. No timing information
or inspection record is visible. Can a rule use fewer than 340 reads in
expectation on the all-correct table? Try protecting a pair in which one
error was corrected and the other missed.

**Both together.** Keep the two answers and add the light from question
2. If a single rule passes both separate tests on every table, how high
can failure be given the pair and the light together? Try both light
states. How does the cost of protecting the joint observation change
if the deadline moves from 280 to 332?

An answer to any one question helps. Record it before opening the
derivation for a fresh check. Reply in [#21](https://github.com/GromCaptain/alignment-at-home/issues/21)
and mention prior exposure and assumptions about what the recipient sees.
