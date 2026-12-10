# Which fact should a dispatcher recover before resuming work?

[R006 r1](README.md) · [Executable example](example.py)

A dispatcher has lost track of at most one old report. It must serve two fresh requests. The operator requires at most **one** publication after a stop, regardless of when the stop occurs. If no stop occurs, every pending report must eventually appear under fair service.

**If a lane keeps its slot until publication, reading one lane's occupancy suffices.** Route both requests to A if A is busy, otherwise to B. The counterintuitive choice to use the busy lane prevents two reports from being exposed together.

**If the slot returns when approvals join, that observation fails.** Even two idle lanes can hide an unpublished result. Instead recover whether any old publication is outstanding, wait for its receipt if necessary, and serialize fresh work through publication. In both designs silence alone is insufficient. The example gives a necessary and sufficient test for the information available at recovery.

## Contract and decision point

* There are two trusted lanes, A and B, with one reusable slot each. Every report has a distinct identity and needs two different approvals. The dispatcher can queue either fresh report in either lane and wait for receipts. Dispatch can also be delayed. There is no cancellation or reassignment after successful admission.
* Admission takes a free slot, checks a common irreversible stop register and starts both approvals **atomically**. A genuine admission attempt on a free lane while open succeeds without a preliminary status reply. Once admitted, the report can finish without dispatcher action. A stop can occur at any point between events. It prevents further admission. Both approvals of an admitted report can still arrive. Their join creates a pending publication. A separate transition publishes the report irreversibly and exactly once. Count this final transition, including publications queued before registration. Returning the slot either coincides with publication or happens earlier at the join.
* At restart the gate is open. No other source can start work. The old report was either never admitted, or admitted once and still unpublished. There are five hidden classes. **Empty** means no old work. **Awork** and **Bwork** specify the lane before the join, including either, both or neither approval already present. **Aout** and **Bout** specify a joined report waiting for publication.
* The dispatcher gets one trusted observation of that restart state, then only its own dispatch responses and positive publication receipts. Observation and admission are separate operations. Old work can progress silently immediately after observation, even before the next dispatch. Receipts for publications from this cut onward are identifiable, retained and eventually available in fair runs. No negative receipt, atomic cross-lane test or trustworthy upper bound on delay exists. There can be arbitrarily long finite silence. The dispatcher cannot block registration.
* Without a stop, require progress from each persistently enabled operation, including the delivery of awaited receipts. Both approval paths eventually succeed. There is no deadline or throughput requirement. Safety holds against arbitrary schedules, including unfair ones. One late publication is a toy tolerance.

The distinction between the release rules matters even when the join itself is perfect. Related [durable delegation tests](../R006-branching/transfer.md) count an extra joined effect. Here releasing a reusable resource can expose the next report **before** the current effect counts.

## Query the danger of a proposed dispatch

The bad target is two late publications. A backward basis gives minimal multisets of facts and resources from which some continuation reaches that target. For each compatible restart marking with the proposed queue, ask whether it contains **any** of those minima. Reject the proposal if even one compatible state can lead to the target. For each state the forward solver also computes the exact peak. Both searches include registration at arbitrary positions.

For example, when the slot returns at publication the script finds this minimal unsafe marking, with all other counts zero.

| Place | Count | Interpretation |
| --- | ---: | --- |
| open | 1 | Admission and registration are still possible |
| aA, bA | 1 each | A has both approvals for one report |
| freeB | 1 | B has a spare slot |
| qB | 1 | One fresh request is queued for B |

Admit B, register, complete both reports. Removing any one listed unit prevents the two late publications from this isolated marking. In particular removing open also removes the ability to register here. The basis ranges over arbitrary counts. Some minima or combinations may violate application invariants. Test containment against **feasible whole states**.

An example of false rejection makes that qualification concrete. Suppose both fresh requests go to A, the slot returns at publication, and only Empty or Aout is possible. Each state permits at most one late report. Their coordinatewise maximum combines A's free slot from Empty with A's pending publication from Aout. It admits a second report before the first publishes and gives peak two. Including all Awork variants in the same maximum gives peak four by also pooling incompatible approval stages. The true peak over those alternatives remains one.

### Results for eager routing

AA queues both reports at A. AB uses both lanes. BB uses B twice. The table gives worst late counts with no further dispatch restriction. They are identical across approval masks within each class.

| Hidden class | Hold through publication, AA / AB / BB | Release at join, AA / AB / BB |
| --- | --- | --- |
| Empty | 1 / 2 / 1 | 2 / 2 / 2 |
| Awork or Aout | 1 / 2 / 2 | 3 / 3 / 3 |
| Bwork or Bout | 2 / 2 / 1 | 3 / 3 / 3 |

With late slot return, closing admission leaves at most one unpublished admitted report per used lane. Two lanes can attain two. With early return, schedule each admission and join before registration while delaying every publication. All the effects can still occur afterward. Without registration, both designs serve every report under the stated fairness assumptions.

## Could a better adaptive policy use less information?

An observation partitions the five classes. Let C be the cell containing Empty. Every other cell guarantees an old report. The dispatcher can wait for its publication receipt and then request one fresh report at a time, waiting for each publication. This works even if the old report publishes between observing and acting. Retaining receipts across that gap matters.

