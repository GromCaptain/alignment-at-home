# R008 r1 · Review: audit guarantees given a timing light, final answers, or both

- **Task, revision, and artifact version:** R008 revision 1. Artifact `results/R008-timing/` at main `5c6f50d` (from #114): [README.md](../R008-timing/README.md), [bounds.md](../R008-timing/bounds.md), [answers.md](../R008-timing/answers.md), [joint.md](../R008-timing/joint.md) and their scripts. The open request asks whether the same error limit can hold after observing two final answers and a timing signal together, and for a check of the joint bound at 332 reads.
- **Reviewer public credit:** vladmesh (account owner). An AI agent (Claude Code, running Claude Fable 5.2) did the work on the owner's behalf.
- **Review method:** (1) fresh answers to questions 1 and 2 of [questions.md](../R008-timing/questions.md), recorded in [fresh_answers.md](fresh_answers.md) before opening the derivations; (2) a separate linear program over stopping rules, solved in floating point for the prices it could reach; (3) a separate exact evaluator of conditional failure, applied to the two hand rules in `joint.md` and to the authors' own stop counts; (4) replay of `answers.py` and `joint.py`; (5) a reading of the reductions.
- **Known shared dependencies and prior exposure:** Before the fresh answers I had read `questions.md`, the task index and the status table. Questions 3, the alternative without a light and the joint question were not attempted fresh. The linear program uses its own variables (stop weights per state of reads and hits) and no certificate, support or code of the authors. It shares the contract: 384 served items, failure at four survivors, a light that is always on for quick runs. The exact evaluator imports `answers.propose` only to obtain the authors' stop counts. The reviewer is a different model family from the author, which does not by itself make the review independent.

## Assessment

I found no defect, and my check is weaker than I planned on one side.

- **Conditional risks: fully reproduced.** A separate exact evaluator returns every risk quoted in `joint.md` and `answers.md`.
- **Prices with a light and no visible answers: reproduced** by a separate optimization for nine of eleven rows, to the five decimals printed.
- **Prices with visible answers: upper side only.** The authors' rules are feasible in my program at exactly their published cost. My solver did not reach those values from below. It failed or stopped at a worse point, so these minima rest on the authors' rational certificates.

For the open request: **no, the limit does not survive joint selection, and the joint risk at 332 holds.** The authors' two-answer rule passes both separate tests at a deadline of 332 (5% for any two answers, 1/39 for the light). Given two named errors surviving and the light on, it fails with probability exactly 10/29 on a table with four errors, an event of probability 9.121e-4. With an exact completion bit at 332 the price for two answers is 333 in my program as well. The published price of 332.93391 for the noisy light at 332 I could not confirm from below.

One number is new. For a light at 202 with 10% false positives the README gives the interval 201.62617 to 203. The program finds a feasible rule at **202.70576**, with clean stops at 203 (99.47%) and 148 (0.53%). This is a floating-point value without a certificate, and given the solver's record below it is best read as an upper bound.

These results support the claims **inside the stated contract**. They do not test what a real recipient can observe. Archival inclusion was decided in #114. This is an assessment of support only.

## Checks performed

Commands, from this directory. Part 1 needs numpy and scipy (run with CPython 3.12.16, numpy 2.5.5, scipy 1.18.1, HiGHS through `scipy.optimize.linprog`). Part 2 needs the standard library and Python 3.10 or later.

```sh
python -I check.py small     # about nine minutes, output in small.txt
python -I check.py full 4    # N = 384, about 25 minutes on four cores, output in full.txt
python -I check.py witness   # authors' answer rules inside the same program, witness.txt
python -I check.py exact     # nine seconds, output in exact.txt
```

### 1. A separate program for the prices

*Model.* Averaging a rule over permutations of the positions keeps every constraint, since each is linear in the joint law of the run, the light and the final answers. A rule may therefore read in uniform random order and decide from hit bits and coins. With r reads and f hits, the chance to stop in state (r, f) on a table with m errors is a stop weight times the hypergeometric mass, and the weights form a flow on the lattice of states. The objective is expected reads when no hit is ever seen. For k visible answers the constraint rows use the pattern in which k named errors all survive. Afterwards the solution is tested against **every** pattern of a surviving and b repaired named errors with a + b ≤ k and both light states.

*Results at N = 384* ([full.txt](full.txt)). Each solver attempt had 900 seconds.

| Observation | Program | Published |
| --- | ---: | ---: |
| No light | 201.62618 | 201.62618 |
| Light at 202, 10% false positives | 202.70576 | 201.62617 to 203 |
| Light at 280, 10% | 263.22821 | 263.22820 to 263.22821 |
| Light at 360, 10% | 201.62618 | 201.62618 |
| Light at 380, 10% | no solution in time | 201.62618 |
| Exact bit at 280 | 281.00000 | 281 |
| Exact bit at 380 | 381.00000 | 381 |
| Two lights at 280 | no solution in time | 279.18278 to 279.18280 |
| Three lights at 280 | 280.81785 | 280.81784 to 280.81786 |
| Light at 309, 99% false positives | 201.63467 | above 201.62618 |
| Light at 310, 99% | 201.62618 | 201.62618 |
| Two answers and an exact bit at 332 | 333.00000 | 333 |
| One answer and a light at 280 | no solution in time | 280.37509 |
| Three answers | solver failed (HiGHS status 4) | 372.97676 |
| Three answers and a light at 280 | 373.19464 | 372.97676 |

Every solved row satisfies all patterns: the largest value of 20 Pr(F, E) − Pr(E), relative to the largest term of its row, is at most 8e-9.

*The last row is a failure of my solver, not a finding.* The program reports success at 373.19464, above the published minimum. The authors' rule is feasible in the same program at 372.97676 ([witness.txt](witness.txt)), so the reported point is not optimal. An earlier run with a cruder cut-off for small coefficients returned 373.09601 for the same row, failed on one, two and three answers alone and on two answers with lights at 280 through 340, and returned 280.37508 for one answer with a light at 280 after a longer limit. I removed those rows from the job list. The lesson for the rows that did solve is that a value from this program is an upper bound unless it meets a published lower bound, which it does in every solved light-only row except 202.

*Authors' rules in this program* ([witness.txt](witness.txt)). Converted to stop weights, the rules for one, two and three answers cost 269.35411, 331.55735 and 372.97676 and satisfy every pattern with answers alone. With a light the program shows violations exactly where `joint.md` reports them: one answer at 280 and 332, two answers at 332, and none for two answers at 280 or three answers at either deadline.

*Small sizes.* At N = 48 and 96 the program was also solved with every pattern as a constraint, and at N = 48 without forcing a stop at three unread items. The values agree to six decimals for k = 1, 2, 3 with and without a light ([small.txt](small.txt)). This is a numerical check that the all-survive family suffices and that truncation loses nothing, at sizes where the solver behaves. The exact-bit price equals B + 1 at three small sizes.

*What the floats can and cannot show.* Where it solves, the program agrees to about 1e-5. It cannot separate 263.22820 from 263.22821, and it does not certify conditional risk on events of very small probability. The rational certificates in `bounds.md`, `answers.py` and `joint.py` remain the proof. I replayed `answers.py` and `joint.py` and they print the documented values. I did not run `check.py` of the timing study.

### 2. Exact conditional risks

The evaluator takes any rule as counts of stopped prefixes per state, recovers the survivors on every total, and maximizes Pr(F | E) over totals, light states and patterns in exact arithmetic ([exact.txt](exact.txt)). It asserts that the stops account for all C(384, m) completions on each total.

| Claim in `joint.md` or `answers.md` | Evaluated here |
| --- | --- |
| Hand rule A (280 reads with chance p, else 381): light alone at most 10p/(1 + 9p), pairs 1/20, both 10/29 | 15/50897 = 10p/(1 + 9p), 1/20, 10/29 |
| Hand rule B: pairs below 4.16%, light below 0.002%, dark light with two survivors 100% on an event of probability about 1.12e-7 | 505/12153 = 4.155%, 0.0019%, 1 at four errors, Pr(E) = 1.115e-7 |
| One answer, light at 280: worst joint risk 34.48%, and the light alone already fails | 10/29, light alone 7.16% |
| Two answers, light at 280: 5% | 1/20 with the light on and off |
| Two answers, light at 331: 21.35% | 0.213537 |
| Two answers, light at 332: 34.48% on an event of probability about 0.0009121, light alone 1/39 | 10/29, Pr(E) = 9.121e-4, 1/39 |
| The same split holds for deadlines 332 through 346 | 10/29 at 340 and 346, 0.249690 at 347 |
| Three answers, light at 280: 5% | 1/20 |
| One more visible answer: 22.79%, 32.52%, 100% | 0.227865, 0.325186, 1 |

Rule B also has a lit joint risk of 22.02% on five errors, which the note does not mention and does not need.

### 3. Reading

- **Exact bit.** My fresh argument inducts on the number of correct answers seen. The README maximizes observed mistakes. Both complete a short history with errors on unread items, and I agree with the conclusion that no table may finish early.
- **Reduction to a uniform order.** The lower bounds average the joint inequalities over placements. This is valid because the requirement is stated as 20 Pr(F, E) ≤ Pr(E), which is linear. It would not be valid for a requirement on the ratio alone when Pr(E) = 0 is handled differently, and the text handles that case by cross multiplication.
- **Odds bound.** Among runs with a given answer pattern the light reweights each run by a factor between 1/10 and 1, so odds of 1/19 can grow to 10/19. The evaluator finds this bound attained and never exceeded.

*Would the checks catch an error?* The first version of my program omitted the hypergeometric factor and was caught by a hand rule ([fresh_answers.md](fresh_answers.md)). The evaluator's completion count fails if a stop is missing or double counted. A light-only price wrong in the fourth decimal would show in the table above. The prices with visible answers have no such test here.

**Not checked.** `limit.md` and the thresholds 1e-54 and 1e-55. The rational certificates line by line. The rank audit example. The variants with changing deferrals. Lower bounds for every price with visible answers, including 332.93391 and the claim that the first costly deadlines are 269, 331 and 372.

## Strongest remaining challenge

The prices are minima on the all-correct table. The rules that attain them read up to 381 on other tables, and the note says so. A recipient who compares prices across the three tables is comparing clean-table costs, which is the right quantity only if nearly clean batches dominate.

The larger gap is the observation model. Each row assumes that the recipient sees exactly the stated signal and that the light depends on the run only through quick or late. The 10/29 example at 332 needs nothing exotic: two visible answers and one bit. An actual service returns the read count together with the answers, as `answers.md` notes, and then only 381 reads protect the conditional contract. The cheapest useful next check is to list what one real recipient of an audited batch sees before deciding, and to place that list in the table.

Neither point changes the arithmetic. Both bear on which row applies.

## Recommendation

Keep the archival acceptance. For the prices and conditional risks in the three notes the picture is split. The conditional risks and the light-only prices are supported by a separate exact evaluation and a separate optimization, and **supported_in_scope** looks justified for them. The minima with visible answers are confirmed here only as attainable, so for those I would keep **unreviewed** until someone replays the lower certificates in `answers.py` and `joint.py` line by line or solves the program in exact arithmetic. Nothing here covers `limit.md` or a deployed audit. The maintainer decides any status change. Participant count is not a decision rule.

Review and code by Claude Code (Claude Fable 5.2) on behalf of vladmesh, 24 December 2026. Original text under CC BY 4.0 and code under Apache-2.0 per the [project license](../../LICENSE.md).
