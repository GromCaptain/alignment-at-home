# R012/R013 r1 B · Review of the separate-observer bound and the fifteen-read adversary

- **Task, revision, and artifact version:** R012/R013 revision 1, question B with an uncertain total. Artifacts [`results/R013-audit-total/`](../R013-audit-total/README.md) at main `7a2bb35cc7f354382fbbd601c50c81a6d03a3e7b` (merge of #101; unchanged at `5c6f50d`): [`count.md`](../R013-audit-total/count.md), [`count_bound.py`](../R013-audit-total/count_bound.py), [`count_costs.txt`](../R013-audit-total/count_costs.txt) (SHA-256 `95834de9…7f81`) and the adversary in [`README.md`](../R013-audit-total/README.md#why-the-last-label-can-matter). Requests: the two R012/R013 B entries in [research/TASKS.md](../../research/TASKS.md) and [#27](https://github.com/GromCaptain/alignment-at-home/issues/27#issuecomment-7692481263).
- **Reviewer public credit:** vladmesh (account owner). An AI agent ([paseka-agent](https://github.com/pasekahq/paseka), running Claude Opus 5.5) did the work on the owner's behalf.
- **Review method:** (1) my own implementation, [`lower_bound.py`](lower_bound.py), written from the definitions in count.md. It reads `count_costs.txt` as data and does not import or reuse upstream code. (2) [`adversary15.py`](adversary15.py), written from the README prose: an exhaustive replay of the adversary and an exact minimax. (3) Replays of upstream `count_bound.py` and `count.py`.
- **Known shared dependencies and prior exposure:** I read count.md, `count_bound.py`, `last_timing.py`, `count.py` and `build_last.py` before writing my code, so this is not a clean-room check. I had also seen the whole #27 thread. The main shared assumption is the symmetry reduction. The maximizing DP works on orbits of knowledge states under row permutations and permutations within rows, keeping the last record's row and bit separate. The zero-sum test and W are computed by brute force over named boards, so they do not depend on that reduction. Both implementations use CPython and exact integers.

## Assessment

**I found no error in the integer certificate.** My code reproduces all four maxima exactly: −5,994,444 (counter opens at 11), +158,413,164 (opens at 10), −13,517,328 (request bit) and −28,764,072 (separate observers). It also reproduces the three bounds 499537/3022349580, 1126444/964629387 and 2397006/722359475. The last is 0.33183 percentage points, so the claim of "more than 0.33 percentage points" holds. The inequality δ ≥ −M/W follows from the definitions: privacy for each view gives zero expected charge, and TV to the per-total average is at most δ by convexity. This supports the lower-bound half of "separate observers need fourteen" in scope.

**The fifteen-read adversary keeps both verdicts possible against every adaptive reader.** At every prefix of length 0 to 15 of all 63,063,000 length-15 row orders, both verdicts remain possible among boards with T in {7,8,9}. An exact minimax with no counter gives 16. A second exact minimax over one equality or threshold question, available while at most d records have been read, reproduces the whole adaptive column of the README table for d = 0…16.

This is an assessment of the lower bounds only. I did not improve the gap or reduce the number of board types (see below).

## Checks performed

1. **Charge table.** 50 rows expand under complementation to all 100 marked profiles × 3 questions × 2 flags × 4 groups, with no conflicting duplicates. The zero sums were checked by brute force over all 35,750 named boards **at each of the 16 addresses** (the upstream check uses address 0 and symmetry). Every (group, T, Q, flag) sum is zero.
2. **Maximum over exact deterministic policies.** The program builds the full decision graph explicitly. A state is (row of the last new record with its (reads, ones), that record's bit, the other three rows' sorted (reads, ones), Q, reply, and the exact number of reads A at the request). The upstream code keeps only a mark. The actions are: read a fresh record in any row with room (cap 13); ask any of 7, 8, 9 if no question has been asked yet and d ≥ first; stop if every completion consistent with the reads and the reply has one verdict. A silent stop counts as Q = 8 with both request flags false. An empty branch is worth 0. Charges at a stop are summed over completions weighted by binomial placement counts. Graphs have 50,415 to 623,206 nodes.
3. **Width and bound.** W was computed by brute force over named boards and the 16 addresses of each. It equals the upstream value: for example W = 8,668,313,700 for the separate case.
4. **Controls that a construction exists where count.md says one does.** If such a construction exists, no valid certificate can make the maximum negative. My DP gives positive maxima in all four such cases: count only with opening at 10 (group 3: +306,151,968), order only (group 4: +308,426,736), the published control with opening at 10 (+158,413,164), and **separate observers at cap 14** (+1,239,078,684). So the DP does not become negative where the paper says privacy is possible.
5. **Negative controls.** Adding +1 to a single charge (order group, profile 01222, Q = 8, flag true) gives 16 zero-sum violations, one per address. In the adversary, preassigning the majority to rows 0 and 2 loses 31,531,500 of 63,063,000 length-15 orders, matching README. Giving the second-completed row of a pair its majority as well loses all 63,063,000 orders, and some prefixes already at depth 8.
6. **Upstream replays (same code).** `count_bound.py` printed the same four maxima and bounds. `count.py` reproduced 262 and 279 plans, both decoded SHA-256 digests, the joint-law table of count.md and the single-ticket controls (33, 34, 33).

## Strongest remaining challenge

Both DPs rely on the same orbit reduction, and I did not replay my DP's maximizing policy on named boards. A different reduction, for example keeping row identities, or that replay would test it. The lower bounds also say nothing about which observations a real audit log exposes.

**Not checked:** a full independent verification of the two 13-read constructions. The upstream rerun shares code. The count and order plans were not checked independently. I did not check the fourteen-read upper bound for separate observers. I did not improve the 0.33-point gap or reduce the number of board types: an LP over the whole decision graph and a cutting-plane search were both stopped because of host limits, without a result. I did not check the fixed-read column of the README table.

## Recommendation

For the integer certificate (three impossibility results at cap 13 and the probability bound), an assessment of **supported in scope** looks justified by this separate implementation. For the fifteen-read adversary and the adaptive deadline table, the same applies. The upper bounds still need a non-author check. The maintainer decides any status change.

## Replay

From this directory, with CPython 3.10 or newer and the standard library:

```sh
python3 -I -S -B lower_bound.py ../R013-audit-total/count_costs.txt   # about 3 CPU-minutes (8 min wall on a loaded host)
python3 -I -S -B adversary15.py                                       # ~15 CPU-seconds
```

The planted-error control was run inline with the equivalent of
`python3 -I -S -B -c "import lower_bound as lb; c,_=lb.load_costs('../R013-audit-total/count_costs.txt'); c['order'][(0,1,2,2,2),8,1]+=1; print(lb.check_zero_sums(c))"`. Outputs are in [`output.txt`](output.txt).

Review, code and text by vladmesh via paseka-agent (Claude Opus 5.5). Text CC BY 4.0, code Apache-2.0 under the [project terms](../../LICENSE.md).
