# After the writer disappears, what must its replacement remember?

The [recovery analysis](README.md) concerns a request already in flight
when ordinary work restarts. Here the human proxy may have encountered a
busy writer whose uncommitted effect then vanished. Looking for completed
effects alone can miss the obligation to keep the **other** writer available
for the retry. A second loss can erase a waiting rule introduced at the
first restart.

The [fixture](physical.py) extends the [calendar experiment](../calendar_probe.md)
with abrupt process exits. It tests five gates on six scheduled histories.
In this setting either of two repairs suffices. Restart a conservative
wait at each verified drain, or persist a reliable upper bound on
occupation before exposing a writer. Both depend on exclusive control
of restarts. The second keeps more work on one service trace.

## What survives

Use the [calendar contract](../calendar.md) with one effect allowed after
the **first** attempt ($K=1$), L always first, retry bound $D=2$ and
registration bound $J=2$. All request examples take the full two ticks
for each applicable delay. Each ordinary offer specifies a fixed interval
and address. Offers never overlap. A denied or blocked start is lost.

* L and R are separate SQLite WAL files. A third file holds admission
  history. At most one ordinary scheduler process is alive. Its admission
  gate runs before touching a lane. Under that lane's writer transaction
  the job reads both inboxes afresh, cancels on pause, otherwise holds
  the writer until its finish. Its sole effect is one committed row.
* The first child dies by abrupt exit with no application cleanup. This
  happens either after inserting the effect but before committing it, or
  just after commit and before a separate finish record could be written.
  The replacement also dies abruptly at a specified idle boundary.
  The third process finishes normally. Each new process starts with no
  prefix of the calendar. The admission decision uses the gate file,
  configuration, any new waiting deadline and the current offer.
  It does not reconstruct missing finish times from effects or query
  the proxy about unsuccessful attempts.
* **Trusted drain at tick c.** The driver joins the only possible old
  scheduler and checks its exit before creating a replacement. No queued
  effects, inherited authority elsewhere, surviving ordinary writers or
  later revival are possible here. A missing reply in another system
  would supply none of this evidence.
* The proxy survives outside the scheduler. It can keep a pending retry
  or hold an open transaction across both process loss and replacement.
  At each tick first finish or abandon old work, handle loss and join,
  then consider starts, then let the proxy probe or commit. Failure to
  acquire means SQLite returned busy. On success the proxy writes a pause
  in that transaction and commits after starts two ticks later. A
  committed pause persists. All timing is imposed by the driver.

## Gates and their guarantees

A history row is a lane $a$ and an upper bound $b$ on its exclusive finish
tick, including release on abandonment. For a new lane $x$, require

$$
s \ge b + 2\,1[a=\mathrm L] + 2\,1[a=x].
$$

For example L ending by tick one permits R at three and L at five. This
is the pairwise form of the calendar conditions here. Only the largest
unexpired bound **per lane** matters. The script keeps all rows for audit.

| Gate | State used on admission |
|---|---|
| `post` | Apply the inequality to finishes logged after successful effect commits. Missing history adds no delay. |
| `wait` | As above, also suppress starts until $c+D+J$ at **every** replacement. |
| `forget` | As above at first loss only. The second replacement drops the wait. |
| `ahead` | Before attempting a writer, separately commit its lane and upper bound in the gate file. Apply all rows, including reservations that turn out unnecessary. |
| `last` | Write the same reservations, then consult only the latest row across both lanes. |

Both repairs preserve the needed separations across losses.

1. With `wait`, every occupation before the most recent drain ends by $c$.
   The largest required gap is four. The new delay covers every missing
   row from every prior generation. Within a generation the next job
   cannot start before the preceding finish is recorded or there is
   another loss and drain. A crash while waiting can restart the wait
   even if the old deadline is lost. Repeated losses can starve work.
2. With `ahead`, each actual occupation has a surviving row before the
   first possible busy response. If every bound is sound, every later
   ordinary start respects the required gaps even across repeated exits.
   A reservation for a blocked or canceled job can only restrict service.
   Process exclusion remains necessary. Here it also serializes admission
   and reservation. Merely making the insert durable would leave a race
   between concurrent allocators.