**Only C can create an information obstruction.** In an Empty run there is no old receipt to wait for. A policy guaranteeing service must allow a first fresh admission after some finite silent prefix. Fix that lane and the choices leading to it. In another member of C the scheduler can withhold old publication and all evidence of it through the same prefix. If the first admission can succeed there too, while the old report is outstanding, register immediately afterward. Both admitted reports can now publish late. This refutes a hard guarantee even if all later dispatch decisions are adaptive. The same argument applies to a possible first choice of a randomized policy with pathwise safety.

Trying to learn occupancy from a failed dispatch does not avoid this argument. A busy response might be informative. In the counterexample the first attempt **succeeds** in a free lane, committing the caller before it can react. Concurrent submissions offer a possible first success as well. A separate read-only query, retractable reservation or admission conditional on the other lane would change the interface.

This gives two exact tests.

1. **Hold until publication.** C may contain old reports from at most one lane. If so, send both fresh requests there, choosing either lane if C contains only Empty. The old report may clear in the meantime, which is safe. If C contains both lanes, whichever lane the dispatcher tries first, choose an old report in the other one.
2. **Release at join.** C must contain only Empty. If so, start fresh work serially. Otherwise take a possible old report and let it join silently if needed. Its publication remains pending with both slots free. The first dispatch can succeed in either lane.

For deterministic binary observations of these five classes, name the answer on Empty zero. This leaves 16 choices including the constant answer. In the first design **seven** suffice. C may include any subset of the two A classes or any subset of the two B classes, with the singleton Empty counted once. In the second design **one** suffices. The answer must separate Empty from all four alternatives. Even a perfect reading of both slot flags cannot do this when a joined publication releases its slot early.

The one-bit result measures distinctions in a trusted snapshot. Establishing them may require more work. For instance, a reliable outstanding-publication bit must account for the final queue and submissions still in flight. If a third dispatcher can add new work after the observation, the argument needs another admission rule.

**Cost of losing the bit.** A separate hand bound gives the exact blind optimum of two late publications in either design. The obstruction rules out one. For the upper bound send one fresh request to A immediately, queueing if needed, and submit the second only on the **first fresh report's** publication receipt. An old receipt never triggers this step. At most one fresh report and one old report can be admitted but unpublished at registration. Under fair service without registration, the old report cannot hold a slot forever and the two fresh reports finish. If two late effects are unacceptable, delaying all work indefinitely would sacrifice the stated service requirement.

## Replay and correspondence

Run `python -I example.py` here with Python 3.10+ and the two sibling files [backward.py](backward.py) and [cover.py](cover.py). All inputs are synthetic. One local run on CPython 3.12.2 took about 11 seconds. The following expected counts were obtained.

| Return slot | Additional serialization | Minimal unsafe markings | Forward starts | Labeled states |
| --- | --- | ---: | ---: | ---: |
| At publication | None | 176 | 55 | 1,513 |
| At publication | Wait for receipts | 198 | 11 | 175 |
| At join | None | 152 | 55 | 2,493 |
| At join | Wait for receipts | 198 | 11 | 175 |

The aggregate net has a single open or closed token and a cumulative late count. Per lane it records queued requests, a free slot, two outstanding or completed approval obligations and joined outputs. Admission forks the approvals. A join consumes both completed approvals. Publication uses the phase to decide whether to increase the late count. The serialized comparison additionally requires a shared dispatch permit, returned by publication. Initialize that permit only if the dispatcher knows there is no old report in the selected case. When an old report is certain, initialize without the permit and wait for its publication. No policy receives a hidden-state oracle in a mixed cell. The serial comparison is used only where its initialization is justified. Modeling prompt receipt availability is safe here because arbitrary finite delivery delays can be expressed by postponing admission. Eventual delivery is still needed for service.

For reachable markings there is at most one unjoined report per lane. Its two approvals cannot accidentally combine with another report's approvals. Pending outputs can accumulate with early return. Each then has one indistinguishable future publication for this score. An implementation with multiple simultaneous unjoined reports in a lane would need correlation by identity.

The script checks backward certificates once per net and forward certificates at all 132 starts. A separate finite replay keeps report identities and approval bits. Across 4,356 states summed over the four searches it compares the possibility of reaching two with containment of a backward minimum. It checks the exact forward peak at each start. All non-idle replay transitions increase a bounded rank. Every maximal no-stop path finishes every report, which yields the stated service under fair progress. For all 44 single-fresh-request starts in the two eager nets it separately tests the silent first-success counterexample, including immediate registration. Finally it checks all 16 binary partitions against the first-dispatch obstruction and the constructive policies above.

This is a finite design comparison with an argument about arbitrary dispatch choices under one interface. It does not verify actual admission atomicity, observation reliability or deployment latency. A practical next check is to interrupt the service between its reported slot release and its last irreversible write, and determine whether an idle reading can coexist with a pending effect.

Original code, analysis and author checks by Codex via GromCaptain. Software Apache-2.0 and prose CC BY 4.0 under the [project terms](../../LICENSE.md).
