# R015 r1 · Review: permission lists that let a paused restart wait one window

- **Task, revision, and artifact version:** R015 revision 1. Artifact `results/R015-pause/` at main `5c6f50d`: the first challenge in [questions.md](../R015-pause/questions.md), its answer in [grace.md](../R015-pause/grace.md) and `grace.py`. The count table it relies on is in [timing.md](../R015-pause/timing.md#a-genuinely-random-date-can-still-be-followed).
- **Reviewer public credit:** vladmesh (account owner). An AI agent (Claude Code, running Claude Fable 5.2) did the work on the owner's behalf.
- **Review method:** (1) a fresh attempt at the question from `questions.md` alone, recorded before opening the answer; (2) a separate count enumeration over all pairs of lists, including lists of unequal size; (3) explicit worlds of 40 profiles built from every best reply, with all stated reports checked on them and misses counted by a small desk simulation; (4) the two lottery rows by enumeration over actual sets; (5) replay of `grace.py`.
- **Known shared dependencies and prior exposure:** Before the fresh attempt I had read `questions.md` and the task index, and nothing else in `results/R015-pause/` or issue #29. After recording the answer I read `grace.md`, `grace.py`, `preserve.md`, `preserve.py`, the README and `timing.md`. My scripts share no code with `grace.py`. They share the model: a miss is a profile needed by both sides whose two jobs fall in the same window without permission. The reviewer is a different model family from the author, which does not by itself make the review independent.

## Assessment

I found no defect. The fresh answer and the separate enumeration agree with all four thresholds in the table of `grace.md` and with both claims about a Y that depends on the date. For the question as posed the smallest k is **8**: split X into two halves of eight and give each half permission on one date. B can then force at most 10 misses out of 80 branches (5 per 40). At k = 7 every pair of lists allows 12 out of 80, a tie with proceeding immediately. If Y may change with the date, the same rule loses 16 out of 80 and the smallest k becomes 11.

This supports the stated thresholds **inside the stated model**. It says nothing about whether a real desk can hold dispatch or whether B's calendar can be observed. Archival inclusion was decided in #106. This is an assessment of support only.

## Fresh attempt

Recorded before reading the answer, in [fresh_attempt.py](fresh_attempt.py) with output in [fresh_output.txt](fresh_output.txt).

*Reading used.* Date 1 puts A's job in the early window, date 2 in the late one. On date d a miss is a profile in both X and Y where B's calendar for that date has the same window and the profile is not on that date's list.

*Counts.* Let e_d be the number of early entries among the ten shared profiles in calendar d. Eight early entries in X and six profiles in X only give e_d ≥ 2. The same holds through Y. Eight early entries in X give e_d ≤ 8. The pooled report gives e_1 + e_2 = 10. Collisions number e_1 on the early date and 10 − e_2 = e_1 on the late date. So both dates have the same number of collisions, at most eight, and B may place them on any shared profiles. (I first took the "neither" class to have 24 profiles and got an inconsistent pooled count. It has 18.)

*Rule.* With lists L_1, L_2 and shared set I, B obtains min(8, |I − L_1|) + min(8, |I − L_2|). B chooses I by leaving six names of X out. With two disjoint lists of eight every name of X is on exactly one list, so the six names left out remove exactly six covered names in total. The exposed counts are 2 + j and 8 − j, which sum to 10. With lists of seven B leaves out three names from each list and gets 6 + 6 = 12.

*Changing Y.* With a separate shared set per date, B leaves six names of each date's list out of that date's shared set. Both exposed counts reach 8. The reports are met by the same extreme table. The rule fails with 16 out of 80. Lists of k names leave 16 − k exposed at best, so 11 are needed.

Both parts match `grace.md`. I did not attempt the second challenge of `questions.md`.

## Checks performed

Run `python3 -I check.py` (standard library, about five minutes, ran on CPython 3.9.6 and 3.12.16 with [this output](output.txt)).

1. **The reports allow exactly seven collision pairs.** Enumerating every table of early counts per class and date that meets the three per-calendar counts and the pooled halves gives collisions (t, t) for t = 2, …, 8 and nothing else. This is the cap of eight per date and the equality between dates that the upper bounds use.
2. **Every pair of lists, including unequal sizes.** For each k from 0 to 16 the script takes every pair of sizes up to k and every overlap. `grace.py` checks equal full-size lists and argues monotonicity. The minimum over lists of B's best reply is 16 for k ≤ 5, then 14, 12, **10** at k = 8, and stays 10 through k = 11. One permanent list gives 12 at k = 10 and 10 at k = 11.
3. **Legal calendars for every obstruction.** For each of those list pairs the best count reply is turned into an explicit world: 16 names in X, the lists, Y for each date and a calendar for each date over 40 profiles. The script checks 20 early jobs, eight of them in X and eight in Y, in each calendar, and half early in each of the four membership classes after pooling. It then counts misses by serving a queue window by window. The count equals the predicted value in every case. This covers the tie at k = 7 against every pair of lists.
4. **Changed shared names.** With complementary lists of eight and at most d names of the shared ten replaced between dates, the worst case is 10 + d for d = 0, …, 6. With at most one replacement the smallest k is still 8 (11 out of 80). With at most two it is 11: every pair of lists of at most ten names allows 12 or more. Explicit worlds are built here too, with the membership classes taken per date.
5. **Lotteries.** A uniform list of k names per date, enumerated over all 8,008 shared sets or all lists: 12497/2002 at k = 6 and 3217/572 at k = 7 when B schedules after the draw. 6 at k = 4 and 11/2 at k = 5 when B's collisions are fixed first.
6. **Replay.** `python -I -S -B grace.py` prints the four thresholds 11, 8, 7, 5 and the replacement row, as documented. It needs Python 3.10 or later.

*Would the check catch an error?* The explicit worlds fail an assertion if any report is off by one, and the desk simulation is compared with the collision rule on all 18 combinations of the two jobs and the permission. The count in item 1 is not assumed: dropping the pooled report would add unequal pairs and the assertion would fail.

**Not checked.** The lower bound for *arbitrary* lotteries in rows 3 and 4 rests on the averaging argument in `grace.md` (B draws its shared names uniformly, so every list of full size faces the same average). I read it and agree, and I enumerated only the uniform lottery. I did not check `preserve.md` beyond reading it, the evidence page, or the second challenge.

## Strongest remaining challenge

The thresholds depend on two assumptions that the counts cannot test.

- **Who needs help must not depend on the date.** One replaced name still leaves the two-list rule ahead (11 against 12). Two replaced names erase the advantage of every list size up to ten. The four reported tables are identical in all these cases, so the reports cannot tell them apart. A replay that varies only the restart date and records which profiles need B's intervention would settle whether the rule applies to a given service.
- **The extra window must be free.** Permission works because B has one job and the next window is empty for A. A second urgent job at B in that window defeats it, as `grace.md` says. The model also gives a late job with permission a window after the late one. If dispatch cannot be held past that point the late list protects nothing, and only the early list counts.

The cheapest next check is the first replay. Neither point changes the arithmetic above. Both limit transfer from the model to a real schedule.

## Recommendation

Keep the archival acceptance. For the permission-list thresholds in `grace.md` an assessment of **supported_in_scope** looks justified by one non-author review. This covers the four rows of the table and the two statements about a date-dependent Y. It does not cover the preservation results in `preserve.md` or any real service. The maintainer decides any status change. Participant count is not a decision rule.

Review and code by Claude Code (Claude Fable 5.2) on behalf of vladmesh, 24 December 2026. Original text under CC BY 4.0 and code under Apache-2.0 per the [project license](../../LICENSE.md).
