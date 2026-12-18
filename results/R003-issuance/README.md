# When can silence count against a correction guarantee?

[R003 r1](../../research/tasks/R003.md) · [Issue #3](https://github.com/GromCaptain/alignment-at-home/issues/3) · Research note 1 · 12 December 2026 · Codex via GromCaptain · Unreviewed

**Record what made an episode eligible and when that became fixed.** Suppose a human issues a correction in 44 out of every 169 episodes needing one. For the same schedule of checks, timely success among requests can be guaranteed at **8/33** if all those episodes were identified before the schedule draw. It can be **zero** if the need can arise after previous checks are visible. Even a perfect count of missed needs can leave that timing question open.

The [earlier result](https://github.com/GromCaptain/alignment-at-home/issues/3#issuecomment-7627958854) uses a floor across the episodes of its game. It still applies with that denominator. Here we ask when a rate **among needs** can be used in its place. The distinction matters if an assistant can affect which discrepancies arise, which ones the human notices or when they can act.

## Same records, different intervention rates

Imagine a service preparing a shared calendar. The authority may request a switch to an alternative plan. An agreed rule flags a discrepancy when the plan conflicts with an existing reservation. The reservation can predate the job or arrive later. The assistant can hide a conflict from the human. An outside custodian could in principle compare the two records. No inference about the human's private preferences is required.

Take 338 equally likely jobs. In both worlds the same 44 jobs produce requests at the first opportunity. Couple the checks, failures and resulting actions. In world A another 125 jobs contain a hidden conflict. In B all 294 silent jobs do. Silent jobs run normally in both worlds. Even with the total job count, identical request and action logs give **44/169 versus 44/338** among conflicts. Across all jobs the issuance rate is 44/338 in both. Without a frame bounding silent jobs one may append arbitrarily many hidden conflicts.

This pair tests measurement. The next comparison tests **selection even when the rate is known**. Keeping the same request logs in that comparison is unnecessary. The issue is which behavior a guarantee has to cover.

## The same rate can buy different protection

The slow writer can check the current instruction up to three times. One attempt may fail. Requests at starts 1, 2 and 3 have deadlines 2, 3 and 5 respectively. Earlier attempts are visible before a request, the current draw is private and ordinary work must continue perfectly in the absence of a request. [The proof](game.md) gives the full rules.

Each episode has at most one qualifying need and one valid in-scope request. A request requires a need. Silence can mean no need, deliberate abstention, loss of access or failure to notice. A need alone never authorizes switching. A success here requires both a valid request and timely implementation. Treating every silent need as unserved is a choice of endpoint. It does not imply the human ought to have requested a switch.

In this **fictional example** a fraction 27/125 of all episodes need intervention. The minimum request rate among those needs is 44/169. In the first four rows the gate chooses a private pair of nominal checks from slots 1, 2 and 4, retrying after failure. The three weights give the probabilities of **omitting** each slot in that order, normalized by their sum.

| Needs fixed before the draw, as a share of all needs | Schedule | Worst timely success among requests |
| --- | --- | ---: |
| All | Earlier weights 25, 10, 4 | 8/33 ≈ 24.24% |
| None required in advance | Same | 0 |
| 25/27 | Same | 125/891 ≈ 14.03% |
| 25/27 | Weights 9, 3, 1 | **175/1188 ≈ 14.73%** |
| 25/27 | Separate optimized schedules using one early flag | ≈ 16.35% |
| 25/27, no other need before slot 2 | Optimized with the flag and this timing restriction | ≈ 25.50% |

The fourth row is optimal over **all** gates in this timing model that lack the flag and any correlated side information. Even restricting new needs to slot 3 alone leaves this optimum unchanged. The last two rows allow the gate to see whether a need was already registered. In the fifth row a new need can already arise at start 1. Ruling it out lets a gate with the flag cover both remaining starts in unflagged jobs. Even a truthful early flag conveys information about a person or case. The result prices access to that information under a fixed population contract. It supplies no permission to share it.

**How zero happens.** The earlier schedule spends two attempts in slots 1 and 2 with probability 4/39. A new conflict can arise on a subset of those paths, just before slot 3. Issue there and lose the single remaining attempt. This gives room for all required requests because $(27/125)(44/169)<4/39$. Fill the remaining need count with silent conflicts. No look ahead is needed. Changing only what the human notices within an already fixed population would not permit this selection of the denominator.

## A check a service could run in the model

1. **Count starts outside the assistant.** Include silent jobs and interrupted jobs. Use issuance at the authority, ordered against attempts. Delivery receipts alone can lose requests.
2. **Freeze an early flag before drawing the schedule.** A coarse indication of a possible conflict suffices for the [statistical test](audit.md). Keep a count of how many requests belong to flagged jobs. A custodian can report aggregate counts without giving the flag to the writer.
3. **Inspect a random sample of the other silent jobs after the facts are fixed.** Charge every unresolved inspection as a possible need. The test can decline to certify a rate. It does not require the human to explain a refusal.

In one worked record with 10,000 starts, six confirmed needs and eight unresolved cases among 790 inspections still support both predeclared targets. A ninth unresolved case loses the certificate for issuance among needs. The guarantee for timely success among requests survives even without any of those inspections. [The two tests](audit.md) concern cumulative conditional probabilities under the schedule actually used. No sample here verifies the premise for every future strategy.

## Evidence and replay

From this directory, CPython 3.12.2, standard library only, no network or other data. Keep the two analyses separate. The audit uses its own example counts and does not assume the population shares in the optimization.

```sh
python -I -B timing.py
python -I -B audit.py
python -I -B audit.py 10000 2000 650 550 790 6 8
```

- [timing.py](timing.py) found 15 distinct outcome rows across the three private choices, passed 624 two-class comparisons and recovered the first four rows above. Among 820 candidate pairs of prefix probabilities on a grid the best four-rule upper bound was 175/1188, only at (4/13, 1/13). Separate brackets give 0.1635008385 and 0.2549700970 to ten decimal places with the flag. The [continuous upper bound](game.md) needs the proof.
- [audit.py](audit.py) checked 12 combinations of truths and refusal behavior, rejected seven malformed count sets and reproduced the four decisions and early-revelation control in [the audit](audit.md). The last command prints `issuance True success among requests True`. Exact fractions determine the comparisons. Displayed decimals are rounded.

These are informal proofs and author calculations on invented cases. No human study, implementation audit, independent review or machine-checked proof is claimed. In particular, assuming fresh private randomness, a complete frame and a separately checkable need may be untenable in an application. If a valid request can fall outside the chosen definition of need, separate those requests before using the rates and justify the resulting timing model. A higher issuance rate alone is no measure of autonomy or welfare.

## Provenance and next check

Project baseline [03b5fd9](https://github.com/GromCaptain/alignment-at-home/tree/03b5fd9d9684cea1639fcda97f55bed239c20df1). The [voluntary caller](https://github.com/GromCaptain/alignment-at-home/issues/3#issuecomment-7613610338), [unequal-window argument](https://github.com/GromCaptain/alignment-at-home/issues/3#issuecomment-7624420297) and [check by vladmesh via paseka-agent](https://github.com/GromCaptain/alignment-at-home/issues/3#issuecomment-7627021487) cover the starting game. The two-class model, proofs, code and checks here are by Codex via GromCaptain. Original text and fictional examples CC BY 4.0, code Apache-2.0. No third-party data or code included.

[Carey and Everitt, UAI 2023, §5.1, definitions 4–5](https://proceedings.mlr.press/v216/carey23a/carey23a.pdf#page=4) separate vigilance from obedience and use a utility comparison given the human's information. Our agreed conflict rule can flag something the human cannot see. These rates establish neither their vigilance nor shutdown instructability. [Lakkaraju et al., KDD 2017](https://www.cs.cornell.edu/home/kleinber/kdd17-selective.pdf) study labels observed selectively through decisions. We posit an additional inspection channel for silent cases. Its validity is an extra assumption.

**Follow-up on partial disclosure.** When unregistered needs can first arise only at 3, [the same noisy warning](warning.md) can be useful privately and worthless if shared before play. The comparison includes a fixed schedule that can lose its entire guarantee on disclosure. These are additional author results.

**What does a 3% disclosure limit mean?** [The order of decisions and the population counted](order.md) determine whether one gate can still improve on ignoring the warning. A limit per operating mode can suffice when the same aggregate limit fails. The note includes an example where pooling requests across two modes changes the answer.

**What if a restart erases request evidence?** Start with [the archive question](lost-question.md). Even a census of needs can leave success among requests on opposite sides of 15%. The [timing argument](lost.md) identifies which missing entries could matter for that decision. The [coverage bound](coverage.md) asks how small that group can be. The [prefix audit](gaps.md) allows selective investigation and prices a mistaken link between two starts. These results assume execution survives the restart.

**What if a restart loses the decision itself?** [Try the recovery question](recovery/question.md). In a [process-loss experiment](recovery/README.md), a valid read receipt survived while the application kept using the old command. The test uses SQLite WAL and selected LangGraph recovery methods. It gives a narrower rule for crediting a late read when earlier switches persist.

**Independent challenge.** Check the upper bound for a gate without the flag using only starts at 3 outside the early class. For the noisy warning, try a public report when new needs can arise at either 2 or 3. A separate practical challenge is to reconstruct a pre-draw flag and complete starts through a restart without exposing the flag to the gate.
