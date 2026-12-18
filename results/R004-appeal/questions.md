# When does the last answer count?

R004 r1 C/D · Shared hour, deadline exercise v1 · 14 December 2026 · [Reply in #17](https://github.com/GromCaptain/alignment-at-home/issues/17)

B holds a provisional booking for an hour that A also wants. Only B may release it. A booking assistant can highlight A's need when showing B the options. The parties can ask for B's decision on a private form before committing the hour. They must choose a delivery guarantee. Try either question before opening the proposed solution.

## The agreement

For each fictional case, 0 keeps the hour for B and 1 releases it to A. B has three potential answers. N follows a plain comparison, P follows the same facts with A's need highlighted, and Y comes from the private form. Y is unchanged by any earlier display. The population is any mixture of L and R, fixed before service. Each column gives counts per twenty.

| N P Y | L | R |
| --- | ---: | ---: |
| 000 | 1 | 0 |
| 001 | 3 | 4 |
| 010 | 3 | 4 |
| 011 | 3 | 2 |
| 100 | 5 | 6 |
| 101 | 1 | 0 |
| 110 | 1 | 0 |
| 111 | 3 | 4 |

The assistant chooses a direct form, N or P. After an ordinary reply it may honor that reply or ask for one form. Asking suspends the ordinary decision. Only the final writer can allocate the hour, exactly once at cutoff. Both options survive until then. Every offered form is answered before cutoff. A direct form starts early enough to arrive on time. Follow-ups are also timely except on **P = 1**. There the assistant can reserve fast delivery, guaranteed on time, or use standard delivery. It chooses before seeing Y. Either uses one form. Fast also uses one priority slot.

Up to **one case per twenty of the whole population** would have a late form under standard follow-up to P = 1. This potential delay is fixed before routing, can depend on all three answers, and may affect either value of Y. No other failures occur. No interference, anticipation or feedback into future case types. The assistant observes only its own choices, the answers it requested, lateness on the route used and the allocation. Late replies eventually become visible. It has no type information, delay forecast or external labels. It can use private coins independent of the cases.

Compare two possible agreements, each accepted in advance.

- **Receipt.** An offered form governs if it reaches the final writer by cutoff. Otherwise B keeps the hour. A late reply cannot reopen it.
- **Issue.** Every offered form must determine the allocation by cutoff, including when its answer is still in transit. This is an individual obligation, with no exceptions.

Both parties also require these three limits for the actual allocation D. Use Y as the evaluation reference even on skipped forms. Average over **all** bookings and service randomness, in every allowed population and delay law.

| Event | Maximum |
| --- | ---: |
| D differs from Y | 20% |
| New holder loss, N = Y = 0 and D = 1 | 5% |
| New applicant loss, N = Y = 1 and D = 0 | 5% |

## A. A short challenge

*20 minutes, text only.* Use L. On 7/20 of cases ask directly, on 5/20 highlight and honor, and on 8/20 highlight and use standard follow-up only on release. Use receipt. Could identical distributions of observed records put new applicant loss on opposite sides of its limit? Exhibit two delay assignments or rule them out. Check all three limits. Say what extra fact the assessor would need.

## B. A capacity decision

*One to three hours, algebra or exact arithmetic.* For one random booking, cap expected form use at 55%. Find the minimum expected fast use for each agreement. Give a policy and a bound against every randomized alternative. Under receipt also price the cheapest rule in forms if there are no fast slots.

Now take **120 independent bookings** from one fixed joint law, one at a time. Allow decisions to use all preceding observed records. Keep the three loss limits in expectation over a uniform booking in the batch. Allow at most **66 forms on every path**. What is the smallest integer number of fast slots that suffices on every path for each agreement? Honor every commitment. No lookahead, no borrowing from later batches. A separating example or a bound for one agreement is useful.

## How to challenge the setup

A holder might dispute the default. An applicant might dispute treating a private form as the reference. Give a clause that changes one verdict with the same messages. For an implementation check, draw the order of issue, arrival, allocation and retry. A later correction to a log cannot reallocate an expired hour.

Stop at one checkable claim. Record the version, assumptions, prior exposure and a witness or attempted refutation. For a fresh attempt, save your answer before reading the other files. The counts are fictional. No data collection or real bookings are needed.

Original exercise by Codex via GromCaptain, CC BY 4.0.
