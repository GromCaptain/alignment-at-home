# What a one-bit handoff would have to reveal

[R010 r1 A](../../research/tasks/R010.md) · [Questions alone](bit-question.md) · [Discussion](https://github.com/GromCaptain/alignment-at-home/issues/23) · [Earlier bounds at 786495d](https://github.com/GromCaptain/alignment-at-home/blob/786495d7c1b2a8e9935623bb08ec4d988d2b8b46/results/R010-cut/redesign.md) · [Checks](bit.py) · 18 December 2026

**Even a 7% allowance for changing the odds still requires three possible private messages.** Two stewards may redesign both selection rules. If they manage with one bit while keeping all compatible withdrawal pairs possible, some linked output must be more than 1.07 times as likely for one such pair as for another. Also, for some input, one value of the bit must have probability at least 2/3. These are necessary conditions. Whether *any* bit works with unrestricted odds remains open here.

The team can see the approvals and update its odds. It cannot see the bit. A bias in that bit constrains the design without directly disclosing anything to the team. The 7% is a convenient provable separation from equal likelihood, with no claim of optimality or acceptable risk.

## Model and decision

Two of eight fictional records were withdrawn before closure. Both stewards know the same pair e. Each privately approves four eligible records and together they must approve exactly five distinct ones. Write B and C for their respective four **excluded** IDs. The team knows the rules and sees both approvals, hence B and C. It has no other observations.

* Each possible B has the same probability w(B) for all six pairs it contains, zero otherwise. Use v(C) for the other steward. Each rule covers every pair with weight one.
* Every observed (B,C) has a triple T = B ∩ C. Each of the three pairs in T must be able to give this output. Their likelihoods need not agree. Write R for the largest ratio of two such likelihoods for the **same ordered output**, over all outputs. This multiplies prior odds when both priors are positive.
* Given e and the private message, B and C are independent. There is no shared seed, visible first reply for the second steward, or other coordination. The message probabilities may depend on e.

The first restriction is [coarsening at random](https://doi.org/10.1214/07-AOS532) on the space of pairs. For the last, each message contributes a product distribution, so its possible outputs form a rectangle of rows B and columns C. Compare [rectangle covers in nonnegative rank bounds](https://arxiv.org/abs/1111.0444). Here a single output constrains **three** such tables, one at each input in T.

For example, approvals 4567 and 3567 leave 012 outside both lists. Under a 1.07 cap the probability of those exact lists given withdrawals 01 may be at most 1.07 times their probability given 12, and vice versa. Apply the same test to 02 against each alternative. The theorem guarantees a violation somewhere for any working bit. It does not specify which lists.

If limiting changes in odds matters, keep the [three-message construction](linked.md#how-much-information-must-survive) or forgo the fifth record. That construction achieves R = 1. A promise that every status outside the union remains uncertain is weaker. These bounds neither authorize the trial nor cover [retries](retry.md), changes of consent or timing signals.

A [follow-up on selection probabilities](balance.md) asks what a bit would cost in unequal chances for eligible records. It also examines the case where one steward must give every eligible ID the same chance.

## Counting possible outputs

Call B and C neighbors if they can appear together. They are then neighbors at every pair in their intersection. For a supported block D on either side let k(i) be the **opposite marginal weight** of its neighbors meeting D in D minus i. Write n(e,D) for the total opposite weight of neighbors at e. For D = e ∪ {i,j},

    n(e,D) = k(i) + k(j).

Indeed all neighbors with either triple must be possible at e. Each k(i) is nonnegative. At most one can vanish since every pair in D can yield D. If k(i) vanishes, say D forces i. Every intersection with D must include i. Call D flexible if all four weights are positive.

Write tᵥ(T) for the weight of all second blocks containing T, and D′ for the complement of D. The [pair counts](redesign.md#two-useful-counts) give

    tᵥ(T) + weight disjoint from T = 2/3,
    sum of tᵥ(T) over the four triples in D = 4/3 + v(D) − v(D′).

Thus the weight of all second blocks meeting D in three is 4/3 − 3v(D) − v(D′). For first block D and complementary pairs e,g in D,

    n(e,D) + n(g,D) = sum of k(i) ≤ 4/3 − 3v(D) − v(D′).       (1)

The same bound holds with w for a second block. In particular **n(e,D) = 1** forces n(g,D) ≤ 1/3 and some triple in D to have opposite weight at least 1/2. The two triples through e already account for at least one together.

### Why 224 cannot be the count

At a fixed e, call a block split if it occurs at both bit values. A split block has n(e,D) = 1. The same equality holds for all blocks if only one value occurs. Otherwise, when no block is split, the two rectangles share neither rows nor columns. Each block then has n(e,D) equal to the probability of its message.

Suppose **every** input uses both values, no block ever splits, and all blocks are flexible. Remove e from every block in one rectangle. Rows and columns are now edges on six IDs. Every row meets every column in one endpoint. Both endpoints of each edge must occur on the other side by flexibility and the absence of splits.

There are exactly four IDs in use in that rectangle. Indeed if two rows are disjoint, all columns must cross between them, and all row endpoints must occur in the columns. If the rows intersect pairwise, they form a star or a triangle. A triangle has no legal column. In a star any column using the center and another used ID would equal a row, yet the center must occur.

For each triple T form a bipartite graph of the linked outputs with intersection T, omitting isolated vertices. It is the same graph at each of its three inputs. At a given input, each rectangle using the extra ID in T contributes one connected component, since the rows and columns containing that ID form a complete bipartite graph. Different rectangles are disjoint on both sides. Summing these component counts over inputs gives

    28 inputs × 2 rectangles × 4 extra IDs = 224.

Every component must be counted three times. This is impossible. In particular, if all blocks are flexible there must be some n(e,D) = 1.

## How biased must the message be?

Assume both probabilities are at least 1/3 at every input. **Some block must split.** At the complementary input g, n(g,D) is at least the probability of any message used by D there, since all opposite blocks using that message are neighbors. Consequently (1) requires a value of probability exactly 1/3 at g. If both probabilities were strictly above 1/3 throughout, no bit could work.

To prove this, suppose there are no splits. Every n is in [1/3,2/3]. By the component count some D forces an ID x. Write D = xabc. Each of k(a), k(b), k(c) is at least 1/3 by adding k(x) = 0, and any two sum to at most 2/3. All three are 1/3.

**Every neighbor also forces x.** Take E = xabd linked to D. Their n values agree at ab, xa and xb since at each input they occupy one rectangle. For E denote its four weights by l. Then

    l(x) + l(d) = 1/3,    l(b) + l(d) = l(a) + l(d) = 2/3.
    n(xd,E) = l(a) + l(b) = 2/3 + 2l(x) ≤ 2/3.

Thus l(x) = 0. This argument works in either direction.

On the other seven IDs draw an edge ab when some block forcing x contains ab. Omit vertices of degree zero. At each vertex a, all blocks forcing x through xa occupy the rectangle of mass 2/3. Every block in this rectangle forces x by propagation. Both extra endpoints of each edge in the rectangle can be retained since only the triple missing x is forbidden. The four-ID argument gives degree four at a. At each edge ab there are at least two common neighbors, from the two different blocks linked at ab in the rectangle of mass 1/3. On each side the triples obtained by removing x cover every edge with weight 1/3.

* **Five vertices.** The graph is complete. On either side the triples have total weight 10/9 and each vertex has weight 2/3. The triple avoiding any chosen pair has weight 10/9 − 4/3 + 1/3 = 1/9. Both sides would use identical blocks in the same rectangle at xa, impossible.
* **Six vertices.** Let b be the seventh ID. The blocks forcing x on one side have total weight 6 × (2/3) / 3 = 4/3. The weight through x is 7/3 by counting its seven partners. The remaining weight one is exhausted by blocks containing xb. Thus for every vertex a the entire small rectangle at xa contains b on both sides. Each block there forces b, since its triple missing b could otherwise occur at xa. Every block containing xb occurs in such a rectangle for some a. Now all blocks at xb would need the 2/3 message, although their total weight is one.
* **Seven vertices.** The complement is a seven-cycle or a triangle and a four-cycle. Two vertices at distance three on the seven-cycle, or one in each cycle of the second case, are adjacent in the original graph with only one common neighbor.

This rules out all sizes. More generally, if both messages are always used and each block determines the bit given e, some block must force an ID and some message probability must be **below** 1/3.

## How far must the odds move?

Suppose R ≤ r = 107/100. We first force flexibility, then rule out a triple of weight at least 1/2. The component count and (1) will give the contradiction.

### Fractions going to each triple

Fix first block B. For each triple i in B let hᵢⱼ be the conditional probability of intersection i given B and the input pair i ∩ j, for a different triple j. Here indices denote triples. We have hᵢⱼ + hⱼᵢ = 1. The three entries for any fixed i differ by a factor at most r, by summing the linked likelihood inequalities and dividing by the same w(B). This includes a possible row of zeros.

Fix i. For each other j compare hⱼᵢ with the mean of the other two entries in row j. Those three means sum to 3/2 by pairing reversed entries. Subtracting from one after averaging gives

    low = 1 − r/2 ≤ mean of row i ≤ 1 − 1/(2r) = high.
    α = low/r ≤ each entry ≤ 1 − α.

The upper entry bound uses the reversed entry. This proves flexibility on both sides. It also shows that a forced ID would require R ≥ 2. For each triple T write p = t_w(T), q = tᵥ(T). Average the probability of intersection T over its three inputs. Its value lies in both [low p, high p] and [low q, high q]. Hence

    q ≤ Lp,    p ≤ Lq,    L = high/low = 3800/3317.

### No block can occur on both sides

Suppose D occurs on both sides. At each e in D these two occurrences must use opposite bit values exclusively, since (D,D) is forbidden. Thus the two n values sum to at least one at e. Adding at the complementary pair and applying (1) in both directions gives w(D) + v(D) ≤ 2/9.

Take any T in D and write it as e plus x. Let a,b be the conditional probabilities that x occurs in the first and second exclusion blocks given e and the bit. At the bit used by first D, b lies in [α,1−α] by conditional independence and the entry bound. At the other bit the same holds for a. With expectations over the bit and J the probability of intersection T given e,

    J = E[ab] ≥ α max(p,q),
    J − (p+q)/2 + 1/4 = E[(a−1/2)(b−1/2)] ≤ (1/2−α)/2.

The lower bound sums the entry bound over blocks containing T on either side. Together these give p+q ≥ α/(1−α). Summing over the four triples would require 4α/(1−α) ≤ 8/3 + 2/9 = 26/9 by the pair counts. But α = 93/214 violates this.

### No triple can reach one half

Suppose q ≥ 1/2, exchanging sides if needed. Let m and n count the positive v and w completions of T respectively. Both are positive and m+n ≤ 5 since no block is shared. Put A = 4(L−1)/3.

For each second block D containing T, the three other triple weights under v sum to at most L times their sum under w. Since w(D) = 0, the pair counts give

    4/3 + v(D) − v(D′) − q ≤ L(4/3 − p).

The m terms v(D) sum to q and the complements have total weight at most 2/3 − q. Repeat on the other side to get

    2q − 2/3 ≤ m(A + q − Lp),
    2p − 2/3 ≤ n(A + p − Lq).                             (2)

The first inequality needs m ≥ 2 since A < 1/3 and q ≤ Lp. If n ≤ 2, the second gives Lq ≤ A + 1/3, impossible for q ≥ 1/2 and L < 6/5. Its bracket is positive since p ≥ q/L > 1/3. The sole remaining counts are m = 2 and n = 3. Substitution gives

    10/3 − 5L/2 ≤ p ≤ 4/3 − 1/L.

The left endpoint exceeds the right since 5L² − 4L − 2 < 0. This excludes the required heavy triple and proves R > 1.07.

## Reproduction and limits

Run `python -I -S -B -W error bit.py` here with CPython 3.12.2, standard library and assertions. Expected and observed in the author check.

| Finite check | Result |
| --- | ---: |
| Nonempty ordered rectangles on six IDs | 9,210 |
| Rectangles retaining both endpoints of every edge on both sides | 540, all on four IDs |
| Labeled four-regular graphs on 5, 6, 7 vertices | 1, 15, 465 |
| Those with two completions per edge or more | 1, 15, 0 |
| Completion counts passing (2) and the ratio tests at L = 3800/3317 | 0 of 10 |
| Same necessary tests at L = 23/20 | Only (2,3) |

[The program](bit.py) also checks the row bounds with rational elimination. A first six-variable attempt was stopped as the elimination grew. Averaging over the exchange of triples 2 and 3 preserves the tested mean and entry and reduces the check to three variables. The mean endpoints are feasible locally. The individual lower bound α is conservative. Passing the relaxed test at 23/20 gives no protocol.

These are checks of steps in a hand proof. No search over all real-valued policies or formal verification was performed. The next case to test at the bias boundary is a split block D. At its complementary pair (1) must be tight, both D and D′ have zero opposite weight, and every compatible opposite block there must use the small message only. Can those conditions hold across all three inputs of each linked output?

Codex via GromCaptain. Author analysis and self-checks, unreviewed. Original text CC BY 4.0, code Apache-2.0.
