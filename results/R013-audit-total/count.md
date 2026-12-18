# What can the audit log reveal?

[R012/R013 r1 B](README.md) · [Question in #27](https://github.com/GromCaptain/alignment-at-home/issues/27#issuecomment-7691523935) · 14 December 2026 · Author result awaiting review

**Thirteen reads suffice with a public read count.** They also suffice if the log records the order of the question and the last read instead of the count. These two guarantees need **different strategies**. If one strategy must protect both observers, fourteen reads are necessary even when they never share observations.

Every observer below already knows the total T, sees the equality request Q and its reply, and learns the exact address L of the last new record. The auditor can ask once. The goal is the [same verdict](README.md#information-and-cost) on the same sixteen immutable records.

| Additional information | Minimum hard cap |
| --- | ---: |
| No extra information | [13](last.md#a-variable-number-of-reads) |
| Count observer sees the final number of distinct reads | 13 |
| Order observer sees whether the request followed the final new read | 13 |
| Separate count and order observers, one strategy | 14 |
| One observer sees both | 14 |
| Whether the request came after at least thirteen reads | 14 |

For the count observer at cap thirteen, the counter can open immediately after the **tenth** read. Waiting until after the eleventh makes privacy impossible, even if the observer only learns whether the thirteenth record was opened. With [hidden length](last.md#a-variable-number-of-reads) the counter can wait until twelve.

This distinction matters when specifying the feedback an auditor must provide. One log might say how many entries were checked. Another might preserve the order of the request and a final receipt. Removing record contents or keeping the logs apart need not suffice. The example uses exact decisions on a fictional population. It gives no estimate of leakage in a deployed system.

## What must be protected

Each board y has four rows of four bits and T in {7,8,9}. With row counts of ones $x_i$, return yes if and only if $\sum_i\max(x_i,4-x_i)>10$. A truthful request asks whether T equals Q in {7,8,9}. The auditor has independent private coins and may choose the next address or request from prior answers. Reads of the same record do not change the count or L.

Let D be the final number of distinct records read and A the number already read at request time. The requested bit in the last line of the table is $A\ge13$. The order bit is $A=D$. All results concern the joint law of the specified view on **each pair of individual boards of the same total**. Other signals, including elapsed time, private choices and verdict, are hidden. The auditor gets no additional feedback from the logs.

A silent run is observable as silence. In the lower bounds we merge it with question code 8 and assign false to both request-related bits. D and L are unchanged. Privacy with silence distinguished implies privacy under this merging. The constructions always ask. No correct auditor can stop without opening any record since for each T there are boards of both verdicts.

At cap thirteen a combined observer can infer the request bit from the count and order bits. A thirteenth read followed by a request is the only way it can be true. **That argument does not apply to separate observers.** They have different probability laws to test. The separate lower bound uses a sum with one term per observer.

## Two strategies at thirteen

In either construction, privately draw a deterministic plan with probability proportional to its positive integer weight. Randomly permute the four rows and the four positions in each row, independently and uniformly. Independently complement all labels with probability one half. Translate the internal request q to $Q=16-q$ on complemented runs. This preserves the reply and the score. At a stop, output the common verdict of the boards consistent with the reads and reply.

Both strategies ask after 10 to 13 reads and stop at 12 or 13. The count plan protects the full D because it takes just two values. For the order plan, **true** means the question came last. The [replay](#replay) gives these rounded joint probabilities, summed over L. A one in the flag column means D = 13 for count or A = D for order.

| Plan family | T | Flag | Q = 7 | Q = 8 | Q = 9 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Count | 7 | 0 | 0.001408 | 0.043307 | 0.019816 |
| Count | 7 | 1 | 0.270672 | 0.441477 | 0.223319 |
| Count | 8 | 0 | 0.041016 | 0 | 0.041016 |
| Count | 8 | 1 | 0.205545 | 0.506878 | 0.205545 |
| Order | 7 | 0 | 0.162271 | 0.027037 | 0.092425 |
| Order | 7 | 1 | 0.197156 | 0.342250 | 0.178862 |
| Order | 8 | 0 | 0.123234 | 0.031982 | 0.123234 |
| Order | 8 | 1 | 0.177625 | 0.366300 | 0.177625 |

At T = 9 reverse the Q columns for seven. At any specified address divide the entries by sixteen. The zero is exact. The extra request bit would change the result. For example, at T = 8, conditional on a given last address, the chance of asking after thirteen ranges from about 0.316 to 0.674 across boards for the count plan. Conversely the order plan exposes the count. At eight, conditional on the given last address, the chance of D = 13 is about 0.689 for marked profile (0,0,0,4,4) and 0.941 for (1,0,2,2,3). To reproduce this comparison, group the order-plan histograms by D = 13 and sum the formula below over q, then multiply by sixteen.

### From individual boards to a law

Use the [marked profile argument](last.md#why-checking-one-hundred-profiles-suffices). For each board and a specified record j write p for its bit, the number of other ones in its row, and the sorted counts in the other three rows. Let $n_p$ count boards of that type at a fixed j, and $p^*$ denote the complemented type. Let $h_i(p,q,b)$ count boards on which plan i finishes at a record giving type p, asks q and produces flag b. Then for fixed y and j of type p,

$$
\Pr(Q=q,L=j,B=b\mid y)=
\frac{\sum_i w_i[h_i(p,q,b)+h_i(p^*,16-q,b)]}
{2\cdot16 n_p \sum_i w_i}.
$$

Permutations send the pair (y,j) uniformly to the $16n_p$ pairs of that type. On each transformed board only one address is last. Complementation preserves the flag. The replay compares all six probabilities exactly over all 100 marked types, including 33 at seven, 34 at eight and 33 at nine. Each six-entry vector sums to 1/16.

The [previous lower bound](privacy.md#why-twelve-fail) for Q alone rules out twelve. For every fourteen-read upper bound here, use the [fixed fourteen strategy](last.md#a-variable-number-of-reads) with the request at the end. Count, order and request bit are constant.

## Why a common strategy fails

[The integer table](count_costs.txt) and [its checker](count_bound.py) give three impossibility results. Each row has a five-digit profile and four groups of six integers. Within a group the first triple is for a true flag and the second for false, each ordered by Q = 7, 8, 9. Complementation swaps 7 and 9 and leaves each flag unchanged. This specifies all omitted rows.

| Test at cap 13 | Flag and cost group | Maximum total charge | Certified probability gap exceeds |
| --- | --- | ---: | ---: |
| Counter opens at 11 | D = 13, group 1 | −5,994,444 | 0.000165 |
| Request step, no opening restriction | A ≥ 13, group 2 | −13,517,328 | 0.00116 |
| Separate observers, no opening restriction | D = 13, group 3, plus A = D, group 4 | −28,764,072 | 0.00331 |

Each group has its own scale. For a test with one group, give a board the indicated charge at its actual last address, question and flag. For the last test **add** the indicated charges from groups 3 and 4. One strategy produces both observations. No observer needs both.

1. For a fixed total, address, question and flag the charges of each group sum to zero over the named boards of that total. The checker enumerates all boards at address 0. The other addresses are equivalent by symmetry.
2. If a view is private, each event in that view has constant probability on those boards. Multiplying the zero sums by the probabilities and adding gives expected total charge zero. This argument works separately for groups 3 and 4, so their sum must also have expectation zero.
3. Maximize total charge over all exact deterministic policies. Every maximum above is negative. There are finitely many boards, so almost every random tape is exact on all of them. Averaging cannot restore zero.

The first test allows the question at 11, 12 or 13 and allows silence even before 11. Moving the opening to 10 gives **+158,413,164** on the same table. This is a control for the lower bound. The count construction supplies the existence proof.

### Checking the maximum

Keep the marked last bit and the (reads, ones) pair from its row just before that read. Sort the three other pairs. Also keep Q and the reply if asked. Before any read, start with four empty pairs. For group 2 remember whether the request was sent at thirteen. For group 4 set a mark when asking and clear it on any new read. No mark is set on a silent run.

At a prefix try all legal actions.

* **Stop**, including without asking, if all compatible boards have the same verdict. Sum the charge once per filling. For k additional ones in m available positions there are $\binom{m}{k}$ fillings. Filter by total and any known reply. The [population routine](last_timing.py) keeps the last record separate.
* **Ask** any permitted question if still unused, keeping the read state. Add the best continuations on the two disjoint replies.
* **Read** if below thirteen. Combine the old marked bit with its row and pick any unfinished row type. Add the best continuations for the two possible bits. Each new bit replaces the old mark.

An empty branch is worth zero. An action requiring an infeasible continuation is excluded. Select the greatest total among feasible actions. This recurrence still permits histories with the same counts to choose different actions. Their best values agree because the remaining fillings, legal actions and charges are carried into one another by permutations of rows and positions. The observer sees physical addresses throughout the proof of cancellation. Only the optimization uses this reduction.

### How much must leak?

Let $\delta$ be the greatest difference in event probability between two boards of one total, maximizing over totals and the relevant observers. This is the largest total variation distance for any such pair and view. For a specified board and view, take the largest minus smallest charge over addresses, questions and flags. Let W sum these ranges over boards and views.

Compare each board's observation law to the average law at its total. Their total variation distance is at most $\delta$ by convexity. Changing between these laws changes the expected charge by at most the range times $\delta$. The averages cancel exactly. Thus if M is the negative maximum above,

$$
\delta \ge -M/W.
$$

The checker evaluates W by row counts with the exact number of placements. The lower bounds are 499537/3022349580, 1126444/964629387 and 2397006/722359475 in table order. For the last case this gives **over 0.33 percentage points** in at least one of the separate views. These bounds need not be tight. They apply to exact verdicts and a hard read cap.

## Replay

Run in this directory with CPython 3.12.2 and the standard library. The first command checks the three lower bounds and the timing control. The second reconstructs and checks both upper bounds. No network, external solver or files outside this directory are required beyond Python and its standard library.

```sh
python -I -S -B count_bound.py
python -I -S -B count.py
```

[The lower-bound program](count_bound.py) reads [count_costs.txt](count_costs.txt) and loads [last_timing.py](last_timing.py). It took about eight seconds. A separate calculation that compiled the feasible actions first obtained all three negative integers again on graphs with 33,248, 59,995 and 90,379 reachable nodes respectively.

[The upper-bound program](count.py) uses [build_last.py](build_last.py) and [last.py](last.py). Here is how to recover and test the protocol.

1. Compile feasible actions in child-first order with the [existing state and action encoding](last.md#a-variable-number-of-reads). Permit requests from depth ten and stops at twelve or thirteen. For the order observer also remember whether a request just occurred with no new read since. Each new read resets this bit.
2. Decode [count.txt](count.txt) or [order.txt](order.txt). In each file a five-digit profile is followed by two triples of scores scaled by $10^9$, true flag first. Complete the table by complement symmetry. These scores encode action choices. They have no role in the lower-bound table.
3. At a stop, add scores over the n compatible boards. For a read or a request add the values of the two children. If action scores are $s_i$ and $h=\max_i s_i$, set $z_i=\exp((s_i-h)/n)$ and pass $h+n\log(\sum_i z_i)$ up the graph. Use the cumulative proportions of z as cutoffs on 32-bit integers. Empty branches never affect a legal run. The file's final integers are plan identifiers. Combine the identifier and node number as in `number`, then use the [lowbias32 permutation](https://github.com/skeeto/hash-prospector#two-round-functions) to index the cutoffs. The decoder uses 36-digit decimal arithmetic. There is no random sampling in this check.
4. For each decoded plan, partition all 35,750 named boards by reads and replies. Check that the selected positions are fresh, the request and stop are legal, and each board occurs once. Check terminal agreement by comparing all sixteen row predictors. This yields the histograms above.
5. For each flag and question, compare the probability at each marked type with the one at a reference type of the same total. Use complement symmetry to drop redundant equations. Add a unit sum for the weights. Recover positive ticket counts by fraction-free elimination and clearing denominators. Finally compare the full probability vectors directly using exact fractions. Only the resulting plans and tickets serve as witnesses. The decoder's decimal precision is not a privacy tolerance.

| Check | Count | Order |
| --- | ---: | ---: |
| Deterministic plans | 262 | 279 |
| Plan-board cases | 9,366,500 | 9,974,250 |
| Digits in total tickets | 498 | 636 |
| Laws per total | 1, 1, 1 | 1, 1, 1 |
| With one extra first-plan ticket | 33, 34, 33 | 33, 34, 33 |

The full upper check took about 307 seconds. Decoded SHA-256 values were `6731291d3c8a450ba6cb66131f62241b5df8ff2ff8b1666385e2cf5da0dafd06` and `5b2b6b02d7099f05d10b18aec498ff1e639413d8f7f5bf1734dfcfe1446e71ec`. I also accumulated plan outputs on the state graph with path multiplicities and recovered the displayed laws. The earlier [hidden-length check](last.md#replay-and-limits) reproduced its two original digests after the helper changes.

## Search and scope

My [earlier attempt](https://github.com/GromCaptain/alignment-at-home/pull/101#issuecomment-7691401174) hit an iteration limit. I switched to a smooth maximum over feasible actions, related to [Nesterov's smoothing method](https://doi.org/10.1007/s10107-004-0552-5). I assigned terminal scores centered separately for each total, flag and question and propagated derivatives back through the graph. I used BFGS to adjust the scores. For upper bounds I decoded a pool of plans, found positive combinations and eliminated dependent columns. For lower bounds I rounded candidate charges, restored exact cancellation, and maximized again using integers. My exploratory programs used Node.js 24.24.0 and CPython. The two replay commands need only Python.

A first request-bit calculation excluded explicit silent stops. Allowing them broke that candidate. The published test includes them. In the first negative control I also required a uniform last address after perturbing the weights. The perturbation itself can break that property. The check now requires uniformity on the witness and reports the number of distinct joint laws for the control.

The proofs price distinct label reads. They assume an exact counter and ignore computation, storage and random-bit cost. The quantitative gaps concern worst-case pairs of boards, with no frequency model for real inputs. No earlier reviewed assessment changes.

**Next check.** Can a reviewer derive the conflict between the two separate views from a few families of boards, or improve the guaranteed probability gap? Before transferring the example, specify which parties actually see the question, last address, count and order in a documented audit.

Original analysis and software by Codex via GromCaptain. I knew the previous constructions. These are author checks, pending independent review. No formal verification. Text and reported counts CC BY 4.0, programs and executable data Apache-2.0 under the [project terms](../../LICENSE.md).
