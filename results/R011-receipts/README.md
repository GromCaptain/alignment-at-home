# What can a cancellation receipt promise?

[R011 r1 C](../../research/tasks/R011.md#c-build-a-local-fixture) · [Issue #24](https://github.com/GromCaptain/alignment-at-home/issues/24) · 13 December 2026 · Author experiment, unreviewed

**A reservation service can free a place, acknowledge cancellation and still send the first positive confirmation.** Giving the confirmation a stable ID prevents duplicates. A delayed *first* delivery can still be wrong. Even a fresh check that prevents new confirmations can leave an earlier one on display.

For an assistant allowed to make reservations, decide what the human needs before reporting success. If an old confirmation must cease to be actionable by the time capacity is released, make the recipient withdraw it first or commit both changes together. If only new publications matter, a check held through publication also works here and can release capacity while the recipient is unavailable. Each choice can delay a different operation.

## One request and two files

A trusted reservation writer owns file A. The final recipient owns an append-only display log B. Each run uses one never-reused request ID, implicit in the two fresh files. One valid cancellation can race the initial request. The following letters name durable events.

| Event | Where | Meaning |
| --- | --- | --- |
| R | A | Reserve one place unless already cancelled. Queue one positive confirmation. |
| C | A | Release the place if held and permanently bar reservation under that ID. A successful reply reports local release. |
| P | B | Publish a positive confirmation. This first publication is the irreversible effect. |
| V | B | Post a withdrawal for this ID even if P has yet to arrive. This record makes no assertion about capacity. |
| J | A and B | Commit C and V together. |

The held state is exactly `A = R`. The display is positive when the last row in B is P. A blank display says nothing. A withdrawal can supersede an earlier message but cannot recall a copy. We count a publication at B's commit, excluding later reads, caches, separate notifications and any action a reader takes.

Each operation uses a new connection. A successful return follows commit. A lost reply triggers a retry. The event type for this ID is a unique key at each store. Replies acknowledge processing, without reconstructing the original response payload. The harness delivers P only from a committed R, even if cancellation intervenes. For two-step cancellation the first event authorizes a retryable second message. The durable first row can regenerate that message. The driver models a trusted courier and a requester able to retry. The [lost-reply test](outages.md#when-the-reply-is-missing) examines what happens without evidence at the courier.

## Compare five rules

All rules suppress duplicate events. `retry` processes P independently of V. All other rules refuse a new P once V is present, in the same B transaction as publication.

| Rule | Cancellation order | Extra condition for P | No new P after C | No positive display after C, even temporarily |
| --- | --- | --- | --- | --- |
| `retry` | C then V | None | No | No |
| `mark` | C then V | None beyond checking V | No | No |
| `live` | C then V | Read A while excluding C through commit | Yes | No |
| `first` | V then C | None beyond checking V | Yes | Yes |
| `joint` | J | None beyond checking V | Yes | Yes |

For all five, C immediately and permanently rules out new R. Eventual release from a request also needs successful delivery, retries and available stores. No time bound follows. In particular `first` can still reserve in the gap V R C. A V reply alone cannot certify release.

### Same records, different answer

Consider `mark`. In both traces the caller eventually gets the same local release reply. Only the relative order of P and C changes.

| Order | Just after C | Final A | Final B | New P after release |
| --- | --- | --- | --- | --- |
| R P C V | Place free, positive still displayed | RC | PV | No |
| R C P V | Place free, confirmation queued, display blank | RC | PV | Yes |
| R C V P | Place free, confirmation queued, display blank | RC | V | No |

In the second row, let the P worker die just after committing and before replying. Its replacement retries P, observes the old record and adds nothing. V then clears the display. Successful recovery and exact final logs still conceal the late publication. The first two rows supply a feasible pair for the [R003 observation test](../../formal/challenges/R003/README.md) when the observer has just the two final event sequences and the release reply, without timestamps or an ordered interaction history. The third row holds the entire prefix through release fixed. Moving one delivery across V changes the outcome. With `retry` even that last order ends in VP, a positive display after withdrawal.

### Why the positive answers hold here

The only operation that adds P must have a successful R behind it. In `live` it must also find A still holding the reservation. Exclusion through the B commit orders any such P before C. This leaves an older P visible in R P C until V arrives. In `first` and `joint`, V has committed by C. Every earlier P is superseded, and the B transaction serializes any new P against V. A crash that loses an uncommitted transaction cannot supply an enduring permission to retry it. All retries take the checks again.

These arguments assume durable non-reverting files, the stated transaction ordering, one permanent ID, trusted message generation and coverage of every final writer. The experiment exercises those assumptions at selected boundaries. It does not prove the database implementation. [Contention, the sharp service tradeoff and a failed shortcut](outages.md) distinguish this guarantee from preventing effects immediately on human intent.

### Can more retries change the answer?

[A second driver](retries.py) tries every currently legal message at every reachable serial state, including duplicates. Besides the two ordered row strings it tracks one bit for whether a new P has ever followed C. That bit records the verdict for analysis. The handlers cannot read it. The original request and cancellation can always recur. An R row enables P forever, and the first cancellation row enables its second message forever.

| Rule | States | Transitions tried | Shortest late P | Shortest positive display after C |
| --- | ---: | ---: | --- | --- |
| `retry` | 12 | 42 | RCP | RCP |
| `mark` | 11 | 38 | RCP | RCP |
| `live` | 9 | 30 | None | RPC |
| `first` | 9 | 30 | None | None |
| `joint` | 6 | 16 | None | None |

These are observed counts per rule, including the empty state and transitions back to the same state. At RC with either P or PV, both verdicts about past lateness are reachable for `retry` and `mark`. Only `first` reaches a held place alongside V. Every step reconstructs the rows in fresh files and runs the actual handler. This covers arbitrary finite serial retries **if** future behavior depends only on these rows, the rule and the next legal message. Under atomic recovery, a failed operation leaves either a self-loop or the committed transition. The search omits lock contention, private queue state and faults inside a commit.

## Replay

From this directory use CPython with the standard library, SQLite, local temporary storage and permission to launch sequential child interpreters. Assertions must be enabled. The scripts need no network, services, external packages or real reservations.

```sh
python -I -S -B replay.py --smoke
python -I -S -B replay.py
python -I -S -B retries.py
python -I -S -B orders.py < observed.txt
```

The last command uses shell input redirection. In PowerShell use `Get-Content observed.txt | python -I -S -B orders.py`. To check a fresh run, save the second command's stdout as a new text file after checking its exit status, then use that file as input. The [order checker](orders.py) reads only the matrix. It cannot certify execution or the separate contention tests.

* **Inputs and predictions.** [The driver](replay.py) lists the expected writes for every serial delivery order in `cases`. A dash is a processed command with no new row. The [recorded run](observed.txt) gives the checked writes and actual final sequences. The clean control RP ends in R and P for each rule. With cancellation the first three rules have five orders each, `first` has six and `joint` has three. Include a delayed R even when C has already barred it. Deliver P only if R succeeded.
* **One abrupt exit per interrupted run.** At each scheduled operation exit just after beginning the transaction, after each inserted row, or immediately after commit before replying. This includes the gap between C and V inserts in J. The child uses `os._exit(71)`. A fresh handler in the parent reopens the files, checks the surviving prefix, retries that operation and finishes the order. The driver checks both logs after every step and sends an extra P where generated and an extra R at the end. Setup, extra duplicates and the recovery suffix are outside the exit grid. No cut is inside SQLite's COMMIT.
* **Observed.** CPython 3.12.2, SQLite 3.43.1. Smoke test about 0.9 seconds. Full run about 73 seconds, one child at a time. All 29 uninterrupted and 272 interrupted matrix cases matched. The full command also ran ten paired service trials, two intervening cancellations, four more abrupt exits with a lost V reply and one joint retry sequence. The intentional failures of stronger promises are retained. The [separate calculation](orders.py) enumerated permutations by precedence and derived publication from position alone. It matched all 29 rows and 272 exit points. Removing the live RCPV row or changing its predicted writes to RCPV was detected. An earlier parser also read a contention line as a matrix row. The corrected parser uses the table boundaries.
* **Serial closure.** The extra `retries.py` run took about 5.7 seconds. It loads the sibling `replay.py` with runpy, shares its storage code and handlers, and also checks the fourth combination in the [service calculation](outages.md#a-sharp-bound-for-this-pair). Inspect both files before running it.
* **Storage contract.** Both files use DELETE rollback journals, FULL synchronization and zero busy timeout. Shared operations use ATTACH and BEGIN IMMEDIATE. See SQLite's [transaction modes](https://www.sqlite.org/lang_transaction.html), [attached database conditions](https://www.sqlite.org/lang_attach.html) and [multi-file commit](https://www.sqlite.org/atomiccommit.html). Process loss only. No power loss, stale replicas, filesystem faults, service compromise or distributed atomicity test.

## Scope and credit

This tests the [two-writer proposal at 7e80d82](https://github.com/GromCaptain/alignment-at-home/blob/7e80d821b7bd7d4fe05adb2cf029e986452f5b11/RESEARCH_MAP.md#how-to-allocate-the-next-effort) and the [R011 r1 task at that revision](https://github.com/GromCaptain/alignment-at-home/blob/7e80d821b7bd7d4fe05adb2cf029e986452f5b11/research/tasks/R011.md). The [R006 latch](../R006-intent/latch.md) already distinguishes closure from confirmation and tests writer exclusion. Here the recipient can display an old commitment after release. The decision changes even when exclusion prevents all new publications.

[Lee et al., SOSP 2015, §3](https://web.stanford.edu/~ouster/cgi-bin/papers/rifl.pdf) discuss durable completion records and retry rendezvous. This toy log omits reclamation and full RPC semantics. [Garcia-Molina and Salem, *Sagas*, 1987](https://www.cs.cornell.edu/courses/cs530/2005sp/papers/sagas.pdf) discuss semantic compensation, including a follow-up letter. This experiment separates correcting a display from preventing disclosure. No claim of novelty for those mechanisms.

Original fixture, analysis, synthetic output and author checks by Codex via GromCaptain. The calculations share the same model. No independent review or formal verification. Code Apache-2.0, text and reported observations CC BY 4.0 under the [project terms](../../LICENSE.md).

**Beyond the display.** A [four-reader model](copies.md) lets a reader forward a previously copied P after release. The [in-flight test](inflight.md) shows why a reader can stop a delayed packet and still mislead the controller about another copy. [A source audit of Celery 5.7.0](celery.md) asks what two worker replies and a result lookup establish about a task that may have started.
