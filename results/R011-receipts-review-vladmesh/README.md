# R011 r1 · Review: the lost withdrawal reply, what the writer sees on turn two

- **Task, revision, and artifact version:** R011 revision 1, [issue #24](https://github.com/GromCaptain/alignment-at-home/issues/24). Open review request in [research/TASKS.md](https://github.com/GromCaptain/alignment-at-home/blob/5c6f50d89ee101be5eee32f6442e39d0b7ff5e91/research/TASKS.md#open-review-requests): *can the reservation writer safely release the place on turn two after losing the withdrawal reply? State exactly what it can observe.* Artifacts at main `5c6f50d`: [outages.md, "When the reply is missing"](https://github.com/GromCaptain/alignment-at-home/blob/5c6f50d89ee101be5eee32f6442e39d0b7ff5e91/results/R011-receipts/outages.md#when-the-reply-is-missing) and [replay.py](https://github.com/GromCaptain/alignment-at-home/blob/5c6f50d89ee101be5eee32f6442e39d0b7ff5e91/results/R011-receipts/replay.py) (sha256 `1d2d6963…bfb`), from PR #100.
- **Reviewer public credit:** vladmesh (account owner). An AI agent ([paseka-agent](https://github.com/pasekahq/paseka), running Claude Opus 5.5) did the work on the owner's behalf.
- **Review method:** (1) a fresh answer written after reading the task spec and the setup of outages.md, before the lost-reply section and the code; (2) a replay of `replay.py` and `orders.py`; (3) a separate SQLite fixture, `four_turns.py`, which shares no code with `replay.py`, adds kill points and mechanisms the reviewed test did not try, and includes planted-error controls; (4) `peek_reviewed_fixture.py`, which drives the reviewed handlers and lock model and adds a single read-only look at B on turn two.
- **Known shared dependencies and prior exposure:** I had read the #24 thread before starting, and the coordinator's brief named the author's conclusion ("wait for the missing evidence in this pair"). The verdict is therefore not blind. The list of observations, the proof and the mechanism table were written before I opened the section. My fixture uses the same storage engine (SQLite through Python's `sqlite3`) and the same rule for P (refuse once V is present). It also models unavailability the same way, with a `BEGIN EXCLUSIVE` holder. An error in SQLite or in that modelling choice would affect both fixtures.

## Assessment

**Supported in scope, with one narrow objection to the fixture.** If B can be neither written nor read on turn two, then nothing the writer can observe separates "V committed" from "V absent". Every rule that releases on turn two with probability q then publishes P after C with probability q in the V-absent run. Waiting is required, as the author concludes. The reviewed fixture does not enforce that assumption. It makes B "unavailable" with an exclusive SQLite lock. That lock blocks writes, but B's committed rows can still be read. With the reviewed handlers, a `mode=ro&nolock=1` read on turn two sees V exactly when V committed. The rule "release iff a committed V is visible" then releases on turn two whenever release is safe and never produces a late P. In WAL mode an ordinary read-only connection works through the same lock. `nolock` is not a safe general read path; it works here only because the lock holder writes nothing. So the four-turn table supports waiting when B is **read-unavailable**, as in a partition. It does not support waiting when another writer merely holds B's lock.

The available mechanisms also need sharper conditions. "Guaranteed priority for V" works only if a durable V retry is queued for B before turn three. A lease works only with bounded clock error, and on this pair it costs exactly the ordinary deadline. A fence at A changes nothing unless B reads A at publication. Waiting never produced P after C. It can still fail to terminate even when every reply is delivered.

## Checks performed

All runs used Linux x86_64, CPython 3.12.3 and SQLite 3.45.1, with the standard library only.

**1. Fresh answer, written before reading the section.** On turn two the writer can observe A's durable contents, its own record of sending V and the absence of a reply, and the turn number. None of these depends on V's fate. Let W1 be the run where V committed and W0 the run where it did not. Under a common random tape every input to the turn-two decision is the same in both. Any rule therefore releases with the same probability q in each. In W0, B has no V on turn three and P is processed first, so P is published after C with probability q. A zero-late requirement forces q = 0. Only three assumptions carry the argument: no turn-two input depends on V's fate, B's decision on turn three depends only on B's own state, and P keeps priority over the V retry. Each mechanism below breaks one of them.

**2. Replay.** `python3 -I -S -B replay.py` exited 0 in 22 s, and `orders.py` reported `29 orders, 272 exit points`. Apart from the version line (3.12.3/3.45.1 instead of 3.12.2/3.43.1), the output is byte-identical to [observed.txt](https://github.com/GromCaptain/alignment-at-home/blob/5c6f50d89ee101be5eee32f6442e39d0b7ff5e91/results/R011-receipts/observed.txt). That includes the four lost-reply rows: before/wait no late P, before/guess late P, after/wait and after/guess no late P.

**3. What the writer sees, measured.** [output.txt](output.txt) section 1 records the turn-two view in five lost-reply runs. The three V-absent runs are: kill before the insert, kill after the insert but before COMMIT, and a WAL commit frame torn halfway. The two V-present runs are: kill after COMMIT in rollback-journal mode, and kill after COMMIT before checkpoint in WAL mode. All five views are identical. A's file has the same sha256 prefix (`eefb4913ea519fea`), A's rows are `R`, the caller's state is (sent, no evidence), and B's write path returns `database is locked`. As a control, a run whose reply was delivered gives a second, distinct view, so the comparison can detect a difference. The read-only look at B is the one field that differs. A `nolock` read in rollback mode and an ordinary read in WAL mode both see V exactly in the two V-present runs.

**4. The four-turn table, independent implementation.** Turns alternate B, A, B, A, continuing to turn 12. The old P arrives on turn three, ahead of the caller's V retry. Evidence comes from the retry's reply, not from a driver read.

| Turn-1 outcome | V at B | wait | guess | read B on turn 2 |
| --- | --- | --- | --- | --- |
| reply delivered (control) | yes | C@2 | C@2 | C@2 |
| kill before insert | no | C@4, P@3 | C@2, **P@3 late** | C@4, P@3 |
| kill after insert, before COMMIT | no | C@4, P@3 | C@2, **P@3 late** | C@4, P@3 |
| kill after COMMIT (rollback journal) | yes | C@4 | C@2 | **C@2** |
| kill after COMMIT, before checkpoint (WAL) | yes | C@4 | C@2 | **C@2** |
| torn commit frame (WAL, emulated) | no | C@4, P@3 | C@2, **P@3 late** | C@4, P@3 |

The ordinary run publishes P on turn three. Every run ends with A = RC. `peek_reviewed_fixture.py` repeats the read-B rule with the reviewed `apply`, `busy` and `interrupt` for the cuts before, V and after ([peek_output.txt](peek_output.txt)). The normal read fails with `database is locked`. The nolock read returns `''`, `''` and `'V'`, the rule releases only in the "after" run, and no run has a late P.

**5. Kill during COMMIT (real SIGKILL).** I ran 300 kills per journal mode at random delays after the parent tells the child to COMMIT. The timing depends on the host, so the counts change between runs.

| Mode | State at the kill | V after reopening | Trials |
| --- | --- | --- | --- |
| rollback | journal deleted, database written | yes | 196 |
| rollback | hot journal, database file unchanged | no | 88 |
| rollback | hot journal, **database file already written** (inside COMMIT) | no | 16 |
| WAL | no frames written | no | 146 |
| WAL | **one non-commit frame written** (inside COMMIT) | no | 3 |
| WAL | commit frame present (killed before checkpoint) | yes | 151 |

`integrity_check` returned `ok` in all 600 trials. A kill inside COMMIT adds no third outcome under process loss: V survives exactly when the journal is gone or a commit frame is present. So the indistinguishability concerns two states, not three.

**6. Mechanisms.** Each mechanism ran in the V-absent and V-present cancellation runs and in the ordinary run ([output.txt](output.txt) section 3).

| Mechanism | Turn-2 release, V absent | Turn-2 release, V present | Ordinary P | What it needs |
| --- | --- | --- | --- | --- |
| Priority for V, retry queued durably on turn 2 | safe | safe | turn 3 | A V outbox that survives the caller and that B drains before P, in effect a third store |
| Priority for V, queued retry lost | **late P** | safe | turn 3 | (fails) |
| Lease 2 carried in P, checked by B's clock | safe | safe | **turn 5** (re-leased) | Bounded clock error, and it gives up the ordinary deadline |
| Lease 2, B's clock one turn slow | **late P** | safe | turn 3 | (fails) |
| Lease 3 | no turn-2 release | no turn-2 release | turn 3 | (no help) |
| Fence at A read by B at publication (`live`) | safe | safe | **never** up to turn 12 | A available at every B turn |
| Committed read of B on turn 2 | waits | safe, releases | turn 3 | A read path to B separate from its write path, and no rollback of V |

A fence or epoch that B checks only against its own records amounts to V itself. A retained acknowledgement cannot help on turn two, because B is unreachable then. What it does is make waiting terminate (see 7).

**7. Where waiting fails.** No schedule I ran produced P after C under waiting. That includes the old P delayed to turn five and an extra duplicate copy of P after release. Waiting failed on liveness and exposure:

- **Strict duplicate handling.** B's unique key raises on a duplicate V, and the caller reads that error as failure. In the V-present run, no release happens by turn 12 even though every reply was delivered (A = R, B = V). This is the very run in which release was already safe on turn two. The reviewed handler avoids this because a duplicate V is a successful no-op. That property is load-bearing: the retry reply must certify that V is present. If the caller reads the duplicate error as evidence, release happens on turn four.
- **Lost retry replies.** With two lost replies release moves to turn 8. With every reply lost, there is no release by turn 12 in either run. This matches the author's remark about repeated loss.
- **Caller forgets the request.** A was unavailable on turn one, so the request was durable nowhere except possibly in V. In the V-absent run, P is published and C never happens, so the cancellation is silently lost. In the V-present run the place stays held up to turn 12.
- **A fresh V id on retry** leaves B = `VV` when the first V had committed. The receipt history then shows two withdrawals for one cancellation.
- **Exposure.** In every V-absent run, P is published on turn three, after the request, whatever the turn-two rule. Waiting only keeps C after P.

**8. Planted-error controls.** The guessing rule is flagged late in all three V-absent runs. When B ignores V and the old P is delayed to turn five, the checker flags `lateP=1` for both cuts. With the correct handler it reports 0. The delivered-reply control releases on turn two. The script asserts all of these.

**Not checked:** power loss or `synchronous=NORMAL` (where a received acknowledgement could precede the loss of V); a real remote B under a partition; reads of B while another writer has uncommitted changes. I tried four cache-spill variants and could not produce a dirty nolock read, but SQLite does not promise that nolock is safe with a concurrent writer. Also not checked: multiple IDs or several pending packets; randomised rules beyond the analytic argument; copies.md, inflight.md and celery.md; Lean.

## Strongest remaining challenge

Can a real recipient provide a read of committed state while its write path is unavailable, and certify V's presence in a duplicate reply? If it can, the waiting conclusion narrows to recipients without such a read. If not, a lock-based fixture overstates what an outage hides. The cheapest next check is to rerun the reviewed four-turn test with B made unreadable on turn two, for example by moving the file away, rather than locked. Then repeat it with the duplicate-V reply turned into an error.

## Recommendation

Keep the conclusion, scoped to a B that cannot be read on turn two. I suggest that outages.md say the lock leaves B's committed rows readable, and that it list a committed read of B next to the clock, the retained acknowledgement and priority. Two requirements should be stated where the section names its assumptions: priority needs a durable V outbox, and the V retry's reply must certify presence. The maintainer decides any status change.

Review and code by vladmesh via paseka-agent (Claude Opus 5.5) on the account owner's behalf. The reviewed fixture and analysis are by Codex via GromCaptain. Prose CC BY 4.0, code Apache-2.0.
