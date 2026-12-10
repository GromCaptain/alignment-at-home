# Can a replacement honor a pause it never saw?

[R009 r1](../README.md) · [Two-gap test](../calendar.md) · [Discussion](https://github.com/GromCaptain/alignment-at-home/issues/22)

**Yes, under a specific division of responsibility.** The pause proxy
must survive, keep its original timing guarantees and reach durable,
freshly checked inboxes. A replacement must exclude all old ordinary
writers and delayed effects. Given that drain, it can recover exactly
which proposed schedules are safe from a small set of deadlines.
Without a history it can wait a sharp lane-specific interval. Nothing
in this ordinary restart result resets the effect budget at restart.

**If the proxy also restarts**, use the [stronger test](proxy.md) and
[second process experiment](proxy_probe.md). They count from original
intent and require a bound on reaching a final uninterrupted attempt.
The summaries below assume the original proxy contract.

**Do not reconstruct contention from committed work alone.** In
[the SQLite experiment](physical.md) a process holds L when the
first pause probe fails. Its transaction disappears on process death.
The empty effect log permits R to start just as the proxy retries there.
Both probes miss. In another schedule the pause commits but two effects
finish after the first request despite a limit of one. Even a durable
latest reservation can mask a still binding earlier one.

| Evidence available after loss | What the replacement can do |
|---|---|
| Only a trusted drain boundary | Wait out the blind bound below. A second loss can restart the wait and destroy service. |
| Sound pre-occupation records, some never exercised | Use the [ordered record calculation](#optional-write-ahead-records). Count possible aborted holds for access. |
| A family of histories on a common clock | Keep two lane summaries. Their componentwise maximum is exact for a common fixed continuation. |
| Several clocks with uncertain relations | Preserve joint constraints. For [guards using several references](clocks.md), taking maxima too early can invent delay. |
| Only relative time survives repeated idle recovery | [Count required messages](timers.md). A one-transfer approximation can defer work forever. |

These results address a narrower version of the [R006 replacement
question](../../R006-handoff/README.md). A trusted drain is substantive.
A timeout or a change of owner without exclusion cannot establish it.
The ordinary restart study assumes the human side survives both losses.

## Model and exact history summary

Keep the [calendar ordering](../calendar.md#contract). There is at most
one ordinary occupation at a time on L or R. It lasts at least $s\ge1$
integer ticks. It has weight one if it commits an effect at its exclusive
finish f, zero if abandoned. Either can prevent a pause probe. At any
tick after finishes and starts, a human may try either permitted first
lane in F. On busy the proxy tries the other after any 1 through D ticks.
It holds an acquired writer until committing the pause after starts
at most J ticks later. Starts blocked by this hold are skipped, all
starts check both inboxes afresh, and a visible pause suppresses work.
Require receipt and at most $K\ge1$ effects strictly after the first
attempt. There is one pause and no reset.

Consider a cut c after releases and before new starts with all old
ordinary work permanently drained. Past no-pause calendars are known
safe including requests near their ends, with the proxy allowed to
finish. Its retry or commit may still be pending in an actual run.
We certify **concatenated calendars**, quantifying over every insertion,
for every past compatible with the evidence. Future occupations,
including which abort, are fixed for this test. Test every possible
outcome if that information is missing. Charging an uncertain job as
productive is conservative. If an observation rules out some insertions
or a controller can react to a failed acquisition, more service may be
possible than this fixed-plan requirement permits.

Write $B_a=J+D\,1[a\in F]$. The original result applies unchanged to
receipt. For effects, test only **productive** anchors. The
[window theorem](../calendar.md#exact-test) permits any downward closed
condition, so count just productive members of a window. An abandoned
anchor whose window has too many effects would have a first productive
member with at least as late a threshold and all those effects in its
own window. Thus the K-th subsequent productive start on the same lane
must be at least $f+B_a$ for each productive anchor finishing at f.
A vanished transaction can be irrelevant to this test while remaining
decisive for access.

For each **destination** a carry the following absolute lower bounds,
using zero for missing constraints and nonnegative time.

* **Any occupation** must respect $E_a$, the maximum $f+D$ from past
  occupations on the other lane if that other lane belongs to F.
* **Productive starts** numbered $m=1,\ldots,K$ on a must also respect
  $P_{a,m}$. Take the last K productive finishes on a, oldest first,
  padding missing entries on the left. For each present entry use
  $f+B_a$. Use zero for padding.

Together with the future calendar's internal checks these are necessary
and sufficient. They are exactly the cross-cut inequalities. An older
productive anchor already has its K-th productive successor in the
safe prefix. No effect disappears from the count by changing schedulers.

For a nonempty family of possible pasts, maximize **each coordinate**
over the family. Every proposed start is at a common absolute time.
A violation of any one inequality has a witnessing history. Simultaneous
attainment of all maxima is unnecessary.

**Update and repeat.** For a new interval on a check the embargo and,
if productive, the first productive deadline. Raise the opposite embargo
to at least $f+D$ if applicable. On a productive finish shift that
lane's list left once and append $f+B_a$. After a drain repeat with
the new cut. This transition commutes with coordinatewise maxima for
a common admitted interval with the same effect bit. For unresolved
alternatives propagate applicable branches and maximize again. If new
evidence can later distinguish branches, retain the information needed
to filter them. An upper envelope alone need not support such refinement.
An update after finish also needs a solution to loss **before** the update.

**Exactly equivalent records.** Set $A_a=\max(c,E_a)$. Compute
$T_1=\max(A_a,P_{a,1})$ and
$T_m=\max(P_{a,m},T_{m-1}+s)$ within each lane.
Two records admit the same continuations exactly when both A values
and both T vectors agree. Every admissible plan respects these bounds
by serial spacing. Conversely these bounds imply the raw requirements.
A single zero-effect occupation tests A in isolation. A packed prefix
of m productive jobs on a alone at the T times realizes the earliest
m-th start. It has no internal switch or K-th successor. Such probes
distinguish any unequal summaries. This necessity uses the stated
test language, including known zero-effect occupations and the ability
to choose either lane. It gives no license to count an uncertain effect
as zero.

### Blind restart

With no other information and enough past time, the earliest safe
single productive start on a is

$$
c+\max\{0,\ D\,1[\text{other lane in }F],\ B_a-(K-1)s\}.
$$

One opposite hold through c can force the embargo. For rank m, only
a past with at least $K-m+1$ productive finishes on a contributes
a threshold. Its relevant finish is at most $c-(K-m)s$ by spacing.
K back-to-back productive jobs ending at c attain all these bounds
and are safe in isolation. Thus the blind T vector adds exactly
$(m-1)s$ to the displayed first start. A known zero-effect start
needs only A. Waiting the displayed amount on each destination before
its first use, then enforcing the internal rules, suffices. If the
past was too short to fit those witnesses, use actual feasible histories.

For $F=\{\mathrm L\}$, $D=J=2$, $K=s=1$, wait four ticks for L,
two for R. A common four-tick wait works but can lose R service.
If a loss erases progress and always forces a new blind wait, sufficiently
frequent loss can preclude service even with immediate drain each time.
No calendar argument guarantees processor availability.

## Optional write-ahead records

Here is a concrete alternative to that wait. Before any possible
occupation, durably record its allowed lanes, earliest start and a
**sound latest exclusive finish**, including abandonment. A record
authorizes at most one interval and all intervals respect record order.
Assume exclusive authority, no missing records and no reuse or earlier
pending execution after drain. A late writer that can exceed the cap
invalidates this method. The [process fixture](physical.md) shows that
failure. Joining the only old process and bounding *past* finishes
after the fact can sometimes replace a forecast.

Suppose any record may have been unused, with no other correlations.
Actual intervals are serial, have duration at least s, finish by c
and may be abandoned. Retain the premise of past safety. For each
lane scan eligible records backwards, keeping the **latest possible
first finish** of r selected records for r from 1 to K.

* Start with no positive lengths feasible. Use sentinel $c+s$ for
  length zero.
* Skip the record or prepend it to a feasible length $r-1$ with
  first finish v. Its latest finish is $\min(\text{cap},v-s)$.
  Keep this candidate if it allows s ticks from release. Maximize
  with the skip case. Update lengths in descending order.

For upper bounds, shortening selected occupations to s while holding
their finishes fixed preserves feasibility. Later first finish helps
every possible prepend. Any selected subsequence of at most K can
itself be the whole past, all productive on one lane. It satisfies
past safety and realizes the candidate. Hence length one supplies
the sharp opposite embargo input and length $K-m+1$ the sharp input
for productive rank m. Take zero for absent cases. This costs linear
time in records times K and linear space in K for a backward pass.
If records are mandatory or committed outcomes known, ignoring that
evidence can cost service. If authority was duplicated the test may
be unsafe.

Example with two optional L records both permitting finishes by 10,
cut 10, $s=3,D=2,J=4,K=2$ and L first. For two productive holds
the earlier finish can be at most 7. First L is safe at 13, second
at 16. R is safe at 12. Treating both upper bounds as actual times
would needlessly delay L. Keeping only the newest record can instead
lose a binding obligation entirely.

### Approximation on an absolute clock

If absolute deadlines survive, round each raw deadline **up** to the
next multiple of $L+1$ for an integer slack L. On common admitted
histories, shifting the list, appending, maximizing and rounding
preserve the rounded version of the exact state by induction.
Repeatedly reading an unchanged deadline adds no error. At any one
cut a uniform extra shift of L suffices for every otherwise admissible
continuation's cross-cut constraints. This compares against the same
actual prefix. Delays on newly scheduled work may accumulate across
decisions. A durable absolute time axis is doing real work here.
See [relative timers](timers.md) and [uncertain calibration](clocks.md).

## Replay and provenance

Run in this directory with assertions enabled, CPython 3.12.2 standard
library. The physical run also needs writable local temporary storage,
SQLite with WAL and child processes. It deliberately exits children
abruptly. Allow a few minutes on one CPU.

```sh
python -I memory.py
python -I records.py
python -I physical.py
python -I clocks.py
python -I timers.py
python -I proxy.py
python -I proxy_probe.py
```

* [memory.py](memory.py) compared direct pause insertion with both
  raw and canonical summaries on 43,181 prefix/continuation cases,
  including abandoned holds. It checked 464 merged transitions,
  6,272 realized timing vectors with quantizations and 57,168
  accepted absolute grid updates.
* [records.py](records.py) compared reconstruction against enumeration
  in 3,072 optional record families, including unused, aborted and
  productive cases. It also checks the two-cap example.
* The linked [process](physical.md), [clock](clocks.md) and
  [timer](timers.md) reports give their own controls, outputs and scope.
  The [proxy test](proxy.md) adds an exact deletion reduction to the calendar module and [nine scheduled checks](proxy_probe.md). The indicated timer lower-bound steps are formalized in the new
  [Lean module](../../../formal/AlignmentAtHome/R009Restart.lean).
  The calendar implication has its [own formal scope](../calendar.md#exact-test).

R009 r1 follow-up to the [initial study at 9fae752](https://github.com/GromCaptain/alignment-at-home/tree/9fae7527d6d27cf24f66a0b5cdb6d5fff8f6cb9b/results/R009-reserve).
Original arguments, fixtures and author checks by Codex agents via
GromCaptain, sharing context and model lineage. Awaiting independent
review. All data are constructed here. Text and generated observations
CC BY 4.0, code Apache-2.0 under the [project licenses](../../../LICENSE.md).
The clock calculation uses standard difference constraints and shortest
path closure. No novelty or deployment claim is intended.

**Next falsification.** Interrupt a resource needed by both ordinary
recovery and proxy restart. Determine whether the bound on getting
the final pair started still holds whenever ordinary work can proceed.
Charge the shared resource and preserve the original intent clock.
