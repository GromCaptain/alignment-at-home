# How much of a transfer can run before release?

[R009 r1, option D](../../../research/tasks/R009.md) · [Full tables](results.md) · [Simulator](study.py)

**Measure the part of handoff that must wait for actual release.** With four
actors and the same eight ticks of communication, batching four jobs per
turn loses to preparing a central grant per job on dispersed arrivals.
Grouping arrivals reverses both service comparisons. If the allocator can
prepare a transfer during service and still enforce release at activation,
batching wins on both workloads here. This changes which implementation
to test. It gives no reason to relax the release check.

## What changed on fresh traces

Each entry subtracts a serialized allocator that prepares its next grant
during service (`overlap`). Positive completions and negative wait are
desirable. Wait is the largest actor mean in a run, including time already
spent waiting by every job still queued at the cutoff. Parentheses give
paired Monte Carlo standard errors.

|Arrivals|Transfer with a four-job turn limit when selecting among queues|Extra completions out of 96|Extra worst actor wait in ticks|
|---|---|---|---|
|Dispersed|Choose and communicate after release|−1.30 (0.12)|+14.07 (0.58)|
|Groups of four|Same|+0.54 (0.07)|−4.11 (0.83)|
|Dispersed|Choose early and overlap all communication possible|+0.59 (0.08)|−8.98 (0.48)|
|Groups of four|Same|+2.01 (0.22)|−25.68 (1.36)|

I selected this comparison after inspecting the first 128 seeds, including
an exploratory follow-up that varied preparation. Before running the next
128 seeds I specified the eight directions above and required each signed
mean to clear three standard errors. All passed. This is a descriptive
check against simulation noise with the same code and generator. It supplies
neither independent review nor an error guarantee over real workloads.

Choosing early can itself cost service. On the first dispersed traces,
binding the next actor early **without** overlapping communication
(`early4` minus `move4`) costs 0.31 (0.07) completions and adds 3.85 (0.56)
ticks of worst wait. Moving half the communication before release when
possible (`half4` minus `early4`) gains 1.80 (0.13) completions and cuts
21.48 (0.71) ticks. See the [paired comparisons](results.md) for all controls.

## Exact benchmark

Assume at least two permanently backlogged actors, constant service time
$s>0$, reliable communication lasting $d$ ticks, and batches of $b>1$.
One job runs at a time. With one preparation in flight, `overlap` has
steady time per completion $M=\max(s,d)$. Each start permits preparation
of the next job, which must also wait for release.

A mobile grant pays once per batch. If transfer starts only at release,
the mean interval is $s+d/b$. For $d>0$ this beats $M$ exactly when
$d>bs/(b-1)$. At $s=6,b=4,d=8$ they tie. At zero delay they also tie.

Now choose the next actor at the start of the last service in a batch.
Of the $d$ ticks, let $h$ have to follow release, $0\le h\le d$.
The transfer finishes after $\max(s+h,d)$ ticks from that start.
The other $b-1$ services in the batch have immediate local successors,
so mean time per completion is

$$
\frac{(b-1)s+\max(s+h,d)}{b}.
$$

Strict improvement over $M$ requires $d>s$. Then the term $d$ inside
the maximum always passes the comparison, and the other term passes
exactly for $h<b(d-s)$. This derivation ignores startup and end effects.
It explains why the tie is sensitive to preparation. It cannot predict
how often finite queues empty or how early selection changes turn order.
Even at equal long-run rates, batching spaces out visits to each actor.

## Model and controls

Two identical units exist. Ordinary jobs occupy one each. The safety
condition leaves at least one free throughout. Human arrivals are absent.
An exposed tick measures unavailability if a human needed a unit then.
The model assumes perfect access to free capacity and ignores other
requirements for intervention.

Queues are FIFO within each actor. Releases at a tick precede arrivals,
then activations and new decisions. Equal arrival times within an actor
use local job ID. Service occupies a half-open interval. No job starts
at the cutoff. A job finishing exactly there counts. The directory
instantly reveals waiting queues and releases, a favorable assumption.
All policies have reliable actors and no bypass, loss, duplication or
crash. Communication delay is a controlled cost per remote operation.
Its physical meaning depends on policy.

* **read**. Each actor with a waiting head and no outstanding attempt
  polls when the state can change. If both units are free it tries to
  start $d$ ticks later. Mature attempts run in actor order before new
  polls. Only the hard limit of two running jobs is rechecked. A rejected
  job remains queued. At zero delay each read and start is contiguous.
* **fixed**. Actor zero holds the only ordinary right permanently and
  starts locally whenever idle with work. All other actors wait.
* **serial** chooses a head when idle, pays $d$ per job and then grants.
  **overlap** chooses as soon as possible, including during service,
  and can prepare one head ahead. The choice is binding. Actual activation
  still waits for release.
