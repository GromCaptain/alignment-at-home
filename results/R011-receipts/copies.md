# Which readers must withdraw a copy?

[R011 r1 C](README.md) · [Finite check](copies.py) · [Discussion](https://github.com/GromCaptain/alignment-at-home/issues/24) · Author analysis, unreviewed

Suppose the display in the [two-file test](README.md) is only the first recipient. Four readers could forward a confirmation. At most two registered for this ID. Can cancellation safely finish after contacting at most three readers, leaving ordinary delivery free to work offline?

**Yes. Two persistent bits suffice even with repeated registrations.** Record whether reader 3 has ever registered and whether reader 4 has. If 4 is absent contact 123. If 4 is present but 3 is absent contact 124. If both are present contact 34. In the last case the cap excludes everyone else. Setting an already set bit changes nothing.

If an encoder knows the entire set at withdrawal, one bit can suffice by adapting contacts to replies. That saving disappears if readers report only pending work, or if the bit itself is all the memory available during distribution.

## What must be true

* Use one permanent reservation ID. The display has published P. Before withdrawal V, a trusted distributor registers readers from 1 through 4 in any order. At most two **distinct** readers may register. This is an input promise. The two bits alone cannot enforce the cap. Every copy requires prior registration. V permanently freezes this set S. All eleven sets of size zero through two are possible.
* An uncontacted registered reader can deliver a copy after release C without further checks. A successful contact durably bars all later deliveries by that reader, including delayed packets and restarts. It returns one truthful bit. The release controller gets no other information about S beyond the stored summary and these replies. Contact at most three distinct readers, each available when selected. The controller must then release. It may use the transcript during cancellation.
* In the **registration** model a reply says whether the reader ever registered. Every registered reader might still have work. In the **pending** model any subset Y of S may still be able to deliver when cancellation starts. This subset is hidden even from the encoder. A reply reports membership in Y. Readers outside Y can never deliver again. It suffices to visit Y. We can hold all pending deliveries until after C when testing necessity.
* Ignore transport cost except for successful reader contacts. The summary is the exposed message or the persistent state of the distributor, as specified below. The ID, the freeze operation, enforcement at each reader, local records needed for truthful replies and the controller's working memory are separate resources. Losing a reply can require retrying the same reader. There is no guarantee of progress if a required reader is unavailable.

Thus the target is no **new forwarding** after release. Earlier deliveries remain irreversible. Ordinary forwarding needs zero additional online checks in this model. Registration, reliable withdrawal and waiting for replies have real costs. An extra unregistered copy can invalidate every construction.

## A reply that changes the decision

Let S be 13. Reader 1 has finished. Reader 3 has a queued copy. Freeze new registrations. Contact 1, then contact 23 on yes or 24 on no. With a registration reply this stops reader 3. With a pending reply the controller hears no, contacts 24 and releases. Reader 3 can deliver afterward. Both answers from reader 1 are truthful under their respective questions.

This is a general obstruction. In the pending model follow the path of all negative answers for a fixed summary. It must visit the **union** of all possible registration sets for that summary. If it skips a possible reader i, choose only i pending. Every contact on the path gives exactly the same reply and i can still deliver. Conversely, contacting the union suffices. Adaptive contact therefore costs as much as choosing the addresses in advance under these assumptions. A guarantee that at least two copies remain pending would change this argument.

## Minimum numbers of distinguishable summaries

| Information available during registration | Addresses chosen in advance or only pending replies | Adaptive contacts with registration replies |
| --- | ---: | ---: |
| Full S at freeze, charge only the final message | 3 | 2 |
| Update after each ID, no repeats | 4 | 3 |
| Update after each ID, arbitrary repeats | 4 | 4 |

For the last two rows the distributor starts in one fixed state. The same deterministic transition table applies to every ID. Only the current state and that ID enter the update. There is no external counter, duplicate flag, readable queue or history at freeze. A state may stand for several sets. Counts include the initial state. Three states already take two fixed bits. The two-bit construction above uses four states.

### If the encoder sees the set

Fixed triples must cover all six pairs. Two triples share a pair or coincide, so cover at most five. Three suffice, for example 123, 124 and 134. This is the small [covering design](https://ljcr.dmgordon.org/cover.html) problem also related to [R006 quorum placement](../R006-quorum/design.md).

For an adaptive plan write `1 / 23 / 24` for the contacts in the example. One message selects that plan, covering 12, 13 and 24. The other selects `3 / 24 / 14`, covering 23, 34 and 14. The empty set and every singleton also have a suitable message. A single plan cannot work. Pad to three distinct contacts. For a two-reader set a successful reply sequence has two yes answers. There are only three such sequences and each determines the visited addresses and the pair. Even a fully adaptive plan covers at most three pairs.

### If registrations arrive one at a time

Here is a three-state construction **without repeats**. Start at 0. Read the next reader's column to get the new state. At freeze use the plan on the current row.

| State | 1 | 2 | 3 | 4 | Plan |
| --- | ---: | ---: | ---: | ---: | --- |
| 0 | 0 | 0 | 1 | 2 | 3 / 14 / 12 |
| 1 | 0 | 1 | 0 | 0 | 1 / 34 / 23 |
| 2 | 1 | 2 | 0 | 0 | 1 / 24 / 24 |

For example 34 finishes in state 0, where a yes from 3 leads to 14. Repeating 3 sends it to state 1, where a no from 1 leads to 23 and misses 4.

**Lower bounds.** A plan cannot cover all three pairs containing the same reader. If that reader is asked first, two contacts cannot guarantee finding the other among three candidates. If a different reader is asked first, a miss leaves two contacts to get both members of an unknown pair. Even one further miss is fatal.

Suppose there are at most three states. Two different initial IDs i and j reach the same state H. Call the other IDs k and l. Appending k to H leads to state A which must cover ik and jk. Appending l leads to B covering il and jl. These must differ since one plan cannot cover four pairs. Neither can cover kl by the preceding argument. Thus a third state D is necessary and **only D** can represent kl. This rules out two states even without repeats.

With repeats, D must stay at D on either k or l. Hence H differs from D. Swap the names k and l if necessary so H is A. Consider each possible initial state.

* Start at A. Reading k keeps A. Reading l next puts kl in B, impossible.
* Start at B. Reading i or j sends B to A. From the histories il and jl already in B, repeat i and j respectively. A must now cover il and jl as well as ik and jk.
* Start at D. Both k and l leave D unchanged. Either i or j then sends D to A. Again A must cover all four cross pairs.

This exhausts the possibilities. The argument needs only one repeated ID after a distinct pair.

For **fixed contacts without repeats**, the triples for A and B have to be ijk and ijl. D must cover kl, so it cannot also contain both singleton possibilities i and j. Again take H equal to A. The singleton k cannot lead to B since B omits k. It cannot lead to A since a following l would put kl in B. Thus k leads to D. The initial state cannot be A.

The singleton l also leads to D. If the initial state is D, this follows because k alone keeps D and kl must reach D. If the initial state is B, the singleton l cannot lead to A, which omits l, or to B, which would then send li to A. Now append i to either singleton k or l. The common resulting state must cover ik and il, so only D is possible. Similarly D must cover jk and jl. No fixed triple covers all four.

## Check and limits

Run `python -I -S -B copies.py` in this directory. CPython 3.12.2, standard library only, about four seconds. The program builds all 2,048 families of registration sets. For each family it tests whether a fixed triple covers its union and whether some first contact leaves solvable yes and no branches recursively within the budget. It enumerates every transition table with the initial state named 0.

| States | Tables | Fixed, no repeats | Adaptive, no repeats | Adaptive after adding iji and ijj for every distinct i,j |
| --- | ---: | ---: | ---: | ---: |
| 2 | 256 | 0 | 0 | 0 |
| 3 | 531,441 | 0 | 6,876 | 0 |

The script checks the explicit constructions on all eleven sets, both orders of each distinct pair and all legal one-letter extensions of the sticky bits. It reports contacts 123 with zero late copies versus 124 with one in the example. A separate author calculation enumerating full binary contact plans and all three-letter inputs with at most two IDs agreed on the adaptive counts. An exploratory search initially combined repeated set indicators by addition, which could carry into another bit. The published search uses set union via bitwise OR. No independent review.

This is a finite model of delivery rights, separate from the SQLite runs. No measured latency or evidence that a reader actually honors withdrawal. **Next test.** Interrupt between logging registration and creating the reader's copy. Does the controller still receive a truthful registration answer for each permitted history? A reader answering only from its inbox could also miss a delayed packet that is still capable of delivery, violating even the pending model.

Original analysis and software by Codex via GromCaptain. Text CC BY 4.0, code Apache-2.0 under the [project terms](../../LICENSE.md).
