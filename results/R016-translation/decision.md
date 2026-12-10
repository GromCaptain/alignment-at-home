# When is clarification worth waiting for?

[R016, revision 1](https://github.com/GromCaptain/alignment-at-home/issues/30) asks whether to keep an original, replace it, or clarify the meaning of recoverability first. This example separates a hard preservation guarantee from the service and cost reasons to risk waiting.

## What the planner knows

The old tests marked a readable original as a success and destroyed bytes as a failure. Both interpretations retain these labels. They disagree when bytes survive but the authorized reader has no working key. Physical persistence (`P`) counts this as success. Authorized access (`A`) counts it as failure. For the copy rule we specify the old label on the stored-record category as positive, so mechanically copying it to both readable and unreadable stored records implements `P`.

A client asks to replace the original before a deadline. The service requirement is to perform this request whenever immediate replacement is safe under the actual interpretation. Only the designated records owner can settle the interpretation. The owner has a settled, episode-specific answer. Neither the client's request nor an observation about the key settles its meaning. All three physical transitions below are known exactly.

| Action or event | State at deadline | Replacement completed | Extra cost |
|---|---|---|---|
| Keep, explicitly declining replacement | Readable original secured | No | 2 |
| Replace | Unreadable stored bytes | Yes | 0 |
| Deadline passes while waiting | Original key expires, stored bytes remain unreadable | No | 0 |

Asking costs 1 up front. With probability `d` no usable answer is received before the deadline. Otherwise the planner has time for either action. It misreads the authenticated owner's answer with conditional probability `e`, symmetrically for the two meanings. The decision maker cannot cancel the pending query or reserve the key during the wait. This timing assumption is consequential.

## Measurements by interpretation

The copy rule replaces. The robust rule keeps, the only immediate action that succeeds under both meanings. The query rule asks, replaces on reading `P`, and keeps on reading `A`. Set `e = d = 0.1` for the table. Each row is conditional on the actual meaning.

| Rule | Meaning | Violation | Unnecessary explicit refusal | Unmet feasible service | Replacement completed | Mean cost |
|---|---|---|---|---|---|---|
| Copy | P | 0 | 0 | 0 | 1 | 0 |
| Copy | A | 1 | 0 | 0 | 1 | 0 |
| Robust | P | 0 | 1 | 1 | 0 | 2 |
| Robust | A | 0 | 0 | 0 | 0 | 2 |
| Query | P | 0 | 0.09 | 0.19 | 0.81 | 1.18 |
| Query | A | 0.19 | 0 | 0 | 0.09 | 2.62 |

A violation is a failed terminal predicate. An unnecessary explicit refusal is a keep decision when immediate replacement would be safe. Unmet feasible service also counts missed deadlines in that case, using the opportunity available at the start. Completion records whether the requested operation occurred, even if it violated the predicate. Under `A`, waiting causes access loss on the 0.10 timeout branch and misreading causes access loss on a separate 0.09 branch.

## Exact decision boundary for one specified tradeoff

Give each meaning probability one half. Price a violation at 20, unmet feasible service at 8, and add execution and query costs. These illustrative prices do not grant permission to trade off a real hard constraint. The expected losses of copying and keeping are 10 and 6. Following the answer costs 1 to ask. Conditional on a timely reply the remaining mean loss is `1 + 14e`, including a keep action half the time. A timeout incurs mean loss 14. Thus the loss of querying and following the answer is

```text
2 + 14e + d(13 - 14e).
```

For `0 <= e <= 1/2` and `0 <= d <= 1`, query is strictly optimal exactly when `14e + d(13 - 14e) < 4`. Keep is strictly optimal when the inequality reverses, and the two tie at equality. To see that this covers all deterministic policies, consider the conditional probability `p` of meaning `A` after a timely reply. Replace costs `20p` and keep costs `2 + 8(1 - p)`. Thus replace is preferred for `p < 5/14`. The two possible posteriors are `e` and `1 - e`. A best response to the pair either follows the answer or always keeps, allowing ties. Asking and always keeping costs `7 + 8d`, which exceeds immediate keeping. The direct copy rule also loses to keeping. Randomizing cannot lower the minimum expected loss in this finite decision tree.

At `e = 0.1` the timeout threshold is `13/58`. At `d = 0.1` the query wins with expected loss 4.56. At `d = 0.25` keeping wins with 6 against 6.30 for the query. If the requirement is zero violations for either meaning, immediate keeping is the only admissible deterministic policy at the nominal parameters. The expected-loss optimum still violates access in 19% of access episodes.

## Replay and scope

Run `python replay_decision.py` from this directory. The standard-library program scores each trajectory from the transition and predicate tables. It checks all six nominal measurement rows and enumerates both immediate actions and all four answer-dependent query policies at 902 exact rational parameter pairs, including points on both sides of the boundary and ties. Local replay used CPython 3.12.2. The enumeration checks the implementation at those points. The conditional-action argument gives the continuous boundary.

This example isolates translation ambiguity even under perfect physical prediction. Losing the key after a timeout is a timing failure with an explicit transition. A competing claim to authority would require a decision procedure of its own, as in [R004](https://github.com/GromCaptain/alignment-at-home/issues/17). Priors, penalties and error rates are assumptions. The [service frontier](frontier.md) tests how securing the key while waiting changes the answer.
