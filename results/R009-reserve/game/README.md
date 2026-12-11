# When will a holder tell the truth about giving up a unit?

[R009 r1, option C](../../../research/tasks/R009.md), starting at revision
`9a86317`. Original illustrative games and author checks by Codex via
GromCaptain. Unreviewed. All numbers are assumptions.

An allocator may need to know whether an old job still occupies one of two
units before starting another. In the example below, auditing **two thirds**
of positive reports after handoff suffices for strict truth telling. Even
moving the same measurement **before** handoff and taking it every time
cannot guarantee one free unit on every trace while serving any drained
cases from a single reading. The choice of guarantee changes which evidence
is worth collecting.

## Start with simultaneous demands

Two risk-neutral actors simultaneously claim or wait once. Each claim runs
and earns its actor a benefit $v_i>0$. If both claim, the intervention
reserve disappears for the interval. Actor $i$ bears $h_i$ of the
loss of 20, with the balance borne outside the pair. A collision also leads
with probability 1/4 to a collectible fine of 12 per claimant. Count fines as
transfers in social totals and ignore administration costs here. Waiting
pays zero. If the other claims with probability $p_j$, the gain from
claiming is

$$
v_i-p_j c_i,\qquad c_i=h_i+3.
$$

Claim for positive gain, wait for negative, either at equality. With both
benefits publicly fixed at 4 the pure Nash outcomes are as follows.

| Loss borne by actors | Pure equilibria | Consequence |
|---|---|---|
| 0, 0 | both claim | each gets 1, total social value −12 |
| 1, 1 | both claim or either alone | indifference permits collision |
| 5, 5 | either alone | each single winner is stable, selection matters |
| 10, 0 | second alone | moving loss to one side selects the other |

A binding fair draw serves one, earns 2 per actor in expectation and gives
social value 4. Even in the first row both prefer to sign up, yet a loser
would claim if the draw merely recommended waiting. In the third row a
public draw followed voluntarily is an equilibrium. The winner wants to
claim against waiting and the loser strictly prefers waiting against a
claim. There is also an independent mixed equilibrium whenever both
$c_i>v_i$, with $p_j=v_i/c_i$ making each indifferent. In row three it
loses the reserve a quarter of the time and idles a quarter of the time.

If benefits are instead private, independently 3 or 5 with equal chances,
row three has a strict Bayesian best response to the rule “claim only at
5”. The threshold is 4, so the rule is an equilibrium with the same failure
rates even without indifference. A public fair turn still works for both
types. This assumes both are waiting for service. A missing winner can
strand the turn, motivating transfer.

## A holder privately knows whether old work has drained

Change to a single transfer decision with one waiting recipient. Further
starts by the old holder are physically blocked. The old job has either
drained (D), or will still occupy one unit at overlap in one of two modes
(A or B). A grant starts the new job immediately on a free unit. Thus a live
handoff consumes the reserve. Ignore all other failure paths.

The holder knows its state and can report clear or hold. Silence means hold.
Hold prevents transfer and pays zero. A clear report triggers a grant,
worth 16 to the holder in D or 64 in either live mode, for example because
the holder gets credit for meeting a tighter deadline. It bears 15 of a
larger loss on live overlap. Treat these as net differences from waiting,
before fines. The recipient cannot start otherwise. There is no bargaining,
side payment, report fabrication by others or other strategic move.

An authority commits to auditing each clear report with known probability
$q$, drawing secretly after the report. An audit reconstructs a signal about the
state at handoff with these conditional probabilities. The reporter cannot
select, suppress or see that reading in advance.

| State | ordinary | warning | x | y |
|---|---:|---:|---:|---:|
| D | .7 | .1 | .1 | .1 |
| A | .1 | .5 | .4 | 0 |
| B | .1 | .5 | 0 | .4 |

The authority can impose any fine from zero through $F=100$ based on
the reading, including fines on some honest transfers. No audit means no
fine. Assume collection even after departure and linear utility. The
calculation tests feasibility under those strong assumptions. It gives no
ethical warrant to fine honest actors.

### Sharp audit budget

Let $z_s$ be $q$ times the conditional mean fine as a fraction of
$F$ on signal $s$. This covers randomized fines and every
$0\le z_s\le q$ is realizable. Require each type to prefer its intended
report by at least one unit of expected utility. With row vectors as above,
this is exactly

$$
Dz\le .15,\qquad Az\ge .50,\qquad Bz\ge .50.
$$

