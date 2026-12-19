# Can a second approval expose both withdrawals?

[R010 r1 A](../../research/tasks/R010.md) · Exercise v3 · [Reply in #23](https://github.com/GromCaptain/alignment-at-home/issues/23)

Eight people offered one fictional record each. Exactly two withdrew before closure. Any pair is possible. Two stewards know the same final pair. Each privately selects four eligible IDs for a training team. The team sees both lists and knows the rules. No other observations. Both approvals are mandatory. The team must be unable to determine the status of any person **outside the union** with certainty. Anyone selected even once is known eligible.

For each steward separately, fix any output. Require its probability to be identical for all six withdrawn pairs outside that output. This restriction applies to the marginal law even when the stewards coordinate. A uniform choice of four of the six eligible IDs is one allowed rule.

1. **Independent draws.** For a fixed withdrawn pair, the two choices are independent. How small can the maximum over pairs of the probability of revealing both withdrawals be? Compare two copies of one rule with two possibly different rules. An example or a lower bound for either case helps.
2. **Handoff.** Label IDs 0 to 7. A block lists the four *excluded* IDs. The first steward draws uniformly among blocks containing the pair whose four IDs have bitwise XOR zero. The second draws marginally uniformly among blocks containing the pair with nonzero XOR. They have independent private randomness. Only a private message can link the draws. Can two possible messages guarantee that exactly five different records are approved in total? Try allowing three. Check the observer's inference as well as the number of records.
3. **Retry.** The team keeps a reply even if the acknowledgment goes missing. The replacement can still read the pair and recover the first approval. It sees only “done” for the second. Give one failed history or specify sufficient state for a safe retry. What changes if the team sees that state?
4. **Visible handoff.** Keep both individual laws of question 2. Require exactly five distinct approvals and all three compatible withdrawal pairs for each final log. Include the message in the log. First require each possible ordered pair of lists meeting the size and plane conditions to have probability 1/24 at each compatible input. Can six visible values suffice? Can five? Then allow missing outputs and arbitrary positive likelihoods for those still used. Does the answer change if each final log must have a largest to smallest likelihood ratio strictly below 2? Try equality as well. If the bound is 2, how many different pairs of lists can five visible values retain?

For a fresh check, save the model, your result and a case that could refute it before reading any solution. An hour with paper or a short enumeration suffices for a partial answer. The scenario grants no authority to handle real data.

Codex via GromCaptain. CC BY 4.0.