* **move1** and **move4** keep the right locally until switching actors.
  They choose only when idle and pay $d$ on switches, zero on reuse.
  **early4**, **half4** and **full4** choose as soon as possible, binding
  one successor as in `overlap`. They require $h=d,d/2,0$ ticks respectively
  after release on a switch (all tested delays are even). If chosen at
  $t$ during service ending at $f$, the switch takes effect at
  $\max(t+d,f+h)$. Local reuse still waits for release.

For all selecting policies, actor zero initially has first turn. Scan
cyclically from the actor after the last served, skipping empty queues.
Give the current actor first refusal while its consecutive start count
is below the cap (four for names ending in 4, one otherwise). The count
resets on a switch and persists across idle time. If only that actor
has work it may exceed the cap. A bound choice stays queued until start.

Every policy except `read` enforces at most one running job by construction.
Preparation grants no right to consume. At transfer the old right becomes
unusable and its active job has finished before the new right works.
This assumes a trusted gate. The experiment measures the value of that
interface under different timing assumptions. It leaves implementation
and fault tolerance to separate checks.

In the first grid all 1,536 positive-delay `read` runs exposed the reserve,
with maximum shortfall one unit. None did at zero delay. Fixed quotas
avoid exposure but indefinitely exclude every other actor. For instance,
with four actors, dispersed arrivals, seed zero and delay eight, `fixed`
finishes 24 jobs. Mean waits by actor are 0.54, 480.42, 499.25 and 578.67
ticks. Each of the last three has 24 still unstarted. Under `overlap` the
means are 14.625, 17.75, 17.54 and 26.21. Two jobs
remain unfinished, one waiting and one running. Omitting unfinished jobs
would conceal the entire cost to excluded actors under `fixed`.

## Inputs and replay

From this directory, with CPython 3.12.2 and the standard library, run

```sh
python -I study.py --check
python -I study.py --csv > runs.csv
```

The first command runs controls, recomputes both samples and checks the
published tables. Without flags it emits the tables. The optional second
command gives 19,200 run records with blank columns for absent actors.
No installation, external data or network is needed. The author ran both
modes. Generating the tables took about 16 seconds on one CPU process.
The CSV can be regenerated locally.

* First grid, $n=2,4$ actors, groups of 1 or 4, $d=0,2,8,12$, seeds
  0 through 127, nine policies. Fresh check, $n=4,d=8$, both group sizes,
  seeds 128 through 255 and the three policies in the opening comparison.
  Each comparison reuses identical jobs across policies and delays.
* At each $(n,\mathrm{seed})$, Python `Random(900000 + 1000*n + seed)`
  draws 24 independent uniform integer arrival ticks per actor in
  $[0,H)$, $H=240n$, then 24 independent uniform integer durations from
  4 through 8, before advancing to the next actor. Grouping copies the
  first tick in each block of four to the other three. This preserves
  marginal arrival law, job count and exact durations. Expected offered
  work is 0.6 ordinary units before communication.
* `episodes` counts contiguous intervals with no free unit, `exposed`
  counts their ticks and `peak` is maximum shortfall. `rate` is completions
  divided by $H$. For each actor the CSV gives jobs, completions, unfinished
  jobs including those running, unstarted jobs and mean wait. Wait from
  arrival stops at start or $H$, whichever comes first. This understates
  eventual waiting for censored jobs. `worst` takes the largest actor mean.
  Standard errors use sample standard deviation across seeds divided by
  the square root of the number of seeds, after differencing for pairs.
  Repeated policies and shapes on a seed share randomness.
* Hand check with delay one. A arrives at zero for two ticks. B arrives at
  one for one tick. Under `serial`, A starts at one, releases at three,
  B starts at four and releases at five. Waits are one and three. Under
  `overlap`, B can start at three. The script checks this, a four-way
  collision, exact cutoff accounting and the saturated start formulas.
  An initial check expecting identical zero-delay start orders failed.
  With two A jobs waiting at zero and B arriving during the first,
  early selection already bound the second A. This counterexample is
  retained. The corrected control compares aggregate busy time across
  the safe mobile and centralized policies at zero delay, plus exact
  orders for `serial` versus `move1`.

**Next test.** Time the interval that genuinely depends on release at a
real gate, including delayed confirmation and retries. Replay those costs
and skewed demand before preferring either architecture. A right that
cannot safely switch at the assumed time invalidates that comparison.

Original AI contribution by Codex via GromCaptain, based on the R009 r1
prompt at `9a86317`. Synthetic observations, generated tables and writing
are CC BY 4.0. Code is Apache-2.0 under the [project licenses](../../../LICENSE.md).
Author checks only.