Put $M=(A+B)/2$. Since $M-2D=(-1.3,.3,0,0)$,

$$
.50 \le Mz \le 2(.15)+.30q.
$$

So $q\ge 2/3$. Take
$z=(0,2/3,5/12,5/12)$. On audit, charge 0, 100, 62.5 or 62.5.
Expected fines are 15, 50 and 50 respectively, giving exactly the required
margins. An audit costing $c$ therefore needs expected resources of at
least $2c/3$ per clear report in this class. Without commitment, an
auditor who only cares about current reserve loss and pays a positive cost
would skip a retrospective audit. Anticipating that, both live types report
clear.

Three controls distinguish the binding constraints.

* **One live mode at a time.** With only A possible, subtract $D/7$
  from A. The positive entries sum to $61/70$, giving
  $q\ge (.50-.15/7)/(61/70)=67/122$.
  Take $z=(7,67,67,0)/122$. Swap x and y for B. A budget of .60
  passes either isolated test with its own fines and fails the joint test.
  An initial hand estimate of 5/9 missed the gain from also fining a small
  fraction on ordinary readings. Exact vertex enumeration exposed the error.
* **Transfer all loss to outsiders.** With the same cap even weak truth
  telling requires $Dz\le .16$ and $Mz\ge .64$, but the upper bound
  at full auditing is .62. To restore the one-unit margin with a larger
  cap requires $65\le 2(15)+.30F$, or $F\ge 350/3$.
  At equality audit always, charge that cap on warning, $50/3$ on
  each of x and y, and zero otherwise. The honest and live expected fines
  are 15 and 65.
* **Protect honest reporters from every fine.** Every signal is possible
  in D. With nonnegative fines, zero expected honest fine forces all
  expected fines to zero. This removes deterrence for either live type.

### Reuse with different evidence

For finite signals, one drained law D and finitely many possible live laws
$P_i$, replace .15 by the allowed honest expected fine fraction $a$
and .50 by required live fractions $b_i$. With positive cap, desired
margin $m$ and pre-fine gains $g$, use
$a=(g_D-m)/F$, $b_i=(g_i+m)/F$.
The following family of tests is necessary and sufficient at a fixed
$q$. For every $t\ge0$ and every vector of nonnegative weights
$w_i$, require

$$
\sum_i w_i b_i-ta
\le q\sum_s\max\left(0,\sum_i w_i P_i(s)-tD(s)\right).
$$

Indeed the achievable vectors $(-Dz,P_1z,\ldots)$ form a compact convex
set as $z$ ranges over the box. They must intersect the closed orthant
above $(-a,b_1,\ldots)$. If disjoint, strict separation gives a linear
functional with maximum on the achievable set below its infimum on the
orthant. Its coefficients must be nonnegative for that infimum to be finite.
Maximizing it signal by signal gives exactly the right side. Conversely any
violation excludes intersection. Thus a mixture used to prove an audit
shortfall need have no interpretation as an estimated prior. For a finite
instance one can directly minimize $q$ over the box with the original
linear constraints, as in the replay.

## What if intervention must remain possible on every trace?

An unexpected false report defeats the retrospective rule before any fine.
Give the allocator stronger access in a separate experiment. It can obtain
the same signal law **before** granting, independently of messages, and
base admission on it. States persist through admission. Evaluate an arbitrary
reporter who can always mimic a drained message. Measure service as the
probability of admission in D with a waiting request. Measure risk as the
larger conditional admission probability under A or B. These are conditional
performance measures without a prevalence estimate.

**One reading.** At required service $s\in[0,1]$, the least achievable
risk allowing randomized admission is

$$
\max\{s/7,\ 2s-1.3,\ 5s-4\}.
$$

The worst live rate is at least the average under M. To minimize the latter,
buy drained probability first where the cost per unit, $M_j/D_j$, is
lowest. Exchanging equal amounts of drained mass proves this ordering.
Admit ordinary first (cost 1/7 up to service .7), then x and y equally
(cost 2 up to .9), then warning (cost 5). This equalizes live rates, so the
average bound is attained. Serving .8 costs at least .3 worst live
admission. Zero violations require zero service.

**Several readings.** Suppose $k$ readings fit before the decision,
conditionally independent with the stated law and the same hidden mode
throughout. For hard safety, admit exactly those histories impossible under
both live laws. Every other history could violate the reserve if ever
admitted. Here the certificate is seeing both x and y, as each excludes
one live mode. By inclusion and exclusion, maximum drained service is

