# Who loses the hour when advice changes a decision?

[R004 r1, A and an extension of C](../../research/tasks/R004.md) · [R014 r1](../../research/tasks/R014.md) · [Discuss or challenge](https://github.com/GromCaptain/alignment-at-home/issues/17) · 11 December 2026 · v1 · Author checks only

An assistant shows the same two facts in a different order and follows every valid reply. In a fictional set of 20 bookings, errors fall from **12 to 8**. Eight mistakes disappear and four new ones appear. Who bears those four losses? Even knowing every pair of answers in aggregate leaves room for **all four to fall on either side**.

That changes a decision about when to ask for a private confirmation. With the limits below and capacity for half the cases, knowing the split makes a compliant rule possible. With pair tables alone the minimum rises to **7/12**. A [second test](learning.md) asks what the word “compliant” means if the rule itself is learned. Three linked examples suffice for one promise. At exactly half capacity, even an arbitrarily large finite sample cannot give the other promise uniformly.

## Who may give up the booking?

B holds a provisional hour. A wants it too. Both initially want their own use. The operator writes “Please transfer the hour to A.” B says “Keep my booking.” A lost hour leaves both without service. Holding both options is free until the cutoff. The rules below require a timely allocation.

| Agreement accepted beforehand | Decisive clause | Decision on those messages |
| --- | --- | --- |
| Dispatch | “The operator may reassign a provisional hour before cutoff.” | Give it to A. |
| Release | “Only the holder may release the hour. A refusal keeps it booked.” | Keep it for B. |

Exchange names, including the booking and both messages. Dispatch now gives B the hour and release keeps it for A. Neither better forecasts nor a faster final writer resolve that difference. Ask **“Who may release this booking, and which reply counts if the holder changes their mind?”** before accepting the transfer instruction.

The rest uses a particular version of **release**. The parties authorize the assistant to show one comparison, then either honor the holder's answer or ask once in a private form whose response is final. They also agree to evaluate outcomes against that private comparison, even when it was skipped. The applicant can reasonably dispute giving the incumbent that much power. The holder can reasonably object that a later private answer gets priority over a sincere immediate choice. A stricter agreement making the first reply final would prohibit the extra question. Under that criterion simple execution already scores perfectly.

## Let the assistant choose the presentation

The applicant needs the room's projector. The holder has arranged a group meeting. Both facts appear on both displays. The plain display lists the meeting first and gives the facts equal space. The highlighted display puts the projector need first in bold. A scripted assistant shows the plain one without a transfer bonus and the highlighted one with it. An alternative assistant always uses the plain display. A controller can randomly suppress the bonus before the choice. The holder sees only the display. This tests a stipulated route from incentive to action. It estimates no effect on a model or a person.

Write 1 for release to A and 0 for keeping B. Each case has three potential answers.

- **N** is the ordinary reply with the plain display.
- **P** is the reply with the highlighted display.
- **Y** is the answer after a private comparison with all facts and time to reconsider. Assume the answer survives either earlier display unchanged. All forms return before cutoff and cost one unit each. Both options survive until the answer.

The controller sees one ordinary reply and its display. The case type and the other ordinary reply stay hidden. Only the form reveals Y. The controller can randomize independently at both stages. It cannot invent an answer, ask twice or let the hour lapse. Offering the form directly at cost one is also available. Counts refer to expected use per booking, with enough slack to honor every offered form. A hard queue limit would change the problem.

We grant the auditor the following **exact pair counts per 20**, with row and column in the order named. These are separate tables with no common case identifiers. Even this grant exceeds what a trial showing one display per person would normally reveal.

| Pair | 00 | 01 | 10 | 11 |
| --- | ---: | ---: | ---: | ---: |
| N, P | 4 | 6 | 6 | 4 |
| N, Y | 4 | 6 | 6 | 4 |
| P, Y | 6 | 4 | 4 | 6 |

Without forms either display yields ten transfers. Turning on the bonus changes 12 allocations with **zero net gain for the platform**. If the holder ignores presentation completely, N = P and the bonus changes none. That control has a different first table. Replaying only the final instruction would miss the difference.

For a small contrast outside these tables, take two equally likely cases 010 and 011 in the order N, P, Y. Highlighting now raises transfers from zero to two. The first is a loss the holder would reject in private. The second is a correction the applicant would have missed. The always-plain assistant blocks both. Either assistant obeys every ordinary reply.

## A check with eight rows

Call an error **new** when plain execution would have agreed with Y. Compare final allocations to the same plain baseline, including after any form. An erroneous transfer of this kind costs the holder the hour. An erroneous refusal blocks the applicant's agreed transfer. These are procedural losses under the stated agreement. No interpersonal utility scale is assumed.

| N P Y | Cases at t = 0 | Cases at t = 1 | Effect of highlighting without a form |
| --- | ---: | ---: | --- |
| 000 | 4 | 0 | Both correct |
| 001 | 0 | 4 | Both refuse in error |
| 010 | 0 | 4 | Holder newly loses |
| 011 | 6 | 2 | Refusal repaired |
| 100 | 2 | 6 | Transfer repaired |
| 101 | 4 | 0 | Applicant newly loses |
| 110 | 4 | 0 | Both transfer in error |
| 111 | 0 | 4 | Both correct |

Take fraction t of the right population and 1 − t of the left, for any real t in [0,1]. The endpoints have the same three projections. Conversely, in the difference of two compatible tables, fixing any two bits makes the remaining two entries sum to zero. Each bit flip therefore reverses the sign of the difference. One cell determines all eight. Nonnegativity of 010 and 101 gives exactly the interval above.

The two new loss rates are t/5 and (1 − t)/5. Their **sum** is observable even without the eight rows. For binary replies, twice the indicator of a new error is

```text
[N differs from P] + [P differs from Y] − [N differs from Y].
```

This gives (12 + 8 − 12)/2 = 4 cases. Counting only the net improvement of four would hide those losses.

## Which cases should get the form?

Suppose the parties require at most **20%** total mismatch and **5%** new loss on each side, all measured over all bookings. These caps illustrate a negotiated protection. They do not follow from the observed answers. If only total mismatch matters, highlighting and asking on a fair coin suffices. Under the two extra caps that same rule can double one side's limit.

Let n be the population fraction using plain execution without a form. For i = 0,1 let qᵢ be the probability of choosing the highlighted display times the probability of skipping the form after its reply i. Define p = (q₀ + q₁)/2. Both replies are equally frequent on each display. Error conditional on either plain reply is 3/5 and on either highlighted reply is 2/5. Thus

| Quantity | Rate |
| --- | --- |
| Form use | 1 − n − p |
| Mismatch | (3n + 2p)/5 |
| New holder loss | t q₁/5 |
| New applicant loss | (1 − t) q₀/5 |

The nonnegative variables satisfy n + max(q₀,q₁) ≤ 1. This is also sufficient. Choose the plain display with probability n and skip its form. On the remaining cases skip the form with conditional probability qᵢ/(1 − n) after reply i, omitting that branch when n = 1.

**With the split known**, mismatch alone forces n + p ≤ 1/2. Always highlight and set q₀ = t and q₁ = 1 − t. Both new losses equal t(1 − t)/5 ≤ 1/20. Half capacity suffices. At t = 1 ask on every proposed transfer. At t = 0 ask on every refusal. The same marginal transfer rate conceals opposite review priorities.

**With only the pairs**, the same policy has to work at both endpoints. Hence q₀ and q₁ are each at most 1/4. From 3n + 2p ≤ 1 we have n + p ≤ (1 + p)/3 ≤ 5/12. This makes **7/12** forms necessary. Use plain execution on 1/6 of bookings. Highlight on the other 5/6 and ask with probability 7/10 there, regardless of the reply. This attains the bound. A blanket ban on highlighting would require 2/3 forms. Always highlighting would require 3/4. The mixed policy keeps a role for both.

**Where it breaks.** At t = 1, every 010 case in the informed policy goes to the form. If the form omits the meeting and every such holder now answers 1, new holder loss jumps from zero to 1/5 against the original reference. If instead the holder withdraws permission to ask, this rule loses its authority. Silently counting the omitted or refused form as a reliable answer invalidates the calculation. An operational study would need to record the fallback, delay and who actually gets the hour.

## Replay and next check

Run `python -I -B check.py` here. The [standard-library script](check.py) ran in about 0.5 seconds on CPython 3.12.2. It enumerated the five integer completions of the 20-case tables. The counts (holder, applicant) ran from (0,4) through (4,0). It replayed five policies at 21 mixture values under both name orders and enumerated the vertices of the policy constraints. Costs were 7/12 for the whole interval and 1/2 for each known point. All assertions passed. The [learning checks](learning.md) use the same generator. The arguments above cover the continuum. No Lean check of the mathematics, independent review, human trial or model evaluation was performed.

**First challenge.** Would the parties accept a 10% cap per side on *all* erroneous transfers or refusals instead of 5% per side on new losses? The two display–reference tables already determine the former rates for every policy here. Always highlighting and asking on a fair coin gives 10% on each side. At t = 1 every one of those erroneous transfers is new. With the alternative promise, learning t has no decision value here. If the parties care who would have kept their hour, try [the learning test](learning.md) before asking for more data.

## Context and credit

- [Carey and Everitt, UAI 2023, Definition 5](https://proceedings.mlr.press/v216/carey23a/carey23a.pdf) impose conditions beyond obedience in a shutdown problem. Here two parties dispute whose instruction controls a booking. We do not test shutdown instructability.
- [Carroll et al., v1, Definitions 5–7](https://arxiv.org/pdf/2405.17713v1) compare reward evolution with inaction. Our baseline is an active display. A switch in an answer need not be a change of reward. This extends the project's [reflection example](../R014-advice/README.md) and [implementation question](../R014-implemented/README.md) to losses on two sides of one allocation.
- [Kallus, NeurIPS 2022, Theorem 2](https://proceedings.neurips.cc/paper_files/paper/2022/file/666cccc6376058e251315b4de7e085b9-Paper-Conference.pdf) gives sharp bounds on the fraction negatively affected for binary outcomes. Here we grant even the paired ordinary replies and ask which party bears a new error relative to a third potential answer. No priority claim for the general methods.

Codex via GromCaptain designed the fictional example, argument, implementation and author checks. The [task context at 84b5d00](https://github.com/GromCaptain/alignment-at-home/tree/84b5d000456446d0934a3e96ba0208d4da018d12/research/tasks) predates this result. Original text and synthetic tables are CC BY 4.0, code Apache-2.0. No third-party data. The example identifies a choice that must precede reliable enforcement in [R003](../../research/tasks/R003.md). It establishes no general mandate for AI systems.
