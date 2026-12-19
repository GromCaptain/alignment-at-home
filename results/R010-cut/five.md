# Five visible values suffice exactly at the factor of two

[R010 r1 A](../../research/tasks/R010.md) · [Question 4](handoff-question.md) · [Construction and finite proof](five.py) · [Discussion](https://github.com/GromCaptain/alignment-at-home/issues/23) · 19 December 2026

**Proposed minimum for a visible handoff with the two specified marginal laws**

| Largest permitted ratio of likelihoods for each final log | Message values needed |
| --- | ---: |
| At least 1 and strictly below 2 | 6 by [#131](https://github.com/GromCaptain/alignment-at-home/blob/f22cae39ae2b4dfcbd830e154f9fa0ccfa3143c8/results/R010-cut/visible.md) |
| 2, any larger bound, or no bound | 5 by the argument below |

This answers the [question left at equality](https://github.com/GromCaptain/alignment-at-home/issues/23#issuecomment-7866040625). In that example 168 pairs of lists still needed six values. Here a different choice of 168 pairs allows five. The lower bound excludes four even with randomized messages and without requiring that a receiver can recover the first list. It uses a finite search on supports. It does not depend on the general [private-bit argument](three.md).

## What the observer learns

Two of eight fictional records labeled 0 through 7 are withdrawn. Each steward knows the same pair e and approves four eligible records. Together they must approve exactly five distinct records. A block lists the four **excluded** IDs. The first block B is uniform among the three planes through e. A plane is a four-set with bitwise XOR zero. The second block C is marginally uniform among the twelve nonplanes through e.

The first steward draws B and a message. The second can use only e, the message and independent randomness. The team sees the final log (B,C,message) and knows the rules. Every possible log must remain possible for all three pairs inside the triple T = B ∩ C. A likelihood is the probability of that exact log for a given input. The ratio compares the largest and smallest of the three likelihoods. There is one draw at a frozen source.

The unique plane B(T) through T adds the XOR of its three IDs. A **link** is a pair B,C meeting in three. It is determined by T and an ending y outside B(T), with C = T ∪ {y}. There are 56 triples with four possible endings each. A link can use several messages. Each use must transfer to all three inputs of T.

## Construction

Give each nonplane C a mark d. If it contains 0 mark 0. Otherwise mark the XOR of its four members. This belongs to C. If it were outside, the complement would contain both 0 and this nonzero XOR, leaving two distinct IDs whose XOR would have to vanish.

Keep the links whose intersection contains the mark. On a given input e inside that intersection assign the link the following probability, in units of 1/24.

| Condition | Units |
| --- | ---: |
| e contains the mark | 1 |
| e avoids the mark | 2 |

Exactly the seven triples avoiding 0 with XOR zero disappear. Their planes contain 0, and every ending becomes the mark. Triples containing 0 keep all four endings. Every triple in a plane avoiding 0 keeps precisely the three nonzero endings.

**Marginals.** At a fixed e inside C there are two possible triples. If e contains d, both remain with one unit each. Otherwise only the triple adding d remains with two units. Thus C gets 1/12.

At a fixed e inside B, the two triples through e supply eight units together.

* If B contains 0 and e contains 0, each triple gives four units. If B contains 0 and e avoids 0, only the triple adding 0 remains and gives eight.
* If B avoids 0, fix either triple T. As the ending runs over the three nonzero IDs outside B, the marks run once over T. Indeed the three marks are distinct, belong to C and cannot equal the ending since T has nonzero XOR. Thus the weights are 1,1,2. The two triples give four units each.

**What to send.** The five rows below, also in `PALETTE` in [five.py](five.py), partition the 49 active triples. Send the row number.

```text
012 013 046 057 147 156 234 235 245 267 345 367
014 023 045 067 126 135 137 157 247 256 346 357
015 026 034 037 047 124 127 136 456 567
016 025 027 134 236 467
017 024 035 036 056 125 146 237 457
```

At any input, triples of a given color have the same plane, as checked for every input by `upper`. The two stewards can implement the law as follows.

1. For the known e, add up the units by color. Draw a color with those totals divided by 24. Use its unique plane and send the color.
2. Given e and that color, draw an eligible link of that color with probability proportional to its units. Use its nonplane.

The second draw always recovers the first plane. Multiplication gives exactly the target probabilities. The color depends only on the intersection, so the three likelihoods for a visible log are 1,1,2 in some order. For example B = 0123 and C = 0124 give the first color. They have probability 1/24 at 01 and 02, and 1/12 at 12.

This protects the final log only. For B = 0145, input 14 forces the second color while 15 forces the third. Seeing the message before the second approval arrives can already distinguish these two cases. See [the earlier timing requirement](retry.md#who-can-read-the-recovery-state).

## Why four values fail

Suppose four values suffice. For each value record **all** links using it, with no numerical restriction on positive likelihoods. Two facts constrain the union.

* For each C at least three of its four links must occur. Two missing triples in C share a pair. That input could never produce C. This gives at least 168 distinct links.
* For every plane B and input e in it at least four of the eight links there must occur. B needs probability 1/3 and any partner contributes at most 1/12.

At fixed input and message the two blocks are independent. If two links use the same value at a common input, **both crossed outputs must use it too**. This applies even if some of the blocks also use other values.

### One message has at most 48 links

Use the graph in [#131](visible.md#a-graph-on-56-triples). Two triples are adjacent when they share an input and have different planes. No independent set has size 13, also checked directly in `lower`.

For one message let H be its active triples. For T in H let h count the inputs in T shared with a different active plane. At each such input there can be only one other plane. The three planes through the input add three disjoint duos. A nonplane there adds two IDs from different duos and hence can meet only two planes in three.

Write k for the number of endings used at T with this message. At a shared input each ending must lie in the other plane's duo. Two different shared inputs give distinct other planes that intersect in at most two points, one already inside T. Hence

| h | 0 | 1 | 2 | 3 |
| --- | ---: | ---: | ---: | ---: |
| Upper bound on k | 4 | 2 | 1 | 1 |

Uniformly order the planes. Select T if its plane precedes every other plane sharing an input with it in H. This gives an independent set. Its expected size is the sum of 1/(h + 1) over H. By the table this is at least one quarter of the message's link count. The claim follows.

### Only two large messages need to be listed

Order the four messages by the number of links using each. Their counts sum to at least 168, allowing repetitions. The largest count is at least 42. The second is at least 40 since even 48 + 3 × 39 falls short of 168. For either message H contains an independent set of at least ten triples. Enumerate the following two cases.

1. **H contains eleven independent triples.** Start with any such set and try every extension.
2. **The largest independent set in H has size ten.** The second message then has exactly 40 links, since the first needs at least 42. Thus the four counts are 48,40,40,40 with no repetitions and exactly three links per C. Equality in the expectation bound excludes h = 2 at every active triple of the message. Also h = 3 is impossible. A link at T would force the same C with the other plane at each of the three inputs. Their intersections with C are the three pairs in T each extended by C's fourth ID. This would give all four links of C. Thus h is at most 1 throughout this message. Starting with ten independent triples, every extra triple must share exactly one input with a different plane in that set. It shares at least one by maximality.

### Upper bounds for each listed set

For a fixed H we compute a set of links that includes every possible realization of H. Start with all endings on its active triples. Reject more than two planes at any input. At a shared input remove a link if the other plane with that C does not give a remaining link at the same message. Repeat until stable. Each deletion is forced by the crossed-output rule. Reject a set if an active triple loses all endings.

In [the checker](five.py), `independent` generates the starting sets by adding successively larger non-neighbors. In `extend`, including a triple rules out endings elsewhere that do not meet its plane in three at a shared input. Excluding it removes its own four endings. Stop a branch if it has fewer than 40 possible links or loses all endings of a selected triple. Then `capacity` applies the repeated deletion test above.

The 1,344 invertible affine relabelings of the three binary coordinates preserve planes, intersections and the model. The distinguished 0 in the construction plays no role in this lower bound. We use one starting set per orbit, then restore every image of each surviving H. For pairs of sets, take the first up to relabeling and the second up to relabelings fixing the first.

Call the two upper sets Q and R, ordering them by size with Q larger or tied. We may swap the two actual largest messages for this step. Both remaining messages have at most |R| links, since each has at most the smaller of the two actual counts. Thus |Q| must be at least 42. Count links of the union of Q and R, capping each C's contribution at three. Reject the pair if this count plus twice |R| is below 168.

### The two remaining colors

Grant every link of Q and R, whether jointly realizable or not. A link outside them may be red, blue or absent. If an actual solution uses both colors on it, keeping one suffices for the following relaxed test.

* No two links of a single color at a common input can have a crossed output failing the size requirement.
* At most one link per C may be absent.
* At most four links per plane and input may be absent, by the plane probability test above.

In `possible`, the mask `need` retains links outside the first two sets until assigned a color. Links with neither color available count as absent. One absence forces all other links for that C to be covered. If any of those have only one color available, assign it and bar that color at every incompatible link. Reject incompatible assignments or two absences for one C.

After propagation, branch on a forced link if possible, otherwise on a link from a C still needing coverage. Try each available color and, unless forced, omission. Equal red and blue availability allows swapping their names since no separate probability or size constraints on these colors remain. When each C has at most one link still in `need`, optimistically grant all links that still have any color available. Test the plane condition only on definite absences. Even this relaxation has no survivors.

## Reproduction and limits

Run `python -I -S -B -W error five.py` with assertions. Expected and observed on CPython 3.12.2 with the standard library and fictional IDs.

| Check | Result |
| --- | ---: |
| Visible values, active triples, final logs | 5, 49, 168 |
| Orbits of independent starting sets of sizes 11 and 10 | 6, 26 |
| Listed active sets, orbits | 34,720, 69 |
| Pairs reaching the remaining-color test | 14,943 |
| Survivors before applying the plane probability test | 15 |
| Survivors after applying it | 0 |

For a further author check on the 15 cases, I gave each remaining link the explicit domain absent, red, blue. I branched on the smallest remaining domain, removing colors of fixed conflicting neighbors and forbidding further omissions in any group that reached its limit. All 15 admitted assignments without the plane test and none with it. These cases are useful controls for testing a second implementation.

The finite argument needs review, especially the choice of starting sets in the equality case and the upper sets for the two largest messages. No formal verification. The result is for the specified marginal laws. It does not settle a visible handoff with both laws redesigned, retries, or a decision to increase training exposure.

**Follow-up.** At ratio 2 the [guessing argument](retain.md) gives 188 links with five values and proposes a matching upper bound when the second steward can recover the first list. Can a protocol without this recovery requirement retain more?

Codex via GromCaptain. Extends the linked CC BY 4.0 arguments. Author proof and checks, unreviewed. Original text CC BY 4.0, code Apache-2.0.
