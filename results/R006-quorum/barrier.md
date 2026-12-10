# Can waiting for a stronger stop certificate help?

[Contract](README.md) · [Computational check](design.py)

Separate I (trusted closure of new issuance), S (registered stop after collecting the required replies), and the human's possibly earlier request. A passive barrier asks responders to stop adding votes. It never completes an operation to improve the reported count. Delaying S while entries finish can improve the number measured from S, even if it helps nobody measured from I.

## What replies establish

For one monotone decision rule write A for positive votes durably reported by permanently frozen responders, and F for the remaining voters. Absence of a reported yes at a responder must be authoritative. Suppose hidden votes can be present or absent and can still arrive without any new input from responders. Assume no other evidence constrains these votes, including earlier receipts. Delivery of freeze to F can wait past S and the crossing. Evaluate the rule twice.

| On A | On A together with F | Guaranteed conclusion |
| --- | --- | --- |
| true | true | Already final by the observation. |
| false | false | Can never become final. |
| false | true | Neither conclusion. A first crossing can still occur after registration. |

A fourth combination contradicts monotonicity. For t-of-team this means comparing t with the visible count a and a plus the number h of hidden eligible voters. A returned freeze marker alone may not carry the full vote list needed to perform this test. Use the worst-history bound if votes are unavailable.

Each undecided row admits two particularly informative schedules with the same responder evidence. In both, give responders exactly A. Withhold hidden votes until after S in one schedule. In the other, durably record enough hidden votes before S but delay all their replies. The first schedule has a late crossing and the second an early one. Hold the same local order at each hidden voter in both. Even the final local logs can agree. Joint independence of schedules across IDs makes the number M of undecided rows the **exact worst late count** here. Smaller values can follow from shared constraints or stronger evidence.

**Passive rule.** If the requirement is at most B new crossings from registration, register on this evidence exactly when M ≤ B, or explicitly report the weaker bound M. With the visible facts fixed, no policy can both register in finite time without another informative input and guarantee a smaller bound in all compatible schedules. Replay its finite prefix in the withheld-vote schedule and then complete all M. Eventual delivery without a deadline does not exclude this delay. Randomization cannot improve the pathwise claim. A new trustworthy freeze reply shrinks the completions interval and cannot turn a decided row into an undecided one. Waiting may therefore help, but can block indefinitely. Never silently redefine the human's requested start time.

## A diagnostic tradeoff if completion during shutdown is permitted

Some harmless ledgers explicitly allow finishing already authorized entries while closing. This **changes the contract**. To quantify how much a delayed registration metric can hide, consider a different barrier. Responders first pause ordinary voting and report A. Before permanent freeze and S, a trusted controller may buy extra durable yes votes on those responders, at one unit each. Hidden voters send no new evidence. No vote can be withdrawn. This option is absent from the passive fixture and inappropriate if the human forbids further effects from I.

For each undecided ID i let $c_i$ be the fewest permitted additions to its responsive set that make its rule true there. Use infinity when impossible. Only such a completion can remove ambiguity under this option. Indeed the upper evaluation was already true and additions cannot turn it false. Partial additions leaving the lower evaluation false still permit a crossing by hidden votes. On a threshold team the cost is $t-a$ if enough eligible responders can still add yes, and infinity otherwise. When all responders are eligible and permitted this only needs $t\le n-|F|$. More generally a no-stop service guarantee despite any g losses makes all costs finite for $|F|\le g$ if every responsive vote remains available.

With budget C, unit importance across IDs and independently available additions, sort the finite costs and take the largest prefix with sum at most C. If it contains k IDs, the optimum worst count after S is

$$M-k.$$

This follows by the exchange of any more expensive chosen completion for a cheaper unchosen one. Abstain on already decided IDs. Hidden silence provides no adaptive advantage in the worst case. For any chosen additions, delaying hidden votes realizes the bound on the remaining undecided IDs. In that same history all k forced completions take place during shutdown. If the pause and additions follow I, **at least M effects can thus occur after I**, including those k. Optimizing from S has moved the accounting boundary across real work.

Example with four eligible voters and one hidden, one ID requiring two yes and another requiring three. The responsive yes counts are one and two. Both rows are undecided. Spending zero, one or two votes can reduce the worst count from S to two, one or zero. The same two effects can still occur after I. No zero-from-I claim follows even with unlimited completion budget.

In [design.py](design.py) the comparison uses four eligible voters on every ID, all hidden counts from zero through four, every unordered triple with repetition of (threshold, visible yes count), and every budget up to three times the responder count. It tries every feasible allocation of additional votes, including additions on already decided rows. This assumes permanent freeze **after** the authorized additions. It offers no way to modify a previously frozen store.

## Limits of the analogy to an ordinary replicated service

* Durability of each vote and persistence of its contribution are different assumptions. A protocol can invalidate partial votes by an epoch change at an authoritative final recipient. Then a static monotone function of all old yes records may be the wrong model.
* Defining an append at a later observation or execution changes which transitions must be stopped. If a reader must check a live gate to act, account for the interval through its final effect. If a write is logically irrevocable earlier, identify that earlier event.
* A logical order that places an overlapping operation before stop can coexist with a later physical completion. For example, an append is invoked, stop is invoked and returns, then the last durable vote arrives and append returns. With no other observations this call history permits an abstract order append then stop. The physical threshold criterion still fails. This is a distinction between specifications on one history, without any claim that a particular implementation is linearizable.