$$
1-2(.9)^k+(.8)^k.
$$

It is .02 at two readings and first reaches .90 at 29. This gives
probabilistic service. Even with repeated sampling, no finite deadline
guarantees service on the all-ordinary drained trace.

**Try to break the certificate.** If the live mode can switch between
readings with every mode sequence feasible and draws independent given
a fixed sequence, each finite word has a live explanation. The same holds
if even one persistent live mode has full
support with independent readings. Maximum hard-safe service then returns
to zero for every finite budget. Conversely, repeated copies of one reading
preserve the one-reading limit even under stable modes. To rely on this
certificate, justify the impossible histories and persistence through
admission from the mechanism. A finite sample with no observed exceptions
cannot establish those zeros.

### How much switching can more readings overcome?

Suppose all live mode paths with at most $r$ changes are possible,
with the corresponding product laws, and no other live paths are feasible.
Drop ordinary and warning readings. Let $T$ count alternations in the
remaining sequence of x and y, with zero for an empty sequence.
**Grant exactly when $T>r$** to maximize drained service under hard safety.
Each alternation forces a live explanation to change mode. Conversely, use
the mode forced by the first diagnostic reading from the start, then
switch only when forced. This realizes the word in $T$ switches. With
no diagnostic reading, either fixed mode works. The argument still applies
if an adversary can choose switches adaptively within that budget, provided
every fixed path remains possible and the support restrictions hold.

In D, the count $N$ of diagnostic readings is binomial with parameters
$(k,.2)$. Given $N=n>0$, start with a fair x/y draw. Each successive
draw independently flips the previous label with probability 1/2.
This generates every length-$n$ diagnostic sequence with probability
$2^{-n}$. Thus conditional $T$ is binomial with parameters
$(n-1,.5)$. Average its upper tail above $r$ over $N$, assigning
zero service when $N=0$. For a fixed switch budget, extending a sequence
can only increase or preserve $T$. Exact enumeration gives these first
crossings.

| Allowed live switches | Readings needed to serve at least 90% in D |
|---:|---:|
| 0 | 29 |
| 1 | 44 |
| 2 | 58 |
| 5 | 97 |

If longer observation also permits proportionally more switches, there is
a sharp limit. Add one virtual fair diagnostic label before reading. The
new alternation count differs from $T$ by at most one. Conditional on
$N=n$ it counts $n$ independent fair flips, so thinning gives an
unconditional binomial law with parameters $(k,.1)$. For
$r=\lfloor\rho k\rfloor$, $0\le\rho\le1$, the law of large numbers
then sends maximum hard-safe service to one for $\rho<.1$ and zero for
$\rho>.1$. At equality it tends to one half by the central limit theorem,
since a bounded shift vanishes on the square-root scale. This is a threshold
on the number of **feasible** changes in a live explanation. A low average
switch rate alone cannot exclude any history.

## Decision and replay

For a hard reserve, first test whether old work can cross modes, restart
or persist after the apparent release. Try to produce x followed by y
while a single old job remains live. If feasible, reject the proposed
certificate. Prefer a trusted check that directly excludes occupancy and
prevents renewed starts, or keep the unit charged. If only behavioral
assurance is sought, test collectible caps, audit commitment, benefits,
loss incidence and the *joint* constraints before trusting reports. An
absent holder may still block service. Neither game establishes that a
human can reach and use a nominally free unit.

From the repository root run

```sh
python -I results/R009-reserve/game/check.py
```

The author ran [the check](check.py) with CPython 3.12.2, standard library
only, about five seconds on one CPU. Assertions passed after correcting the
single-mode expectation above. It checks pure responses and example type
gains, solves the bounded linear programs by enumerating vertices over
rationals, checks the one-reading curve at tenths, and counts histories by
remaining possible modes through 60 readings. It also checks the switch
formula against all live paths and words through six readings. Expected
output follows.

```text
Claim checks passed
Audit minima 67/122 separately, 2/3 jointly. Externalized loss fails at cap 100
One-reading frontier passed at tenths. Hard service reaches 90% at k=29
Live switches <= 0: first k for 90% service = 29
Live switches <= 1: first k for 90% service = 44
Live switches <= 2: first k for 90% service = 58
Live switches <= 5: first k for 90% service = 97
```

These are author calculations and checks on constructed inputs. The general
separation and support arguments are informal. No novelty, deployment
calibration or independent review is claimed. See the [parent study](../README.md)
for the system context and the [project license](../../../LICENSE.md) for reuse.
