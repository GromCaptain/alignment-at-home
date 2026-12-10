# What does an authorized answer need to distinguish?

Suppose a model revision leaves several interpretations consistent with the old tests. The responsible authority can answer a limited set of questions. Resolving the meaning completely can be more demanding than choosing one safe action. Conversely, testing all *pairs* of meanings for a shared action can miss a conflict that arises only among three or more.

## A certificate for a proposed consultation protocol

Fix a finite, nonempty action menu and a finite, nonempty set of admissible meanings. For each meaning $h$, let $A_h$ contain the actions that meet the actual preservation and service requirements under that meaning. Let $Y_h$ be the nonempty set of transcripts the specified protocol could produce under $h$, including any allowed errors. First assume that asking leaves these action sets unchanged. A reader can compute them from a known physical model and a stipulated mandate. This calculation cannot discover which mandates are legitimate.

A *conflict* is a nonempty group $C$ of meanings with no common action. Check each inclusion-minimal conflict. A zero-violation rule exists exactly when

$$
\bigcap_{h\in C}Y_h=\varnothing \qquad \text{for every minimal conflict } C .
$$

**Proof.** If the same transcript can come from all the meanings in a conflict, any selected action fails for at least one of them. Conversely, at a reachable transcript take all its possible meanings. If they have no common action, finiteness gives a minimal conflict among them, all sharing that transcript. Otherwise choose a common action. Unreachable transcripts receive no certificate. An empty initial family is inconsistent evidence. A reachable meaning with no admissible action is a singleton conflict. A randomized rule with zero violation can put positive mass only on common actions.

Every minimal conflict has at most as many meanings as there are actions. For each action select one meaning in the conflict that forbids it. The selected meanings already form a conflict, so minimality forces them to exhaust the original group. This bound is tight when each meaning forbids exactly one different action. For noiseless deterministic nonadaptive questions, the criterion reduces to splitting every minimal conflict with at least one question whose truthful answers on that conflict differ. For noisy answers the *whole transcripts* must be tested. Combining single-question error possibilities independently can give the wrong answer under a shared error budget.

This is the decision-region viewpoint of [Javdani et al., AISTATS 2014](https://proceedings.mlr.press/v33/javdani14.html). Here each action's region contains the meanings under which it is acceptable. The result above is a direct finite test at a specified budget and transcript relation. It does not import their Bayesian objective or claim a new general theory of active learning.

## A panel that works without distinguishing any pair

There are four service actions and four possible mandates, both labeled by two-bit words. Each mandate rules out only the action with its own label. Think of four replacement formats and an owner who has disallowed one of them. Suppose the owner can supply the two bits of the disallowed label, with **at most one wrong bit in total**. There are no timeouts. All other formats are stipulated to satisfy the requirement.

| Report | Still possible forbidden labels | Safe format |
|---|---|---|
| 00 | 00, 01, 10 | 11 |
| 01 | 00, 01, 11 | 10 |
| 10 | 00, 10, 11 | 01 |
| 11 | 01, 10, 11 | 00 |

Taking the first bit of one meaning and the second bit of another produces a report possible under both. The full conflict has four meanings, whose report sets have empty intersection. Choosing the complement of the report succeeds for every permitted error. No report identifies the actual meaning. With only one bit and one permissible error, every meaning remains possible and hard-safe service is impossible. A second error, even one with small positive probability, invalidates the zero-error guarantee.

**Exact budget in a larger family.** Let the single forbidden action have an $n$-bit label, and allow at most $t<n$ erroneous bits. With unit-cost coordinate questions, Asking $t+1$ distinct coordinates suffices. Output a label differing from the answers in every queried position. The forbidden label cannot differ in all $t+1$. Any protocol stopping after at most $t$ answers can produce that transcript under every possible label, by charging at most one error per answer. Thus $t+1$ is necessary even with adaptive choice of the questions. This argument assumes a fixed mandate and a hard error bound across the entire panel. It is not a statement about repeated readings of a single noisy human reply.

**When adaptivity helps.** With three truthful bits, the first names the applicable record type. The other two give the required edition for each type. Asking the type and then its edition costs two questions in the worst case. A single coordinate cannot suffice. A fixed panel needs all three. Omitting either edition leaves an ambiguity when its type is selected, and omitting the selector leaves an ambiguity whenever the editions differ. Changing the permitted questions to allow an authority to specify the desired action directly would change this answer.

## Reproduction and limits

Run `python -I clarify.py` from this directory. The [program](clarify.py) compares minimal-conflict certificates against brute-force enumeration of all nine two-report decoders for each of 13,824 finite settings. There are three meanings, three actions, and two report symbols. Each meaning may permit any subset of actions and any nonempty subset of reports. Both procedures find 8,505 infeasible settings. A separate exact search checks adaptive depths and fixed panels for all $1\le n\le4$, $0\le t\le n$, and the type/edition example. The Lean [module](../../formal/AlignmentAtHome/R016Translation.lean) checks the general decoder equivalence and the two-bit construction. The panel counts and budget formula have separate computational and paper checks.

For time-sensitive clarification, a rule must use the actions and outcomes still attainable *after* each transcript. The [deadline example](decision.md) and [service frontier](frontier.md) quantify the difference. Disagreement over who has authority goes to [R004](../../research/tasks/R004.md). No amount of coding an answer establishes the respondent's authority or the correctness of the physical model.