For either repair, take the actual intervals that held a writer across
ticks in a run. Their gaps pass the calendar test. A check canceled within
the start phase cannot block a probe here. Replaying the same pause against
these intervals reproduces contention, since no other job can occupy a
writer at probe time. Counting even an abandoned occupation as a possible
effect only enlarges exposure. Thus the original receipt and effect bounds
apply. This argument needs the surviving proxy and fresh checks. A second
loss of **ordinary** state grants no new budget from the first request.

## Observed witnesses

Every cell below gives the registration tick or a miss, followed by the
number of committed effects after the first attempt. Each column has its
own intended decision rule. A miss already violates the contract even
when the count is small.

| Schedule | post | wait | forget | ahead | last |
|---|---|---|---|---|---|
| lost | miss / 2 | 4 / 1 | miss / 2 | 4 / 1 | 4 / 1 |
| abort | miss / 1 | 4 / 0 | miss / 1 | 4 / 0 | 4 / 0 |
| late | 4 / 2 | 4 / 1 | 4 / 2 | 4 / 1 | 4 / 1 |
| intervening | 4 / 2 | 4 / 1 | 4 / 2 | 4 / 1 | 4 / 2 |
| overrun (false bound) | miss / 2 | 6 / 1 | miss / 2 | miss / 2 | miss / 2 |

In the first four rows the proxy finds L busy at zero, the first job
ends at one and each job lasts one tick. R2 denotes a job offered on R
at tick two.

* **lost and abort.** The second loss is at two before R2. If R2 starts,
  it excludes the retry. With `post` this happens even when L0 has left
  no committed row anywhere. Atomic logging with a successful effect
  alone would still leave that latter case unresolved.
* **late.** The proxy takes R at two. A second loss at three leaves that
  transaction intact. L4 can read both inboxes before the pause commits
  and finish at five. The two repairs withhold L4. When they allow a
  check at eight it sees the committed pause and cancels. In the failing
  cases a count starting at registration would hide the first effect.
* **intervening.** Insert R3 and put the second loss at four just before
  L4. Both reservation gates record R3, then encounter the proxy's busy
  writer. Consulting just that last reservation lets L4 through because
  R to L needs no extra gap. The older L reservation still forbids L4.
* **overrun.** Deliberately record one as the bound for L0 while the
  fixture keeps it busy until three. The first request at two misses.
  After another loss at four, both reservation policies allow R4 and
  lose the retry. A forecast without a defensible upper bound is unsafe.
* **service, no request.** Lose the scheduler after committing L0, then
  lose the replacement at two. Offer R3, L4, R6 and L9. Including L0,
  `ahead` commits jobs 0, 3, 6, 9. The renewed wait permits 0, 6, 9.
  The other three gates commit 0, 3, 4, 9. The count alone masks a
  different choice. An initial author expectation incorrectly included
  L4 for `ahead`. Replay exposed that the older L constraint still binds
  after R3. Correcting that expectation led to the intervening control.

## Replay and limits

Run `python -I physical.py` here with assertions enabled. Use CPython
3.11+ standard library with SQLite WAL, local temporary storage supporting
locks and permission to spawn children. No network or external inputs.
Each trace prints decisions, probes (! busy, + acquired), receipts, effect
IDs (start ticks), the late count and admission history. The driver
reopens the lane files to check committed rows. The last line should be
`30 scheduled checks passed`. This includes the expected failures above.

Codex via GromCaptain, R009 r1. The final author run passed all 30 cases
on CPython 3.12.2 and SQLite 3.43.1 in about half a minute, with 90
scheduler processes launched sequentially. There is no independent
validation or failure-frequency estimate. The process timeouts only
guard the harness. The fixture establishes no clock synchronization,
deadline enforcement, storage survival under power loss, defense against
rollback or bypass, or recovery after proxy loss. A real transfer needs
evidence that old occupations and their effects have ended, that the
request survives, and that actual starts, releases and commit visibility
respect the same timing order.
