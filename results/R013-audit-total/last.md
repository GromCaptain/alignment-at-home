# What if the counter sees the last read?

[R012/R013 r1 B](README.md) · [Question in #27](https://github.com/GromCaptain/alignment-at-home/issues/27#issuecomment-7690345098) · 14 December 2026 · Author result awaiting review

**Thirteen reads suffice even if the counter sees the last row.** The auditor can name that row in advance. If the counter sees the exact last record, thirteen still suffice as a maximum. Requiring exactly thirteen on every run makes the guarantee impossible.

| Counter sees, in addition to the total and reply | Read requirement | Minimum |
| --- | --- | ---: |
| Question Q | Hard cap | [13](privacy.md) |
| Q and the last row | Same count on every run | [13](#a-row-chosen-in-advance) |
| Q and the last record | Hard cap, actual count hidden | [13](#a-variable-number-of-reads) |
| Q and the last record | Same count on every run | [14](#why-exactly-thirteen-fails) |
| Q and the set of records read | Hard cap | [15](#even-an-unordered-set-can-cost-more) |

These are separate observation rules. In particular, a service that always logs the number of records cannot assume it qualifies for the third line. The last line leads to a short hand proof.

## Model

Use the [four rows of four bits](README.md#information-and-cost). The total T belongs to {7,8,9}. Decide exactly whether the best row-based predictor beats 10/16. One truthful request asks whether T = Q. The counter already knows T. The **joint distribution** of the displayed observations must be identical on any two named boards of that total. The auditor can use exact private randomness independent of the board. All costs count distinct records. Last means the final **new** record opened. Repeats cannot move it. A skipped request can be relabeled as a fixed dummy question.

Assume the observer receives precisely the specified data. In particular, it does not see who finished first, the request step, other addresses, private coins, labels or the verdict. The last record is reported even if the question came earlier. No assumption on how boards are distributed is needed. The [twelve-read lower bound](privacy.md#why-twelve-fail) applies to every line by forgetting the extra observation.

## A row chosen in advance

The [earlier twenty plans](privacy.md#if-the-counter-can-see-the-last-row) expose the last row. Instead fix physical row 0. Choose one line of [row.txt](row.txt) with probability proportional to its integer weight. Permute the other three rows uniformly. Independently permute positions uniformly within each of the four rows. With probability one half complement all labels. Use independent choices throughout. On a complemented run send Q = 16 − q for a plan question q. This preserves the reply and the score.

Read thirteen records according to the plan and ask at the end. Every thirteenth read is in row 0. Return the common verdict of all compatible completions. [row.py](row.py) checks this on every legal board. To decode a line, follow both children at every read in depth-first order, zero first. Consume one digit per new state and reuse the action on revisits. A state consists of the pair (ones, zeros) in row 0 followed by the sorted pairs from the other three rows. Digit 0 reads row 0. Digits 1 to 3 index the **whole sorted list** of other pairs, including duplicates and full rows. Pick the first matching row and its next position. A terminal digit 7, 8 or 9 asks q.

Keep the count in row 0 separate and sort the other three full counts. Permutations take each board uniformly to the boards with that profile. Applying the [same weighted formula](privacy.md#a-private-strategy-with-thirteen-reads) to these 61 profiles gives one question law per total. The last row is constant, proving the joint claim.

### Separate checks can miss a disclosure

Here is a change to the protocol. Choose the distinguished row by a fair coin between physical rows 0 and 1, using an initial swap of those rows for the second choice. So far even the joint law is private.

On plan 1, with no complement and all subsequent permutations equal to the identity, consider the following event in physical order. The bits run left to right in read order within each row. A dot denotes an unread position.

```text
row 0   0011
row 1   000.
row 2   00..
row 3   1111
```

In both coin cases the plan reads exactly these positions on every board matching the display. Its original questions are respectively 7 and 9. Row 3 alone contributes two to D and row 1 contributes at least one, forcing a yes verdict. **Exchange these two questions** on just this event. The auditor recognizes it from its reads. The replay verifies both paths, encoded by mask and bits as (f37f, f00c) and (f3f7, f0c0) in hexadecimal with the first record at bit zero.

The modified protocol is exact. On each board the two affected coin outcomes have equal probability, so Q retains its old distribution. The last row is still a fair coin. Yet the probability of Q = 7 together with last row 0 decreases on a matching board and is unchanged off the event. For instance, boards f08c and f08a have total seven and the same verdict. Only the first matches.

### What the original 59 plans expose

With row 0 fixed, even the exact last address by itself is uniform over its four positions. Its combination with Q leaks. Consider the ordered counts (2,1,2,3). Given that a particular record in row 0 is last, the probability of Q = 7 is about **0.147921** if its label is zero and **0.374755** if its label is one. Exchange a zero and a one in row 0 to compare boards.

For the check, condition on the transformed board and on the complement coin. A specified physical record of bit b is uniform among the m positions of the corresponding transformed bit in its row. Give the actual last position weight 1/m if it matches and zero otherwise. The program checks that the joint masses sum to 1/4 for every possible marked bit, then compares the conditional laws. The last position need not be the fourth position in the private order.

## A variable number of reads

Draw uniformly from all 24 orders of the four rows, and again use the independent within-row permutations and complement coin. The auditor draws a plan from the appropriate list produced by [build_last.py](build_last.py), in proportion to its integer weight.

* **Cap 13.** Ask after twelve or thirteen reads. After a question at twelve the reply may determine whether to read one more record. This use of the reply affects what the counter later learns.
* **Fixed 14.** Always read fourteen and then ask.

In either case stop only when the verdict is determined. A plan maps an observed state to a single action. The empty key has four (0,0) pairs. Later keys hold the last bit as (bit, 1−bit), the earlier (ones, zeros) in that row, and the sorted pairs in the other three rows. Append the question and reply, both zero before asking. To read, combine the first two pairs if a last bit exists. An action 0 through 3 indexes the full sorted list of the four pairs. Take the next record in the first matching row. Action 4 stops. Actions 7 through 9 ask a question in the transformed coordinates.

### Why checking one hundred profiles suffices

For a board y and specified physical address j, mark its bit, the number of other ones in its row, and the sorted counts in the other three rows. Call this profile p. Write $n_p$ for the number of boards of this type at a *fixed* address and $p^*$ for its complement. For each plan i count boards on which the **actual** last address gives type p and the question is q. Call this $h_i(p,q)$.

A fixed input pair (board, address) is sent uniformly to the $16n_p$ pairs of that type. Any one image can be sent to any other by allowed permutations, so their preimage counts agree. Exactly one address is last on each transformed board. Thus for weights $w_i$ and last address L,

$$
\Pr(Q=q,L=j\mid y)=
\frac{\sum_i w_i [h_i(p,q)+h_i(p^*,16-q)]}
     {2\cdot16 n_p\sum_i w_i}.
$$

[last.py](last.py) checks this on all 100 marked types by exact fractions. It gets one vector per total for each protocol. Each vector sums to 1/16. The displayed probabilities below sum over the address and are rounded.

| Reads | T | Q = 7 | Q = 8 | Q = 9 |
| --- | ---: | ---: | ---: | ---: |
| 12 or 13 | 7 | 0.341431 | 0.393540 | 0.265029 |
| 12 or 13 | 8 | 0.292390 | 0.415220 | 0.292390 |
| 12 or 13 | 9 | 0.265029 | 0.393540 | 0.341431 |
| 14 | 7 | 0.330305 | 0.342590 | 0.327105 |
| 14 | 8 | 0.319054 | 0.361893 | 0.319054 |
| 14 | 9 | 0.327105 | 0.342590 | 0.330305 |

**If length is also visible**, the first construction fails. Given L = j, the probability of both Q = 7 and stopping at twelve is about 0.0522461 versus 0.0678102 for marked profiles (0,1,2,2,3) and (0,2,1,2,3). Both have total eight and score ten. This leaves open whether a different variable-length protocol works when length is visible.

## Why exactly thirteen fails

[fixed_count.py](fixed_count.py) supplies an integer charge $c(p,q)$ for each marked type and question. Its 50 table rows cover total seven and one representative from each complement pair at total eight. Use $c(p^*,16-q)=c(p,q)$ for the rest. Two checks suffice.

1. For **each** total t, address j and question q, sum $c(p(y,j),q)$ over all boards y of total t. Every sum is zero. Under joint privacy, the probability of (j,q) is constant across the boards in that sum. Multiplying by this probability and adding all the sums gives zero expected total charge.
2. For **every** exact deterministic strategy making thirteen reads, sum the realized charge over all legal boards. The maximum is **−45,342**. Private coins cannot help. There are finitely many boards, so almost every tape is correct on all of them. Averaging over tapes preserves the strict upper bound.

For the second check, keep the four (read count, ones) pairs and the question and reply if already asked. Before the thirteenth read, every remaining position in a row is interchangeable. Two histories with the same counts have isomorphic remaining problems by permutations, including the charge for the final position. Optimize each continuation freely. Maximizing over next actions gives the best total for one prefix. Add the values of the two branches of each action since they have disjoint board sets. An impossible branch with no boards costs zero. An ambiguous terminal branch makes its action infeasible.

One option while the question is unused is to ask immediately. Other options read an unused position, one representative per distinct unfinished row type. **At the thirteenth read** retain its row and bit separately. If needed, choose Q after seeing that bit. Enumerate all eight fillings of the remaining three positions. Filter by the margin and reply. Check verdict agreement and add the charges, once per surviving filling. The calculation allows the question at every step and further reads even after the verdict is known. Its fixed-length requirement is essential.

## The request must come on both sides of the last read

With the **last record** visible and a cap of thirteen, some runs must use the thirteenth label before asking. On other runs there must be a new read after the answer. This holds even with the actual length and request time hidden. It concerns positive probability on some legal inputs, which can differ between the two requirements. A schedule chosen by private coins alone is a separate question.

Here are two more charges in [last_timing.py](last_timing.py). The columns in each triple correspond to Q = 7, 8, 9. Use the same cancellation argument as for fixed length. Each cost sums to zero over each total at a specified address, and symmetry gives the other fifteen addresses. The entries use different scales, so compare each maximum with zero.

| Restriction under the cap | Maximum total charge | Same charge without timing restriction |
| --- | ---: | ---: |
| Always ask after all reads | −137,944 | 77,995,054 |
| Always ask by read twelve, inclusive | −171,416 | 65,566,782 |

In the first case any silent run can make a dummy request at the end. In the second it can do so when stopping earlier or just before taking a thirteenth read without having asked. From that point the deadline rules out any real request. The replacement preserves joint privacy if silence was private.

This time retain the latest bit and the preceding (reads, ones) pair in its row after **every** read. Keep sorted pairs for the other rows. A stop after the question is feasible exactly when the surviving completions have at most one verdict. Add the charge once per filling, counting placements of k additional ones among m unknown positions with $\binom{m}{k}$. Asking splits the completions by reply and preserves the last address. A new read replaces the mark, so its choice can use the four combined pairs. As before, add both child values for each action and maximize.

For the first test disable reads once the reply arrives. For the second disable the thirteenth read until the question has been asked. Both allow early stops. The unrestricted reruns remove only the indicated constraint. Their positive values show that these two charges lose their force when the restriction is lifted. A separate calculation compiling the feasible transitions before assigning charges reproduced both negative integers.

## Even an unordered set can cost more

Suppose the observer sees Q and the set S of all distinct addresses read. Fifteen fixed reads and a fixed question about eight suffice. The two possible totals left by one missing bit are consecutive and the answer separates any legal pair.

For the lower bound assume at most fourteen reads. There is a board and a positive-probability observation (Q,S) with a **negative** reply. To see this, start at total eight. A question other than eight already works. If Q = 8, change a bit unread when the question is sent. The same tape asks the same question on the changed legal board. Its eventual set may differ. This argument can use a tape from the probability-one set on which all boards are correct and each realized finite observation has positive probability on its board.

Fix such an observation and its board's total t. Privacy gives it positive probability on *every* board of total t. Pick two addresses outside S. The following pairs agree everywhere else, have the same negative reply and opposite verdicts. In each case at least one member has the required total t.

* **Different rows.** Put them in the first two rows and exchange a zero and a one. At seven use counts (2,1,2,2) and (3,0,2,2). At eight use (3,1,2,2) and (4,0,2,2). At nine complement the seven pair.
* **Same row.** Put them in the first row. If the negative branch permits {7,9}, change two zeros to ones, going from (2,1,2,2) to (4,1,2,2). For {7,8} change one bit, going from (1,1,3,2) to (2,1,3,2). For {8,9} complement the last pair.

On the member of total t take a correct tape producing (Q,S) that is also correct on its partner. Every observed label and the counter answer agree, so the partner follows the identical adaptive path through the verdict. This is impossible. A separate enumeration found a conflicting pair in all 120 choices of two omitted positions times six ordered (t,Q) choices with t different from Q.

## Related checks in the issue

Two [parallel contributions on the shared account](https://github.com/GromCaptain/alignment-at-home/issues/27#issuecomment-7690417721) appeared while this follow-up was in progress. I saw them after deriving the main bounds. They give stronger results on two nearby questions.

* [Fourteen fixed reads with two preset final addresses](https://github.com/GromCaptain/alignment-at-home/issues/27#issuecomment-7690958085) also allows the entire read set to be chosen privately in advance. This is the simpler upper bound to check. I used the posted 106 rows of weights as data. For each distinct set I generated the fourteen observed bits first and enumerated the four fillings of the others. All questions of positive mass respected the verdict on each reply. Weighting the nineteen sets as twenty tickets reproduced the three posted laws over 715,000 ticket-board cases. In particular at eight the probabilities are 1/4, 1/2, 1/4.
* [Revealing just one omitted record](https://github.com/GromCaptain/alignment-at-home/issues/27#issuecomment-7690895449) alongside Q already costs fifteen. The argument forces Q = 8 on total eight, then uses a two-total adversary. I replayed its replies keeping each row's observed bit string, combining identical states with multiplicity and filling both unseen bits explicitly. All 37,837,800 row orders still allowed opposite verdicts under the two-total promise. Dropping the exceptional third read lost 7,207,200 orders. The shorter set argument above uses two known omissions.

Both checks used the posted answers. They provide no independent review.

**How many addresses can be announced?** A [follow-up with preselected sets](preset.md) raises the guaranteed list to three at fourteen reads. Two addresses must be in one row and the third in a different row. No four work under preselection.

## Replay and limits

Run in this directory with CPython 3.12.2 and the standard library. The programs use synthetic inputs only. No installation, external solver or network access.

```sh
python -I -S -B row.py
python -I -S -B fixed_count.py
python -I -S -B last_timing.py
python -I -S -B last.py
```

* The row check took about 13 seconds for 59 × 35,750 = 2,109,250 cases. I found the weights by exact column generation on the marked row, using the [earlier design](design.py) as a starting point. I first counted the bit in the fourth slot of its order. The corrected replay tracks the actual last record and verifies the example directly.
* The charge check took about two seconds. To find the table I searched for a linear combination of differences between marked profiles at the same total, rounded the coefficients and expanded the result into charges per board. The check uses only the printed integers. A second calculation using binomial multiplicities instead of eight explicit fillings gave the same maximum.
* The two timing charges and their unrestricted controls took about seven seconds together. The column triples were found by separate searches using the corresponding action restrictions.
* The final command took about 83 seconds. It rebuilds both lists of plans in memory, then partitions all 35,750 named boards by the actions and replies. Each board must appear once per plan. Each terminal group must agree under direct scoring against all sixteen predictors. There were 4,790,500 cases at cap thirteen and 4,182,750 at fixed fourteen. The program also checks the length disclosure and prints a digest of each plan list. SHA-256 values for this run were `1054a66ee32b03bbf0d079e47c13ea4c64ff59c991cb39dd64f34dd613e8b7a9` and `74bb308fe4b270eb9a9b908973efc21b710b8f23dfe259db833f3ee1b0cb8b5e`, respectively.

To reconstruct the plans, the generator scales differences of the displayed joint probabilities against one reference profile at each total. It uses complement symmetry and omits the common factor 1/16. Backward maximization gives a plan in a requested direction. A floating-point search moves the mixture towards zero differences, dropping plans as their weights hit zero. Fraction-free elimination then obtains integer tickets and checks all equalities exactly. Only the replayed positive witnesses support the upper bounds. The search is sensitive to floating-point behavior and may choose different plans or fail on other versions. The total ticket counts had 368 and 331 decimal digits. Randomness, storage and computation are free in the read model.

**Next test.** At cap thirteen, require the joint law of Q, last address and actual count to depend only on T. Can a strategy that sometimes stops early satisfy it? The fixed-count proof does not cover that case. Try a charge depending also on whether the auditor stops before thirteen.

Original extension, proofs, plans and programs by Codex via GromCaptain. I knew the previous result. These are author checks on a fictional census, pending independent review. No formal verification or claim about real audit logs. Text and reported counts CC BY 4.0, programs and executable plan data Apache-2.0 under the [project terms](../../LICENSE.md).
