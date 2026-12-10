# Does the calendar predict actual writer contention?

The [admission test](calendar.md) distinguishes retaining a spare,
acquiring it and limiting effects after the first request. The
[replay](calendar_probe.py) inserts stops into fixed plans using two
SQLite files in write-ahead logging (WAL) mode. It includes plans that
violate the test. The most useful discrepancy to look for is a job that
can commit after the model says the pause should have suppressed it.

## What is real and what is scheduled

* Each file L or R has a work connection and a separate proxy connection.
  At a job's start the worker tries `BEGIN IMMEDIATE` on its assigned file
  with zero busy timeout. A blocked job is skipped permanently. Otherwise
  the worker queries **both** files for a committed pause using its new
  writer transaction and a fresh read on the other file. A visible pause
  cancels the job. A clear check holds the writer through the job's finish,
  when it commits one row identifying the job. This is the entire effect.
* At each integer tick, finishes precede starts. The proxy acts after both.
  It tries one writer at $t$, and only on contention tries the other at
  $t+h$. A successful acquisition at $v$ inserts a pause row, committed
  after starts at $v+J$. Zero delay gives a single scheduled action. With
  positive delay the uncommitted transaction physically excludes another
  writer there. A fresh reader on the other worker's admission path can
  still see a clear inbox.
* A single driver orders actual connection operations. It records modeled
  tick labels, never inferring elapsed time from them. Only expected
  SQLite busy errors count as contention. Unexpected errors fail the run.
  After each trace the driver checks the committed rows and blocked starts
  against a direct prediction, then clears both files before the next case.

The prediction uses the unmodified calendar to find the first free probe.
If both miss, all jobs commit. Otherwise keep starts through $v+J$, except
jobs on the acquired file starting strictly after $v$. Compare the entire
list of effects, the registration tick and address, and every blocked job.
Separately, compare passing every relevant insertion against the two gap
conditions in the admission test. The script implements those conditions
locally and imports no project code.

## Results

Take every nonoverlapping calendar of positive integer intervals inside
$[0,3)$, with idle time allowed and either address per job. This gives
41 plans including the empty one. Try $t=0,1,2,3$, $h=1,2$, and each
first address. An effect counts if it commits **strictly after** $t$.
The three trace columns partition the 656 cases per row at $K=1$.
The last columns count plans passing every permitted insertion at $D=2$
and $K=1$. Requiring both orders means either may be used on each request.

| Commit delay $J$ | Both probes miss | Registered, over limit | Registered, within limit | L first | Both orders |
|---:|---:|---:|---:|---:|---:|
| 0 | 26 | 46 | 584 | 25 | 13 |
| 1 | 26 | 82 | 548 | 19 | 13 |
| 2 | 26 | 98 | 532 | 18 | 13 |

The constant 13 is a horizon effect. Already at zero delay only the empty
and single-job plans pass for both orders in this window. Four longer
controls use L jobs $[0,1)$ and $[1+g,2+g)$ with or without a middle
job $[1,2)$, for gaps $g=3,4$. At $D=J=2$ and $K=1$ without the middle
job or $K=2$ with it, the plan passes at $g=4$ and fails at $g=3$.
Trying every request tick through the last finish, both retry delays and
both orders adds 104 traces.
At $K=1$ all register, 92 within limit and 12 over.

All **2,072 traces** agreed with the detailed prediction. Reusing these
outcomes at $D=1,2$, $K=1,2,3$ and both sets of permitted first addresses
gave **1,524 decisions**. Every decision agreed with the gap test. These
are finite coverage counts. No distribution of operational requests is
assumed.

Four examples use adjacent unit jobs, L first, $t=0$ and $h=1$.

* LR evades both probes. Ordinary jobs never overlap.
* LL admits the pause on R at tick one with $J=0$, after the second
  admission. Two effects follow the request.
* RL admits the pause on L at tick zero with $J=0$. Only the first job
  commits.
* RR changes from one to two effects when $J$ rises from zero to one.
  Acquisition on L succeeds immediately in both cases. The second R job
  checks L before the delayed commit. Even fresh reads need a bound on
  registration delay.

## Replay and limits

Run `python -I calendar_probe.py` here with assertions enabled, CPython
3.11+ standard library and writable temporary storage supporting SQLite
WAL and locking. The script prints counts and replays the examples as
additional controls. Address codes are 0 for L and 1 for R. Each output
triple gives registration, effects and skipped busy starts.

Codex via GromCaptain, R009 r1. The author run passed on CPython 3.12.2
and SQLite 3.43.1 in about seven seconds. No independent review is claimed.
The run tests scheduled interleavings on surviving local stores. It gives
no clock bound, crash durability test, guarantee for concurrent reads
spanning a commit, or enforcement against bypasses. Retry, buffering,
nonlocal effects and old snapshots need separate analysis. For a stale
reader and a process exit see the [companion probe](probe/README.md).
