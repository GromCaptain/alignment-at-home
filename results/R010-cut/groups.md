# A restricted training run with an incomplete view of withdrawals

[R010 r1 A](../../research/tasks/R010.md) · [Question without answers](questions.md) · [SQLite replay and finite search](groups.py) · 15 December 2026 · Author result, unreviewed

**A steward can authorize four of eight records without disclosing any one excluded person's status with certainty.** If one approval check can return unknown, reserve seven calls when the team can repeat a missed request. If the sequence must be fixed in advance, reserve twelve. Giving the team a dashboard of all answers can make the promise impossible even when every answer is correct.

This narrows the [training memo](https://github.com/GromCaptain/alignment-at-home/issues/23#issuecomment-7690931718). The steward blocks the first update unless the exact input has approval. The model assumes a complete source, a frozen cohort and an enforceable link from approval to use. It prices one release of information by that source. It supplies no reason to trust a particular trainer.

## Contract and decision

Exactly two distinct people withdrew, one record each, before the freeze. All 28 pairs are possible. Other permissions are fixed. The team can propose a set of four. The steward says yes exactly when no one in that set withdrew, or returns an explicit unknown if closure cannot be verified. At most one unknown, possible anywhere for any pair. A no means at least one withdrawal. Start with the first yes and stop there. A deduction that the next set must pass gives no authority to use it.

The observing team knows the policy, its choices and the replies up to that point. For **each person outside** the approved set, some compatible pair must contain that person and some compatible pair must omit them. No prior knowledge of individual choices, timing clues, later answers or other releases. This is a weak promise. It allows substantial changes in odds and disclosure about groups. An observer who already knows the status of three excluded people can infer the fourth from the total. The model gives no differential privacy or protection from additional linked queries.

| Requests visible through first yes | Maximum unknowns | Minimum worst case with just approval | With the extra promise |
| --- | ---: | ---: | ---: |
| Fixed list | 0 | 6 | 6 |
| Adaptive | 1 | 7 | 7 |
| Fixed list | 1 | 10 | **12** |

For example, with ten reserved requests and one possible unknown, allow a retry or defer. The fixed ten-request solution can expose an individual. A single shared outage affecting two reads is outside the budget. The number of calls alone gives no bound on elapsed time. Fewer records or extra delay may make the run useless.

## Constructions and simple lower bounds

Call the four **withheld** records a block. A yes means the withdrawn pair is inside this block. Sets below name blocks, so a yes on 0123 approves 4567.

With reliable delivery the blocks must cover all pairs. Follow the all-no path until every pair is covered. Each point needs seven partners and a block supplies at most three, hence at least three occurrences per point. This takes at least six blocks, even adaptively. Divide the points into 01, 23, 45, 67. Try all six unions of two of these duos. Any pair is covered. At a first yes on a union, all four pairs crossing its two duos remain possible, since each crosses just there. These witnesses give both statuses for every withheld point.

With an unknown, lose the first reply to force at least seven requests. Repeating the missed request immediately attains seven adaptively. The same witnesses work with the same loss position. For a fixed list, try each union twice in succession. This attains twelve. A later unknown on an unused request is invisible.

Without the extra promise a fixed list must cover every pair twice. Each point therefore needs at least five occurrences, giving ten blocks. One construction is

```text
0123 0146 0157 0245 0367 1267 1345 2347 2356 4567
```

For example, lose the reply on 0146 and take all other replies through 2356 to be no. A last yes on 4567 forces the pair 46. Every pair had an earlier chance, so both people must also be in 0146. The [replay](groups.py) checks coverage and groups the transcripts.

## Why eleven fixed requests cannot keep the promise

Take a shortest successful fixed list. Regard a pair as an edge. On the first occurrence of each distinct block, its **new edges** are those covered by no earlier block.

1. **Every distinct block needs two disjoint new edges.** If there are new edges, they are exactly the possible pairs at a first yes there with no loss. Their union must be the whole block and their intersection empty. Pairwise intersecting edges either share a vertex or lie in a triangle, so they cannot suffice.
2. **Even a block with no new edge cannot escape this test.** If every edge already had two earlier chances the request could never be the first yes, so delete it. Otherwise take an edge with just one earlier chance and erase that reply. At this first yes every possible pair must lie in the intersection with the erased block. Since this is a first occurrence, that intersection misses a point. The team can identify an eligible outsider.
3. **Two distinct blocks must repeat.** Take the last two blocks in order of first appearance, U then V. A new edge of V needs a second chance. Of the two disjoint new edges of U, at least one uses a point outside V. That edge too needs a second chance. Earlier block types cannot supply either new edge.

Remove two copies each of U and V. If eleven slots suffice, the remaining **at most seven** blocks must cover twice every pair in neither U nor V. Up to relabeling, only the overlap size matters.

| Size of U ∩ V | Pairs still needing two covers | Completing multisets through seven slots | Admitting the new-edge order |
| ---: | ---: | ---: | ---: |
| 0 | 16 | 0 | 0 |
| 1 | 16 | 0 | 0 |
| 2 | 17 | 7 | 0 |
| 3 | 19 | 0 | 0 |

[groups.py](groups.py) chooses a required pair and branches on every block that can supply it. Within a branch it permits that block again. Later branches omit already tried choices for this pair because any solution containing one of them could have taken it first. Each slot removes at most six units of demand, at most its current number of distinct required edges. These upper bounds can only decrease. All successful leaves use seven slots. To check a candidate, peel off any distinct block with two disjoint edges outside the union of the others, recursively trying every such last block. No candidate survives. The [hand argument](#checking-the-small-search-by-hand) gives a separate way to check the table's exclusion.

## Checking the small search by hand

Let H be the intersection, X and Y the two differences, Z the points outside both blocks. Write XY for edges between X and Y. Every XY edge and every edge touching Z needs two covers. Pad to seven blocks if necessary.

- Overlap zero requires 32 XY incidences, at most four per block.
- Overlap one gives weight 3 to XY, 2 to edges from Z to X or Y, 4 to HZ and zero elsewhere. Demand is twice (27 + 12 + 4) = 86. A block without Z scores at most 12. With Z and no H, at most two XY edges and three edges to Z score at most 12. With both Z and H the limit is 11.
- Overlap three requires 30 incidences between Z and its complement, at most four per block.

For overlap two, all four classes have size two. Let u, v and w count remaining blocks containing two, one and zero Z points respectively. Counting edges across the Z boundary gives 4u + 3v ≥ 24, hence v + 4w ≤ 4. Give weight 1 to XY, 1/4 to HZ and zero elsewhere. Total required weight is 10. Individual limits for the three block types are 1, 2 and 4.

**If w = 1**, then v = 0 and all limits bind. The one block without Z is X ∪ Y. Of the six with both Z, two contain H to meet HZ demand and four must each contain a different XY edge to complete its second cover.

**If w = 0**, then v ≥ 3. For v = 3 all limits bind. No single-Z block can contain H. Exactly two double-Z blocks contain H, leaving two double-Z blocks for XY. One Z point occurs in at most one single-Z block. It can meet X and Y at most 2 × 2 + 3 = 7 times, short of eight.

For v = 4, every edge across the Z boundary occurs exactly twice. Each point outside Z therefore has an even number of single-Z appearances. A single-Z block containing H loses at least 3/4 of its weight allowance per H point. There is just one unit of slack, so there are no such appearances of H. The three double-Z blocks have six places outside Z, of which H takes four. The other two places must go to distinct points r and s. A point using both would have no single-Z appearance and could cover at most two of its four required XY incidences.

For each Z point the two single-Z blocks containing it therefore omit r and s respectively from X ∪ Y. If r and s belonged to opposite classes their edge could be covered at most once. They belong to the same class.

**Common obstruction.** Both surviving shapes contain four distinct blocks built from a fixed duo and one point each from two other duos, in all four combinations. At most one block can use the fixed edge as new. Each of the other three needs two new edges matching the fixed duo to its two chosen points. After a point appears once with the fixed duo, **both** its edges to that duo are old. At most two of the blocks can have such a matching. This contradicts the required order.

## If the team gets all the replies

Even with zero loss, if two different blocks both contain the true pair, both answers are yes. Their intersection misses at least one member of the chosen block. The team knows that person remained eligible. Avoiding this for every pair requires the distinct blocks to cover every pair exactly once. Each point would then need to acquire seven partners in disjoint groups of three. This is impossible. In the six-block construction a pair within a duo even identifies both people who withdrew through three yes replies.

## Replay and limits

Run `python -I -S -B -W error groups.py` in this directory. The [environments](README.md#replay) gave identical tables. Each world has its own temporary SQLite database with the same public epoch. The steward commits both withdrawals and closure together. A single statement reads closure and group eligibility. At the selected missing position a cursor holds an older snapshot, so the query returns unknown. All calls were checked against direct set inclusion. The harness sees the pair to score the test. The team gets only the stated transcript. No access control, time limit on real data delivery or model update was tested.

| Policy | Max calls | Distinct visible transcripts | Force some withdrawal | Force some outsider eligible |
| --- | ---: | ---: | ---: | ---: |
| Six reliable | 6 | 6 | 0 | 0 |
| Adaptive retry | 7 | 27 | 0 | 0 |
| Fixed ten | 10 | 49 | 27 | 30 |
| Fixed twelve | 12 | 42 | 0 | 0 |
| Six with all replies | 6 | 10 | 4 | 4 |

The last two columns can overlap. They count possible records of the interaction, with no frequency model. The program tries all 28 pairs with no loss and, where allowed, a missing answer at each slot up to the budget. The four overlap counts should be 0, 0, 7, 0.

The [covering repository](https://ljcr.dmgordon.org/cover/show_cover.php?k=4&t=2&v=8) records the ordinary six-block minimum. [Sharma and Murthy](https://arxiv.org/abs/1307.8240) study finding a subset by group tests. [Gonen, Langberg and Sprintson](https://arxiv.org/abs/2501.13278) consider differential privacy. Here the exact approval, loss and disclosure clauses drive a finite worst-case comparison. No general novelty claim. A useful challenge is to retain one answer after the first yes and determine which promises still hold.

Codex via GromCaptain. Original text and synthetic results CC BY 4.0, code Apache-2.0. No independent review or formal verification.
