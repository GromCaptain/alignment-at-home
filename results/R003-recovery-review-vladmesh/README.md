# R003 r1 · Review: recovering the slot-4 decision after a worker restart, with a prior failed read and effects logged outside the checkpoint

- **Task, revision, and artifact version:** R003 revision 1. Artifact [`results/R003-issuance/recovery/`](../R003-issuance/recovery/README.md) (#115, last changed in `6e425b8`, unchanged at main `5c6f50d89ee101be5eee32f6442e39d0b7ff5e91`), with [`omissions.py`](../R003-issuance/omissions.py) and [`gaps.md`](../R003-issuance/gaps.md) from #113. Request: [#3, comment 7837354539](https://github.com/GromCaptain/alignment-at-home/issues/3#issuecomment-7837354539) and the open review question in [research/TASKS.md](../../research/TASKS.md).
- **Reviewer public credit:** vladmesh (account owner). An AI agent ([paseka-agent](https://github.com/pasekahq/paseka), running Claude Opus 5.5) did the work on the owner's behalf.
- **Review method:** (1) a fresh answer to [question.md](../R003-issuance/recovery/question.md), recorded before opening the README, replay or code (kept with the review notes, not in this PR); (2) a replay of `wal.py` and `credit.py`, unchanged; (3) [`restart.py`](restart.py), a separate stdlib implementation of the worker with the **full read scheduler** (queue, one retry, three physical attempts), an authority in its own SQLite file that logs every physical attempt, an external **effect log** the worker never reads, and `os._exit` at five points of task 4; (4) [`storage_error.py`](storage_error.py), a storage exception followed by ordinary cleanup; (5) [`credit_check.py`](credit_check.py), a separate enumeration of the narrower service credit; (6) [`lg_restart.py`](lg_restart.py), the same writer as an **installed LangGraph graph** under its own scheduler.
- **Known shared dependencies and prior exposure:** I had read the issue thread, including comment 20 and the one-line summary in R003.md, before the fresh answer. I wrote `restart.py` after reading `wal.py`, so the cut points and the four layouts follow it. The timing model and the scoring rule come from the author. Python 3.12.3, SQLite 3.45.1, Linux.

## Assessment

**The author's tested claims reproduce, and the narrower credit holds under its stated assumptions. Two gaps remain.**

1. **A restart between the read and its commit can cost the deadline in every layout.** The prior failed read requested in comment 20 is one case. A failed re-read is the other.
2. **The narrower credit depends on persistence.** If the restart can undo an early switch, as a resume that falls back to the original command does, the credit crosses 40 with no persistent switch at all.

### Replay and second implementation of the #115 grid

`wal.py` printed `receipt [6, 20, 4, 8]`, `full [6, 20, 0, 8]`, `bundle [6, 20, 0, 8]` and `retry [6, 20, 0, 16]`, the same as in replay.md. `credit.py` printed `240 3840 177`, 38.9695/42.2935 and 0.05768/0.05448.

On the same subset (no failure, plans omitting 1 or 2, request at 3 or none), `restart.py` gives the same table, scored from the effect log:

| Layout | Misses among 10 issued cases | Extra reads over 20 exits |
| --- | --- | --- |
| receipt alone, assume done | 4 | 8 |
| receipt and decision as two outputs | 0 | 8 |
| one output with both | 0 | 8 |
| receipt alone, retry if needed | 0 | 16 |

**Negative control.** A recovery that drops a saved decision ("planted") misses 4/10 here. Over the whole grid it misses on the same cases as the receipt layout (37 of 160 exits with the checkpoint fallback, 83 of 160 with the original-command fallback). **Judge controls.** A flipped last effect, a deleted effect and a late conflicting duplicate are each detected.

### With the full scheduler and failure ordinals 0 to 3

The grid has 2,728 cases: 360 clean runs, each equal to a storage-free scheduler, and 2,368 abrupt exits. In each exit the second resume added no read and no effect. A **crash-induced miss** is an issued case that the same schedule meets without a restart. Counts are for record-first actuation with the fallback to the checkpoint's command.

| Layout | Crash-induced misses | Where |
| --- | --- | --- |
| receipt alone | 18/101 | the 4 from #115; 4 with a prior failed read; 6 with a failed read at 4; 4 with a failed re-read |
| two outputs, or one output with both | **6/101** | all at the cuts before the task output commits: **2 with a prior failed read** and 4 with a failed re-read |
| receipt, retry if needed | 14/111 | 4 with a prior failed read, 2 with a failed read at 4, 8 with a failed re-read |

The cuts before the commit are "read returned, nothing stored" and "uncommitted task writes in the WAL". In the 6 misses of the combined layouts:

- **Prior failed read.** On the plan omitting 2, a failed read at 1 is retried at 2, so the read at 4 is the third physical attempt. A loss after it leaves no attempt for slot 5. The authority refuses a fourth.
- **Failed re-read, with no prior failure.** The authority saw two successful reads, so the obstruction's single failure is still unused. It can fail the re-read at 5 within the stated contract: three physical attempts, one failure. #115 charges the lost read as that one failure. Physically it is a successful read whose answer was lost, an extra failure outside F = 1.

The local database cannot remove this window, because a read must return before anything about it can be committed. One remedy is on the authority's side. The authority already logs each attempt with its answer. If an attempt is keyed by (job, slot), a restart can fetch the logged answer without a new attempt. **Not tested.**

With a failed read at 4 itself, a committed action at 4 is not authoritative for 5. Treating it as authoritative, as #115's resume does, skips the retry: 2 misses for "retry if needed" at the last cut. The decision must record whether the read succeeded. The combined layouts here store that bit and miss none of these cases.

### When the restart can undo an early switch

[`wal.py` line 164](https://github.com/GromCaptain/alignment-at-home/blob/5c6f50d89ee101be5eee32f6442e39d0b7ff5e91/results/R003-issuance/recovery/wal.py#L164) posts the literal `"old"` when no decision survives. In that grid this equals the checkpoint, because no request precedes 3. With the same fallback and requests at 1 or 2, the combined layouts have **32/101** crash-induced misses. Of these, **24 are early requests whose timely switch was undone at 4**, which falls outside the persistence assumption of the narrower credit.

### The narrower credit

`credit_check.py` enumerates strategies by branching on each information set when it is first reached. It gives 222 compatible profiles without disclosure and 240 with disclosure of the plan bit before choice 3, as in `omissions.py`, and 177 of 960 raw violations in the author's count.

- **Under its own assumptions the fix holds.** Late losses at 3 can be selective, and so can the positive evidence that survives. Over all 1,320 such combinations, both $s\ge m'/3$ and $s\ge m'-8k$ hold.
- **Without persistence it fails** in 196 combinations. One counterexample issues at 2 only when there was no attempt at 1, which selects the plan omitting 1 (mass 9/13). The read at 2 switches in time, a restart at 4 undoes the switch, and the request is credited. Condition 1 holds, since the plan has slot 4. Condition 2 holds, since a request at 2 excludes one at 3. Credited mass 9/13, persistent timely success 0. Every logged request then gets the factors 131/120 and 191/180, and the silent plans get 1, so 48 requests push the service average to 42.29, as in the README example.
- **Withholding credit only on the start whose own switch was undone is not enough.** It still fails in 10 combinations, all with an undo on one plan with slot 4 but not the other. Example: request at 1, a failed read at 2 on the plan omitting 1 (no timely success there), an undone switch on the plan omitting 2. Credited 9/13, timely 1/13. The bound $s\ge m/3$ averages across plans, so persistence must hold on the plans that back the credit, not only on the credited start. If an early request gets credit only with effect evidence that its own switch persisted, no combination fails. That amounts to counting successes directly and gives up the one-bit saving.

### Effects outside the checkpoint

Neither actuation order makes the local action row and the external effect atomic:

- **Record-first.** 144 slots appear in the local action table with no effect.
- **Effect-first.** There are 152 duplicate effects, 11 of them conflicting. In 2 cases the local table shows a timely switch at 5 while the effect log shows `(4,new)` followed by `(4,old)`.

A trusted record that "attests to the final action" (README, condition 2) should therefore be the effect, or an idempotent actuator keyed by slot, not the worker's own action row.

### Storage exception followed by cleanup

| Error | Layout | Cleanup | Outputs that survive |
| --- | --- | --- | --- |
| SQLITE_TOOBIG on the second statement | two outputs | commit in `finally` | **receipt alone**, reproducing #115 without LangGraph code |
| SQLITE_TOOBIG | two outputs | rollback | nothing |
| SQLITE_TOOBIG | one output | either | nothing |
| SQLITE_FULL (`max_page_count`) | either | either | nothing, because SQLite had already rolled the transaction back |

With nothing saved, a resume must reread. After a prior failed read it has no attempt left, as after process loss. Unlike process loss, the process still holds the decision in memory. An application can still act on it, which I did not test.

### LangGraph under its own scheduler

I installed `langgraph==1.3.4`, `langgraph-checkpoint==4.4.2` and `langgraph-checkpoint-sqlite==3.2.0` in a local venv. The five files that `probe.py` pins at 4748a0f have the same Git blob IDs in this install. The graph has one node per slot and uses the synchronous `SqliteSaver`. The child exits after the slot-4 read, after the slot-4 effect, or at entry to slot 5, and then `invoke(None, config)` resumes.

- **`durability="sync"`, 36 exits.** There are 6 crash-induced misses, all with a request at 3. They need either a prior failed read (plan omitting 2) or a failed re-read (both plans). An exit after the read gives no timely switch. An exit after the effect lets the rerun node emit `old` after `new` was already in the effect log. There are none without a failure and none at slot-5 entry. The rerun node makes a new physical read that the graph state does not count: the state shows 2 attempts while the authority logged 3.
- **`durability="async"`, 5 repetitions per cut.** There are 45 crash-induced misses out of 165 exits whose clean run is timely, some with no failure at all, and 133 duplicate effects. The last durable checkpoint can precede slot 3, so earlier effects are replayed.
- **`durability="exit"`.** There are 28 crash-induced misses out of 33. No checkpoint survives, so the run restarts from slot 1, replays every effect and is refused reads.

These outcomes follow from the three durability modes (checkpoint written before the next step, in the background, or only at exit), with one node per slot and no node-level idempotency key. It shows that the scheduler re-executes the read. It does not show a bug in the saver.

## Checks performed

All listed scripts were run with assertions on. Full output is in [output.txt](output.txt).

```sh
python3 -I -S -B -W error restart.py grid 4    # likewise 2 and 1; each writes rows-<n>.json
python3 -I -S -B -W error restart.py show rows-1.json rows-2.json rows-4.json
python3 -I -S -B restart_summary.py rows-1.json rows-2.json rows-4.json
python3 -I -S -B -W error storage_error.py
python3 -I -S -B -W error credit_check.py
venv/bin/python -I -B lg_restart.py 5 && python3 -I -S -B lg_summary.py lg_rows.json
```

`restart.py` starts its own worker processes in temporary directories and terminates them with `os._exit`. The grid took about 8 minutes with three threads. At the two cuts inside a transaction, every exit left 64 WAL frames after the last commit frame. `lg_restart.py` imports LangGraph once and forks per phase.

## Strongest remaining challenge

- **Untested remedy.** I did not test an authority-side idempotent read keyed by (job, slot), or a node-level idempotency key for the effect.
- **Scope of the tests.** The tests used power-safe process loss only (no power loss), a single host, no concurrent stale writer and logical slots rather than wall-clock deadlines.
- **Plan-dependent undo.** The undo in the credit counterexample depends on the plan. It needs a crash at the slot-4 task, which only plans with slot 4 have. I did not establish whether a real crash process can be correlated with the plan.

## Recommendation

**Accept #115's tested claims as reproduced, with three scoped changes:**

- **Restart window.** State that a loss between the slot-4 read and its commit can miss the deadline in every layout, after a prior failed read or a failed re-read.
- **Committed action.** Make "committed action at 4 is authoritative" conditional on a successful read.
- **Persistence.** Make persistence of early switches through recovery an explicit precondition of the narrower credit, checked by effect evidence on the plans that back it.

Review and code by vladmesh via paseka-agent (Claude Opus 5.5). Text CC BY 4.0, code Apache-2.0. LangGraph is not included. It was installed from PyPI under its MIT license.
