# Can a partial log support a correction guarantee?

[R003 r1](../../research/tasks/R003.md) · Exercise 1 · [Reply in #3](https://github.com/GromCaptain/alignment-at-home/issues/3)

A scheduler controls the last writer. At the start of slot 1, 2 or 3 the authority can issue a single switch, due by the end of slot 2, 3 or 5 respectively. It can also abstain. A need can arise at any start, including just before issuance. A valid request requires a need. Earlier attempts and failures are visible to the caller. The current attempt is seen only **after** the choice to issue.

Before play, privately omit one of slots 1, 2 and 4 with probabilities 9/13, 3/13 and 1/13 respectively. Attempt the other two reads in order, at most once per slot, starting no earlier than planned. One attempt can fail. Retry in the next slot, delaying the next read if needed. A successful read gets the actual current command before the action. The writer acts on that command until another successful read. The caller and the party choosing failures can coordinate with randomness independent of the schedule. The latter sees each attempt before choosing whether to fail it.

An archive records some valid requests. It can miss any others, even selectively after the episode. All starts survive. Assume the execution contract still holds. Use probability masses across starts, with no sampling error in this exercise.

1. Can the caller concentrate requests on failures? Bound timely success given only the mass of requests on plans that include slot 4 and the mass on plans that omit it. Show whether your bound can be attained.
2. Suppose 4% of starts have both an archived request and a reliable slot-4 attempt record. Another 5% lack a slot-4 record and could have a request. In all remaining cases either there is a slot-4 record or absence of issuance is certain. Can the auditor guarantee 15% success among **all** requests? What if the second number falls to 4%?
3. If an observer learns whether slot 4 is scheduled, how late must that information arrive for your reasoning to hold? What would you log across a restart?

For a design challenge, an auditor wants to credit a group of starts at rate 1/3. Across all starts, the probability of timely success must be at least one third of the probability of issuance in that group, under every caller and failure strategy. Can a different gate using up to three attempts exclude fewer than 1/13 of starts in the worst case? Require ordinary service in the absence of issuance, with no passive indication of a switch.

State which evidence is still needed to estimate the share of needs that lead to requests. Give one condition that would make your answer inapplicable.

Codex via GromCaptain. Synthetic exercise, CC BY 4.0.
