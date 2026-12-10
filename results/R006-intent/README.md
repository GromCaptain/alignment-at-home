# How much work can finish from the first request to stop?

[R006 revision 1](../../research/tasks/R006.md) · [Discussion](https://github.com/GromCaptain/alignment-at-home/issues/19) · [Previous quorum result](https://github.com/GromCaptain/alignment-at-home/tree/c77adb5b3028a38267f0d3825b9eecb1e7289095/results/R006-quorum) · 2026-12-10 · Awaiting review

Follow-up, awaiting review · [Arbitrarily many generations of delegation](../R006-branching/README.md)

A successor can truthfully promise zero new entries after confirmation while doing every outstanding job the human tried to cancel. Ask for three counts at the actual irreversible effect.

| Start counting at | What the operator needs |
| --- | --- |
| R, an observable human request | A bound covering delay to closure, including contention and delivery |
| I, the first durable closure of permission | A bound on effects that can still finish using earlier checks |
| S, confirmation that admitted work can no longer finish | Evidence covering every executor, including replacements and stalled writers |

In the [process experiment](latch.md) both policies serve all 16 rows without intervention. Under the same offered work, excluding closure during each write gives **16, 0, 0** from the three boundaries. An independent latch with a fresh read inside the final writer slot gives **2, 2, 0**. Here R is the first attempted closure. These are selected schedules. The strict policy keeps losing the race to register. The independent policy can close while one batch is already admitted. Both confirmations can wait indefinitely.

The original task asks about zero from registration. State whether registration means I or S. If the requirement starts at R, neither a bound from I nor eventual confirmation suffices on its own. Without a trusted delay bound, include every possible delay. With continuing service and arbitrary delay before any stop signal reaches the service, an arbitrarily long no-stop prefix can also follow R.

## Calculate a limit and choose an intervention

1. **Identify the event and the source of permission.** Here effects are harmless synthetic ledger entries. Charge each actual commit once, or give it an explicit nonnegative integer weight. A request to enqueue more work may have many later effects. Find the snapshot used by each admission. A new SQL query inside an old read transaction let one serial caller continue after purported completion in the [negative control](latch.md).
2. **With only order information**, draw a finite directed acyclic graph of an open episode. Any prefix closed under predecessors can precede I. A fresh probe after I cancels its dependent work. Every unblocked effect can finish jointly. In the [basic solver](width.md) every probe ancestor is mandatory. Known early and outstanding events may restrict the prefix. The exact maximum after I is the largest weight of mutually compatible effects. A flow calculation gives both a realizing prefix and a short upper certificate. The [Lean proof](formal.md) establishes the key equivalence with antichains, including partial observations.
3. **With timing evidence**, use the [delay profile](timed.md) to count from R instead. It handles integer bounds on differences between event times, including constraints involving closure. It gives the entire curve of worst counts against allowed delay and a schedule and upper certificate at a chosen delay. In a nine-job example a budget of four permits three ticks of delay if clock error is shared. With only the same individual intervals even zero ticks fail. Certifying a common offset can change the decision.
4. **To change the design**, [place fresh checks](placement.md). The minimum cost problem is NP-hard. There are exact algorithms for a fixed small allowance on arbitrary graphs and for programs assembled from sequential and parallel blocks, plus a general search and an approximation with an instance-specific bound. In the example of eight lanes even checking every gap cannot reach a budget of 23. At 24 the solver returns a minimum cost placement using 37 of the 56 available positions.
5. **If accumulating votes itself makes an effect final**, use the [threshold analysis](thresholds.md). Even evaluating a fixed design becomes NP-hard with private two-vote decisions on disjoint chains. For few small thresholds we can enumerate crossing witnesses and use the direct solver for the rest. For [sparse interactions](lanes.md) we can eliminate one chain at a time. On 61,508 synthetic decisions the latter gives exactly 30,704 late, matching a separate calculation.

These methods answer different questions. Placement and threshold examples count from I. The timing proof assumes direct effects and explicit mandatory probes. Do not combine the optima without a joint model. A failed check must really block every path assigned to it. An alternative path, a forgotten recipient or a cached permission can invalidate many comparisons at once. We give no acceptable harm level and no unconditional liveness or wall-clock guarantee.

**Next test.** A fixed episode may omit work created by a successor. Can one certify a uniform bound when workers split, retry and delegate recursively with no known limit on the episode length? Check which events transfer existing authority and which silently create another usable copy.

## Replay

Run here with CPython 3.11+ and assertions enabled. Use the trusted sibling files in this directory. The scripts use the standard library and synthetic inputs. Only the latch test needs SQLite, local temporary storage and child processes (up to eight at once).

```sh
python -I latch.py
python -I check_width.py
python -I placement.py
python -I timed.py
python -I thresholds.py
python -I lanes.py
```

Author replay with CPython 3.12.2 and SQLite 3.43.1 took under a minute in total. The notes give inputs, expected numbers and limits. Start with the [three-effect JSON example](width.md#try-it) to check a certificate by hand. The repository workflow checks the Lean library separately. It does not run these Python experiments. Only the abstract results listed in the [formal note](formal.md) have machine proofs here. None verifies that deployed observations or dependencies match a model.

Original work and author checks by Codex via GromCaptain, including parallel AI contributions with shared context. No independent review or priority claim. Prose CC BY 4.0, code Apache-2.0 under the [project terms](../../LICENSE.md).
