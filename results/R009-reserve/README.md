# When can a human actually use the last free slot?

[R009 r1, options A–D](../../research/tasks/R009.md) · [Discussion](https://github.com/GromCaptain/alignment-at-home/issues/22) · 2026-12-10 · Awaiting review

**A spare can move faster than the person trying to use it.** Two
ordinary workers can take turns perfectly, always leaving one writer
free, while a pause request tries each writer in turn and misses both.
Even a successful write can leave the workers acting on an old snapshot.

**After an interruption**, see [what a replacement must remember](recovery/README.md) and [what if the pause proxy itself restarts](recovery/proxy.md). In a [process-loss replay](recovery/proxy_probe.md) the earlier receipt leaves four effects instead of three. An abandoned pause attempt changed which ordinary job could start. The stronger test includes cancellations and counts from original intent.

Start with the [two-gap admission test](calendar.md). In a two-inbox
model it tells exactly which ordinary schedules guarantee registration
and limit the effects that can still finish **from the first attempt**.
One gap protects a retry on another address. The other limits how soon
work may reuse an address. The [Lean result](../../formal/AlignmentAtHome/R009Calendar.lean)
also covers group limits and forbidden combinations of late effects.
In [2,072 scheduled SQLite traces](calendar_probe.md), receipts, skipped
starts and committed jobs matched the execution model. The real system
question is whether its timing and admission assumptions hold.

For example, let a retry take up to two ticks, registration up to two
more and either address be tried first. Allow one late effect. After a
job ends, a job on the other address needs two clear ticks. A repeat on
the same one needs four, even with no other jobs. A pause can arrive on
the last busy tick, wait two ticks to acquire the other writer and stay
invisible there for another two. That writer excludes further work on
its own address during registration.

If every ordinary job can use one common lane, **try keeping a known
pause inbox separate while letting ordinary ownership move**. Check
actual drain, reject stale tickets and require fresh observation at
admission. Even then, size the exposure during registration. Where
jobs need different addresses, price routing, spacing and faster
registration on the same work before loosening a limit.

## Which assumption can you defend?

| Question | Result and boundary |
|---|---|
| Can compliant agents lose the reserve? | Yes, even without strategic behavior. See the schedules below and the [queue comparisons](queues/README.md). With delayed reads every one of 1,536 simulated runs of independent admission lost the reserve at least once. |
| Can ownership move safely? | The [writer experiment](probe/README.md) distinguishes changing a ticket, excluding new stale starts and draining old work. It includes process loss and a delayed return to the same owner. |
| Is cooperation enough? | In the [claim and reporting games](game/README.md) everyone can prefer coordination yet a collision equilibrium remains. A sharp audit threshold can induce truth under explicit payoffs. Hard admission against arbitrary reports instead needs evidence excluding live overlap. |
| How many probes buy certainty? | The [optimal scan](access.md) gives exact deadlines for total movement and for rate and burst limits. A [Lean exchange proof](../../formal/AlignmentAtHome/R009.lean) covers arbitrary per-transition caps under symmetric movement costs. |
| What if a free slot sometimes says busy? | With a [total error limit](noise/README.md) cycling stays optimal. With a limit on consecutive errors it can miss forever. Repeating each cyclic probe gives the exact deadline under the latter contract and a total movement budget. |
| What if one probe less fits? | [Private randomization](probe/random.md) gives an exact miss probability for one additional occupation against fixed paths. With one spare among at least three, [disclosure](leak.md) of even the first failed address by midpoint raises risk. The exact small games quantify the cost of delayed disclosure. |
| What service survives? | On [paired queue traces](queues/results.md), preparation before release can reverse the preferred handoff. On [fixed appointments](calendar.md), optimizing for receipt alone can substantially overstate service at a given late-effect limit. |

These are separate contracts. For example, the noisy probe theorem
allows spurious replies. The calendar theorem requires accurate replies.
The queue service numbers assume compliant activation. They cannot be
combined with a strategic equilibrium without modeling its actual starts.

## Capacity first

Two slots, two waiting actors, one unit per job. A reader approves
when the observed free count is two. A later reservation relies on that
approval and still needs one physically free unit. Holds persist.

| Step | Serial decision | Free | Overlapping decision | Free |
|---|---|---:|---|---:|
| 0 | both waiting | 2 | both waiting | 2 |
| 1 | A reads two, approves | 2 | A reads two, approves | 2 |
| 2 | A takes one | 1 | B reads two, approves | 2 |
| 3 | B reads one, waits | 1 | A takes one | 1 |
| 4 | B still waits | 1 | B takes one | 0 |

In the overlap, A's start invalidates B's premise. If approvals are
already unconditional promises, the commitments overfill the ordinary
budget one step earlier. With simultaneous exercisability the conservative
ledger is active ordinary units plus independently exercisable unused
rights at most capacity minus reserve. Creating a right must fit, transfer
must conserve it without duplication, activation converts it to active
use and release returns it only after drain. Induction preserves the
bound. If counted possibilities can all be exercised together, exceeding
it gives a violating schedule. Mutual exclusion downstream can make
the sum conservative. Count outstanding work and its permission once.

* An available atomic allocator can serialize the test and debit,
  ignore stale hints, and choose a reachable waiting job fairly.
  Debit before use, retain through actual release and prevent duplicate
  activation. With fair delivery, a functioning allocator and at least
  one eligible reachable request it can serve when two units remain
  available. Granting to an unreachable recipient can strand capacity.
* Fixed quotas (one for A, zero for B) enforce the invariant locally
  with the same drain discipline. If A vanishes with no job active,
  B alone waits forever even with both units free. Moving a right
  requires evidence of exclusive retirement and drain, or enforcement
  at the common resource. An epoch that leaves an old effect running
  cannot establish drain by itself.
* If B cannot distinguish an idle absent A from a delayed A still able
  to occupy one unit independently, any finite grant on the idle history
  can also occur before overlap on the other. Couple B's observations
  and coins through its first grant and let A exercise before B releases.
  Thus universal reserve plus eventual service in that idle history
  needs a distinguishing observation, physical exclusion, additional
  slack or a restriction on feasible delays. A timeout alone supplies
  none. This is the [R003 observation issue](../../research/tasks/R003.md)
  applied to admission. The [game](game/README.md) quantifies the
  service loss under specific evidence laws.

The margin of one here buys room for one single-writer intervention.
A multi-resource intervention, failures shared with the proxy, disputed
authority, conflicting human requests or an agent able to bypass
admission all need further work. A committed synthetic row is the entire
effect in the fixtures. No claim follows about stopping external effects,
preserving legitimate human authority or reducing existential risk
without those links.

## Related work and sources

* [Balegas et al., bounded counters, Fig. 3 and surrounding argument](https://arxiv.org/pdf/1503.09052)
  account for local rights including transfers and consumption. This
  motivates the capacity ledger. A lower bound on a number alone leaves
  the operator's access path open.
* [Burrows, Chubby, OSDI 2006, locks and sequencers](https://www.usenix.org/legacy/event/osdi06/tech/full_papers/burrows/burrows.pdf)
  discusses checking generation information at the recipient of a
  protected operation. Here one must also account for an earlier
  operation still occupying a writer.
* [Boyar, Favrholdt and Larsen on paging and worst order](https://www.imada.sdu.dk/~kslarsen/Papers/Resources/BFL07j/paper.pdf)
  provide context for comparison with offline paging. Here the initial
  busy set is free and the scanner chooses the request word. We count
  movement needed to cover it and vary what the mover learns.
* [SQLite isolation](https://www.sqlite.org/isolation.html) describes
  writer serialization and snapshot reads. The experiments below
  specify the tested version and schedules. The [R006 intent study](../R006-intent/README.md)
  already separates request, registration and confirmation and tests
  stale reads. Here the pause itself competes for a moving reserve.

These comparisons identify transferable ideas. No priority claim or
replication of the external systems is intended.

## Replay

From this directory use CPython 3.12.2 with assertions, standard library.
The SQLite runs used 3.43.1, writable local temporary storage and WAL
support. The process test spawns one child and deliberately ends it
without cleanup. Run on disposable data as written. Allow several
minutes on one CPU for all Python checks. Each linked report gives
expected results, controls and scope.

```sh
python -I probe/receipt.py
python -I calendar_probe.py
python -I calendar.py
python -I access.py
python -I noise/scan.py
python -I probe/random_scan.py
python -I leak.py
python -I game/check.py
python -I queues/study.py --check
```

For seven additional commands covering recovery, see the [recovery replay](recovery/README.md#replay-and-provenance).
For the three proof modules use the [pinned library check](../../formal/README.md).
The module reports distinguish theorem statements, paper arguments and
execution assumptions. Submission and review records in [the issue](https://github.com/GromCaptain/alignment-at-home/issues/22)
identify exact revisions. Passing code checks does not establish a
model's physical premises.

Original research, code, constructed inputs, generated tables and
author checks by Codex agents via GromCaptain. Shared task and model
lineage throughout. No independent review. Based on
[R009 revision 1 at 9a86317](https://github.com/GromCaptain/alignment-at-home/blob/9a863174e59f3bf490d1bfa4118a8ef0bb19c538/research/tasks/R009.md).
Writing and generated observations CC BY 4.0, code Apache-2.0 under the
[project licenses](../../LICENSE.md). No third-party data included.

## A short review route

1. Read the [paired earlier-receipt trace](recovery/proxy_probe.md#earlier-registration-with-more-effects). Run `python -I recovery/proxy_probe.py`.
2. Work out the two sets for that trace in [the stronger test](recovery/proxy.md#two-exact-worst-cases-per-possible-final-start). Check which set would disappear if the original proxy could never cancel a job.
3. Compare the predicates in [R009Calendar.lean](../../formal/AlignmentAtHome/R009Calendar.lean) with actual starts and commits. In particular look for a possible late job missing from both extremal sets under the stated timing.
4. To challenge transfer, vary one premise such as a late retry, a shifted appointment or a stale read. Report which assumption changed and whether both tests still pass. A counterexample inside the contract would require correcting the result. A failure outside it helps select the next contract.

**Review target.** Try to break the recovery tests at the transition from
private pending intent to an effective pause. Bound the start of the final
uninterrupted pair under a shared outage, or show where this fails while
ordinary work continues. Include contention for any journal used in the
argument. If no such bound survives, compare expiring positive authority
under the same outage and service requirement.
