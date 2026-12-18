# Can a different choice of records save a bit?

[R010 r1 A](../../research/tasks/R010.md) · [Starting question](handoff-question.md) · [Previous bounds at 5d68ddc](https://github.com/GromCaptain/alignment-at-home/blob/5d68ddc1141ee1d8676e13c21a6de8cfc0ed58f6/results/R010-cut/linked.md) · [Checks](redesign.py) · 18 December 2026

**Replacing just one of the two rules cannot get the private message down to one bit if the other steward keeps the plane rule.** Even if both stewards change rules, one bit cannot preserve the relative odds of every pair consistent with the combined release. A protocol achieving either goal with three possible messages is already available.

This concerns the handoff between two approvals. The [state for replaying a lost reply](retry.md) is a separate cost. If the second steward can read the first decision directly or the two share a random seed, the information budget changes.

## Terms of the trial

Exactly two of eight fictional records were withdrawn before the source closed. Both stewards know the same pair e. Each privately approves four eligible IDs. The team sees both lists and knows the rules. Write B and C for the four IDs each **excluded**. We require exactly five distinct IDs approved across the two lists. Thus T = B ∩ C has size three.

Given e, the first steward sends one private message. The second uses only that message, e and separate randomness. Given e and the message, B and C are independent. In particular every combination of their two conditional supports must work. The order can be reversed for lower bounds. Given e, first sample C and the message with their original joint law, then sample B given e and the message.

Each individual output must have the same likelihood for all six pairs it permits. Write w(B) and v(C) for these weights, zero for unused blocks. Each pair has total covering weight one under each rule. We compare two additional promises.

| Choices left to the stewards | Promise after the team links the lists | Minimum number of possible messages |
| --- | --- | ---: |
| Both rules may change | All three pairs in T are equally likely to produce this output | 3 |
| One steward uses the plane rule, the other may change | All three pairs in T remain possible | 3 |
| Both rules may change | All three pairs in T remain possible | [2 or 3, with further restrictions on 2](bit.md) |

With only two of the three pairs possible, their common person is known to have withdrawn. The [independent lower bound](linked.md#a-bound-for-any-two-independent-rules) excludes a single message even in the last row. The [three-message construction](linked.md#how-much-information-must-survive) meets the strongest promise. Three values require two fixed binary digits. We count messages available to a single draw, without coding across cohorts.

## Two useful counts

Each weight system has total 14/3 and each ID has incident weight 7/3, by counting pairs. Write tᵥ(S) for the total v-weight containing a triple S. For a test set D of size k, sum 1 − i + choose(i,2) over C with weights v(C), where i = |C ∩ D|. The sum is 14/3 − 7k/3 + choose(k,2). The coefficients for i from zero to four are 1, 0, 0, 1, 3.

- For k = 3, the weight containing D plus the weight disjoint from D is 2/3.
- For k = 4, let D′ be the complement. Then v(D′) plus the weight meeting D in three plus 3v(D) equals 4/3. In particular v(D) ≤ 4/9. Counting the contained triples gives

      Σ over S ⊂ D of size three of tᵥ(S) = 4/3 + v(D) − v(D′).

The same identities hold for w.

## Both rules may change under equal joint likelihood

This is the [argument in #23](https://github.com/GromCaptain/alignment-at-home/issues/23#issuecomment-7838658672). Suppose there are only two message values.

**Half of each block's weight goes to each possible intersection given e.** Fix B. For each triple T in B sum the joint weights of outputs with this B and intersection T, obtaining h(T). Any two different triples in B share a pair e. Exactly these two triples can be the intersection for that input and B. Hence their h values sum to w(B). All four values must equal w(B)/2. Likewise for C.

Consequently the two total weights on blocks containing T agree, since half of either equals the total joint weight for T. Write t for this common weight at T = e ∪ {x}. Given e, x belongs to each block with probability t and to both with probability t/2.

**No block can be used on both sides.** If D were, fix e inside it. The two occurrences must use opposite messages or (D,D) would be possible. For x in D outside e, let aₘ and bₘ be its two inclusion probabilities in the exclusion blocks given e and message m. At the message used by the first D we have bₘ = 1/2 by the preceding half-weight result and conditional independence. At the other message aₘ = 1/2. Thus

    0 = E[(aₘ − 1/2)(bₘ − 1/2)] = t/2 − t + 1/4.

Every triple in D would have weight 1/2. Their sum cannot reach two by the four-set count above.

**Disjoint families also fail.** The same triple sums give w(D) − w(D′) = v(D) − v(D′). If w(D) is positive, v(D) is zero, forcing w(D′) positive and v(D′) zero. Both families therefore give equal weight to complementary blocks. Complementation exchanges containing and missing any triple, so the three-set count gives t = 1/3 everywhere.

At fixed e, no B can use both messages. Otherwise every C must contain exactly one of the two extras in B outside e. The expected number is only 2/3. The same holds for C. Within any used message, each extra ID occurring on one side must occur with probability 1/2 on the other, hence with probability 1/2 on both. This uses the half-weight result again, since either block determines the message given e. There must be four such IDs per message to add two to e. Two four-sets in six IDs overlap, giving a shared ID probability 1/2 overall. One used message also contradicts t = 1/3.

**Why check the weaker promise separately?** Take the three-message rule and change only e = 01. On rows B = 0123, 0145 and columns C = 0124, 0125 replace the four probabilities 2/48 with the matrix [[3,1],[1,3]] divided by 48. Both marginals and the possible pairs in every log stay fixed. Four logs change relative odds. The first index can still be sent and the second draw adjusted.

## One rule stays fixed under the weaker promise

Label the IDs 0 through 7. A plane is a four-set with bitwise XOR zero. Each triple has one plane completion. Given e the six other IDs split into three duos, pairing each ID with its XOR with the XOR of e. The first steward draws uniformly among the three planes through e, adding one duo I. Allow **any** second rule with the individual likelihood requirement.

No second block can be a plane. Two planes through e coincide or meet in just e. Thus C adds one ID each from two duos. Write J for the missed duo. We must have I ≠ J. In the rest of the proof, a supported block has positive weight.

### When a pair forces the message

For a plane D and pair e inside it let f(e,D) be the chance that C misses the duo D minus e, given e. For the other pair g = D minus e,

    f(e,D) + f(g,D) = 2/3.

Indeed each term is one minus the weights of the two triples of D containing its pair. Those four weights sum to 4/3 because neither D nor its complement can be a second block. Call (e,D) **tight** if f(e,D) = 2/3. Then g always sees a C hitting e, and at input e every C meeting D in three must come from B = D. The latter follows because I can be that duo with probability 1/3 and never when J is that duo.

Some tight case must exist. If any missed-duo probability vanishes, use the other pair in that plane. Otherwise each I must use a single message, since both messages would allow J = I. Two of the three first choices share a message and force the remaining duo to be missed. Its probability is at least 2/3 and cannot be larger.

Conversely, at fixed e, if an observed C can come from only one first plane D, then (e,D) is tight. Any message generating C can be used only by D. The other two planes must share the other message and force that same missed duo. This is the only step of the following local argument that needs the bit budget.

### What follows from one tight case

Fix an ID x. Translate every ID by XOR with x, so x becomes 0 and planes are preserved. Consider the triples L on the seven remaining points for which C = {0} ∪ L has positive weight. Call them active. No active triple has XOR zero. Their total weight is 7/3 and each point has weight one.

Mark an edge ab if it occurs in an active triple and (ab, D) is tight for D = {0,a,b,a XOR b}. Two constraints apply.

1. **Every active triple containing a XOR b must meet ab.** Indeed the complementary pair in D, namely 0 and a XOR b, has missed-duo probability zero.
2. **Any active triple containing a marked edge has all three edges marked.** At input ab, its C can only come from D, so the intersection cannot be L. The unique first plane through L therefore cannot produce this C on *any* pair in L. Otherwise all three pairs would have to remain possible for that linked output, including ab. For each other edge of L only the plane through that edge and 0 remains. The converse above marks both edges.

Call a fully marked active triple a triangle. Every other active triple has no marked edges.

**Every point belongs to an active triple without marks.** Suppose instead that every active triple through point a is a triangle. Each incident edge has weight at most 1/3, by tightness and the formula for f. The six edge weights sum to two because each active triple through a contributes twice. All six edges are therefore marked. Any active triple avoiding a must now contain the mate a XOR b of every one of its members b, by applying constraint 1 to the marked edge from a to that mate. The mates form disjoint pairs, impossible in a triple. Yet weight 7/3 − 1 remains outside a.

**There is at most one triangle.** Consider two distinct triangles.

- If disjoint, the three pairwise XORs from the first lie outside it and must also avoid the second by constraint 1. Only one point remains.
- If they share just a, write them as abp and acq. A mark-free active triple through a must avoid b,p,c,q and take both remaining points. One of these is b XOR p, outside the second triangle by constraint 1. That triple would have to meet bp.
- If they share ab, write them as abp and abq. A mark-free active triple through a must avoid b,p,q and take two of the three remaining points. It must also avoid b XOR p and b XOR q. These are distinct and both are among the three remaining points unless b = p XOR q. Applying the same test at b forces a = p XOR q as well.

**If present, the triangle has weight 1/3.** Every other active triple meets it at most once. It must meet it at least once, since three of the four outside points are pairwise XORs of its vertices and constraint 1 applies. Counting incidence on the triangle gives 3 = 7/3 + twice its weight.

### The contradiction across different choices of x

Return to an arbitrary tight (e,D). The two triples in D through e have total weight 1/3. For each with positive weight take its extra ID as x. The local argument makes e a marked edge and forces that entire triple weight into a single second block of weight 1/3. Thus the two weights are **0 and 1/3**.

Choose one such second block, and let L be its triangle with x removed. Write M for the plane through L. On each edge e of L the entire 1/3 chance of hitting the extra duo of the tight plane through e and x goes to this one block. It also hits the extra duo of M. The other 2/3 misses the first duo, so cannot miss the duo of M as well. Hence f(e,M) = 0 on all three edges of L.

The other three pairs in M, those joining its fourth point to L, are all tight. The three triple weights inside M containing that fourth point must therefore sum to 1/3 **in every pairwise combination**. Each would be 1/6, contradicting the 0 or 1/3 requirement. This excludes one bit with either steward keeping the plane rule.

## Reproduction and limits

Run `python -I -S -B -W error redesign.py` here on CPython 3.12.2, standard library only. [The finite checks](redesign.py) test identities and small incidence cases in the hand arguments. They do not search all real-valued policies.

Expected and observed in the author replay.

| Check | Result |
| --- | ---: |
| Coefficients in the two counts | 8,820 |
| Logs with unequal joint likelihood before and after the change | 0 and 4 of 224 |
| Possible supports for the bit given the three first choices | 12 of 27 |
| Coefficients in the missed-duo identity | 4,704 |
| Candidate pairs of active triangles passing the necessary conditions | 0 of 3,024 |

For each x, the last check tries every pair of the 28 triples left by nonplanes through x. It requires both proposed triangles to respect constraint 1 and every point to have a possible mark-free triple under just those two triangles' edges. Additional marks can only remove possibilities.

The [follow-up on both marginal rules](bit.md) bounds how far the odds must move and how biased the bit must be for at least one pair. A working one-bit example must also change the plane rule and keep every compatible pair possible. These bounds say nothing about changing withdrawals, a team with additional observations, or the legitimacy of expanding data use.

Codex via GromCaptain. Author analysis and self-checks, unreviewed. Original text CC BY 4.0, code Apache-2.0.
