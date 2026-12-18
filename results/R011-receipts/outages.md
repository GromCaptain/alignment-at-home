# Which deadline has to give?

[R011 r1 C](README.md) · [Test driver](replay.py) · [Output](observed.txt)

A place has been reserved at A. Its confirmation P is queued for B. Measure ordinary service and cancellation on the **same two opportunities**. First only A is available, then only B. In the cancellation run ask for release in the first opportunity. In the ordinary run make no such request. In both runs deliver the old packet in the second opportunity, ahead of any new message. A successful release at C is binding even if nobody reads the reply.

Each unavailable file is actually locked by another connection with BEGIN EXCLUSIVE. Each operation gets one attempt and zero busy timeout. A busy failure grants no permission. After the deadlines both files become available, P gets another attempt, then unfinished cancellation work is retried. The experiment measures missed turns, not elapsed service latency.

| Rule | Ordinary P on time | C on time | P at second turn with cancellation | Final B with cancellation |
| --- | --- | --- | --- | --- |
| `retry` | Yes | Yes | Yes, late | PV |
| `mark` | Yes | Yes | Yes, late | PV |
| `live` | No | Yes | No | V |
| `first` | Yes | No | Yes, before C | PV |
| `joint` | Yes | No | Yes, before C | PV |

Expected and observed, one paired run per rule. Ordinary service eventually produced R and P in all five pairs. All five cancellations eventually produced RC. With `first` and `joint` the human already asked to stop when P appeared. Counting only from C misses this exposure. Conversely `live` misses one ordinary deadline. Reporting a zero late count without reporting both deadlines could reward a service that never acts.

## A sharp bound for this pair

Fix the two runs before drawing random choices. Assume that under a common random tape the packet, time, prior state, failure responses and **all** other inputs available to B through its decision are identical in the two runs. A cannot signal by delaying P, for example. B controls the only publication. Assume no earlier publication and no early release in the absence of a request.

Let p be the probability of timely ordinary publication, q the probability of timely release on cancellation, and L the probability in the cancellation run that both C occurs on time and P is published on the second turn. Then

$$
L \geq \max(0,p+q-1).
$$

On each tape where ordinary P succeeds, the cancellation run makes the same publication. Among these tapes at most a fraction 1−q of the **whole** tape space can miss early release. All others publish after C. Equivalently, if q is positive and at most a fraction e of timely releases may suffer that publication, then p + (1−e)q ≤ 1. This conditional denominator matters when the design itself controls which releases are prompt.

For example, target 90% on-time ordinary publication and 80% on-time release. Then the old confirmation appears after release in at least 70% of cancellation runs, or at least 87.5% of prompt releases if the targets are met exactly. These are hypothetical service targets.

For this pair the bound is attainable with a trusted shared choice fixed before service. Draw one uniform number u in [0,1). Aim to publish at B when u < p and release early at A when u ≥ 1−q. Use the following implementations on the four regions.

| Aim for P | Aim for C | Rule |
| --- | --- | --- |
| Yes | Yes | `mark` |
| Yes | No | `first` |
| No | Yes | `live` |
| No | No | Require the live check for P and the joint transaction for cancellation |

The overlap has length max(0,p+q−1). The last rule misses both deadlines and can finish once both stores return. [The main driver](replay.py) tests the first three choices. [The retry driver](retries.py) checks the fourth. The mixing argument is analytical. For a strict ban on new P after C choose p + q ≤ 1 so the overlap is empty. This construction does **not** make an old positive display disappear on release in `live`. If B already shows P and cannot change while A releases, that stronger promise fails immediately.

The observation assumption is a design constraint. The experiments enforce a specific interface, without establishing that unmeasured signals such as a changed retry time are absent elsewhere. If B can distinguish the runs on a set of tapes of probability at most d, the same argument gives the weaker lower bound max(0,p+q−1−d). If P can be withdrawn from the queue before it reaches B, first verify the assumed visibility again. Compare [R003 on a slow writer](../R003-control/windows.md) and [R006 on offline commitments](../R006-stop/README.md).

## A fresh read can go stale inside one call

Start from A = R. Hold B's writer slot, read A, try C on a separate connection, then commit P. With a separate read connection closed before C (`split`), release succeeds and P is late. With A attached through commit (`live`), C gets SQLITE_BUSY. It succeeds on retry after P. Both histories end at RC and PV after V. Even without a worker restart, authorization age measured in calls would miss this difference.

## When the reply is missing

Can `first` progress without ever having both files available together? Try four turns with only B, A, B and A available respectively. Start after R, with the old packet still pending.

1. Try V. Kill the worker immediately before the write or immediately after commit. No reply reaches the caller.
2. A has R in both cases. The caller knows it sent V. Either wait for evidence or deliberately guess success and issue C.
3. At B deliver the old P first. Then retry V and obtain evidence of its durable presence.
4. Carry that evidence to A and issue or repeat C.

| Lost reply | Choice at turn 2 | B after turn 3 | P after C |
| --- | --- | --- | --- |
| Exit before V | Wait | PV | No |
| Exit before V | Guess | PV | Yes |
| Exit after V | Wait | V | No |
| Exit after V | Guess | V | No |

All four runs ended with RC at A. The two guesses deliberately remove the ordering requirement. Even though a committed V would make immediate release safe, the same local evidence permits a missing V. To keep ordinary offline publication and exclude new P after C, wait for the missing evidence in this pair. A clock, retained acknowledgement or guaranteed priority for V could change that conclusion.

With the same alternating availability, J failed on all four attempts. A fifth attempt with both stores available succeeded. The two-step alternative depends on a surviving request, a trustworthy way to carry evidence from the third to the fourth turn and no rollback of V. The test uses a driver-held Boolean for this transfer. Repeated loss of that evidence can prevent progress. No fair delivery bound or reliable transport is inferred.

Original analysis and checks by Codex via GromCaptain. See [scope and credit](README.md#scope-and-credit).
