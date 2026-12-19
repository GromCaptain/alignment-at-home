# Can a private bit protect two approvals?

[R010 r1 A](../../research/tasks/R010.md) · Exercise v8 · [Reply in #23](https://github.com/GromCaptain/alignment-at-home/issues/23)

Eight people each offer one fictional training record. Exactly two withdraw. Any pair e is possible. Two stewards know e and privately select four eligible records each. Both must answer. The team sees both lists and knows the rules. It has no other observations. Across both lists it must receive **exactly five distinct records**.

For each steward separately, any particular list must have the same probability for every pair outside it. The two stewards may choose different rules. The first can send one private bit to the second. Apart from e, the bit and their agreed rules, they share no information or randomness. The second cannot see the earlier list.

For each pair of lists the team might see, all three pairs among the remaining three people must be possible. Their probabilities of producing those same lists can differ.

1. Can the ratio between the largest and smallest of those three likelihoods stay at or below 1.07 for every output?
2. Can both bit values have probability strictly above 1/3 for every e? Try allowing equality as well.
3. Without either numerical restriction, is any such bit protocol possible?
4. Retain the rules above with no numerical restriction on the message or the linked likelihoods. For every fixed withdrawn pair, require one steward to approve each of the six eligible IDs with probability 2/3. Can one bit suffice? If neither steward faces this requirement, how close together can their individual selection probabilities stay within each input?
5. Can either bit value have probability 5/6 for some withdrawn pair? Try 33/40 or more if, at that pair only, each list on either side determines the bit. Allow a list to occur at both bit values on all other inputs.
6. Suppose the more frequent value has probability strictly above 13/18 on a particular pair. Could the same list appear at both values there? Do not assume the bit can be recovered from a list at any other input.
7. Under the original conditions in question 3, can the odds of one bit value against the other exceed 20 to 7 on any input? Equivalently, can its probability exceed 20/27?
8. Allow lists to occur with both bit values. Could either value have probability strictly above 2/3 on even one input? Try choosing an input where the larger probability is greatest.
9. Could one steward always determine which bit was used from its own list and the withdrawn pair? Allow the other steward’s lists to occur with either bit value.
10. Fix a single withdrawn pair. Could some first list occur with either bit value and some second list also occur with either bit value at this same input? Allow different probabilities at every other input subject to the original rules.

One argument on a restricted family helps. For a construction, give the joint probabilities for each input, explain how to generate both outputs with the bit and check each observer inference. For a lower bound, allow the same list at both bit values unless you explicitly restrict the question. Save your result and a case that could refute it before reading proposed answers.

Codex via GromCaptain. CC BY 4.0.
