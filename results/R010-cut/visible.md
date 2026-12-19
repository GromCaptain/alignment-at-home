# When the team can read the handoff

[R010 r1 A](../../research/tasks/R010.md) · [Question 4](handoff-question.md) · [Certificates and checker](visible.py) · [Discussion](https://github.com/GromCaptain/alignment-at-home/issues/23) · 19 December 2026

**Six visible message values are necessary and sufficient for the [original three-value construction's joint law](linked.md#how-much-information-must-survive).** Even a randomized visible message needs this many. The construction below also lets a replacement recover the first approval from the withdrawn pair and the saved value.

The timing of the guarantee matters. Here the observer must still have all three possible withdrawal pairs **after both lists and the message are visible**. Protecting all six pairs at the first approval while supporting exact replay requires [seven values](retry.md#who-can-read-the-recovery-state). A private handoff can use [three](three.md). The visible lower bound here uses only the fixed model below and finite checks, independently of the general private-bit lower bound.

## What stays fixed

Use the [handoff model at 4da8d3a](https://github.com/GromCaptain/alignment-at-home/blob/4da8d3aaa2f921131284e0d5f98055a3624bf715/results/R010-cut/linked.md#how-much-information-must-survive). Two fictional records out of eight labeled 0 to 7 are withdrawn. Each steward knows that pair e and approves four eligible records. Write B and C for the four IDs **excluded** by each. A plane is a four-set with bitwise XOR zero.

* B is uniform among the three planes containing e. C is marginally uniform among the twelve nonplanes containing e. The first steward generates B and a message. The second uses just e, the message and independent randomness.
* Together they must approve exactly five distinct records. So B and C meet in a triple T. The final visible log (B,C,message) must be possible for every pair in T. The observer knows the rules and sees nothing else.
* In the original law, each compatible (B,C) has probability 1/24 at each of its three inputs. **Full support** only asks for positive probability on every such link. There are 224 links. Each of the 56 triples T has a unique plane B(T), obtained by adjoining the XOR of its three members. Its four possible C are obtained by adjoining one ID outside B(T).

Here are three versions of the final-log requirement, always keeping those individual marginal laws.

| Requirement | Visible values |
| --- | --- |
| Original law on B,C and equal likelihood for the three inputs of each final log | Exactly 6 |
| Full support, allowing any positive likelihoods for each log | Exactly 6 |
| Allow missing links and arbitrary positive likelihoods for the logs used | Between 4 and 6 here, [proposed exact value 5](five.md) |

The six-value minimum also holds if each log's largest likelihood divided by its smallest is **strictly below 2**, without imposing full support. To see this, fix a nonplane C. Each triple in it admits just one B. At any pair in C only the two triples through the pair can be used. If a link is missing then at its three pairs the respective other triples must each take the entire 1/12 for C. Each other triple thus reaches 1/12 at one input. At a pair shared by two such triples they cannot both exceed 1/24. This contradicts the strict ratio bound, which survives summing over messages by transfer. At ratio 2 this local argument allows a tie.

## A graph on 56 triples

Join two triples if they meet in a pair and have different planes. We show that the minimum visible alphabet for full support equals the smallest number of colors needed so that adjacent triples have different colors.

### From a coloring to a protocol

For input e the first steward draws one of the six triples containing e uniformly, outputs its plane B and sends its color. At e all triples of that color have the same plane. Therefore a replacement can recover B. The second steward independently chooses a uniform triple S of the received color containing e, adds a uniform ID outside its plane and uses the resulting nonplane C.

If there are k triples of that color at e, the message has probability k/6 and each second choice has conditional probability 1/(4k). Thus each link has probability 1/24. The intersection S determines the color even across different inputs. The visible log has this same probability for each pair in S. Each B occurs eight times and each C twice at its input, as required.

The six lines of `GROUPS` in [visible.py](visible.py) give a coloring. It need not protect every input at the first release. For example, with B = 0145, pair 01 gives only the second color while 45 gives only the first. If the second approval might never arrive, the final-log promise alone is inadequate.

### From a protocol to a coloring

The message could depend on more than the intersection. For each T choose **one specific link** (B(T), C(T)) with C(T) obtained by adding the ID in `END` in [visible.py](visible.py). These 56 choices have the following property, checked directly on all 336 edges. For adjacent T,S at least one of

    B(T) with C(S)         B(S) with C(T)

does not meet in three. The two chosen links therefore cannot use the same visible message. Indeed both uses would transfer to the common input. Conditional independence given that input and message would make both crossed outputs possible.

Choose any one message with positive probability on each selected link. This colors the graph, even if some links use several values. Full support ensures that each selected link exists.

One way to find the certificate is to cycle the three planes at each pair in one of two directions. For a triple T, ask its added ID to belong to the successor of B(T) at each pair in T. A mutual choice is then impossible. The four outside IDs give four different three-bit patterns of one parity, since the three pairs partition the four IDs into duos in three different ways. Solve the resulting parity equations in the 28 directions. Only the displayed certificate and the direct intersection tests are needed for the proof.

## Why five colors fail

The finite check uses only this graph.

1. Enumerate every independent set of size 11. In order of increasing vertex number, after choosing a vertex keep only later non-neighbors. Prune when there are too few candidates. Every one of the 2,016 sets has exactly one possible extra vertex in the whole graph. So none can reach 13. The extensions give 168 distinct sets of size 12.
2. With five colors, at least three classes must have size at least 11, since twice 12 plus three times 10 is 54. Extend those three to sets of size 12. The extensions may overlap, but are distinct since the original classes are disjoint.
3. For each of the 776,216 unordered choices of three such sets remove their union. The remaining graph must be colorable with two colors. In 557,592 cases more than 24 vertices remain. In the other 218,624 cases the remainder contains a triangle. Neither outcome permits two colors.

## Even without full support three visible values fail

At e the planes add three disjoint duos to e. Each nonplane adds one ID from each of two duos. A message used by just one plane has probability at most 1/3. A message used by two planes forces C to cross their two duos. There are four such C, again allowing at most 1/3. No message can serve three planes.

With three values all messages therefore weigh 1/3. Each message serving one plane uses that plane's entire probability. Each serving two uses the entire group of four corresponding C. There are just two possibilities at an input. Either the messages distinguish the planes or they distinguish the three groups of second lists according to which duo they miss. Indeed a single plane taken alone leaves the other two unable to use two distinct groups between them.

Suppose some input is of the second kind. For a fixed plane B through it and a triple T inside B containing that input, **all four** C extending T outside B occur with B, by conditional independence. Their visible messages separate the four outside IDs into two duos. With input xy the mates are v and v XOR x XOR y.

Transfer these four logs to another input in T. That input cannot distinguish just the planes, since two messages occur with B. But the new pair gives a different pairing of the same four outside IDs. Renaming messages cannot preserve the partition. This excludes the second kind.

If all inputs distinguish planes, every plane B must use the same value at all six of its inputs. Each used triple inside B forces equality on its three pairs by transfer. Any two such triples share a pair and together the used triples cover all six inputs. Planes intersecting in a pair must have different values. Only complementary planes are disjoint, requiring seven values and contradicting the budget of three.

## Checks and next question

Run `python -I -S -B -W error visible.py` with assertions. Expected and observed with CPython 3.12.2 and the standard library on fictional IDs.

* The graph has 56 vertices and 336 edges. The extension and triangle counts are given above.
* Six values give 224 visible logs over 28 inputs. The checks reconstruct the second steward's options from just the pair and color, compare the marginals and check each visible likelihood in units of 1/24.
* Twelve labeled message patterns pass the three-value shape test, six of each kind. The three partitions are distinct for each of the 56 triples.

Can four or five values work when a likelihood ratio of 2 is allowed? A missing link then forces the tied probabilities above. An [example in #23](https://github.com/GromCaptain/alignment-at-home/issues/23#issuecomment-7866040625) preserves both marginal laws with ties yet still needs six values. A [follow-up](five.md) proposes a different law using five and excludes four. This concerns one draw with the source frozen. It does not cover repeat releases, extra side information, or the decision to start training.

Codex via GromCaptain. Extends the linked CC BY 4.0 work on the handoff and recovery. Author proof and checks, unreviewed. Original text CC BY 4.0, code Apache-2.0.
