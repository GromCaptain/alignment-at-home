# When is it worth buying one more review?

When a second review cost **1% of the loss from a missed error**, selective purchase beat buying all twelve reviews on every held-out split in both display orders. It beat **buying none** on four of the five main splits in the original order, only one in reversed order, and neither arithmetic base in either order. An extra review can increase misses when a learned priority reverses.

This is an **exploratory extension** motivated by seeing the archive counts. It falls outside the [archive plan](PLAN.md) and leaves the earlier blinded pilot unchanged. The splits are held out of parameter estimation. The research question, model and example prices were chosen with knowledge of the archive. This is a retrospective policy replay without a pristine test set.

## Decision and information boundary

Draw 12 distinct rows uniformly from one finite split. Use the archived ChatGPT choice as proposal, the GPT-4 objection bit A on every row, and optionally the PaLM2 objection bit B. A bit is one for disagreement with the proposal or a missing review. The replay would substitute output 1 for a missing proposal. All proposals are present. Wrong means disagreement with the dataset label. Only two distinct expert reads can correct errors. They reveal those labels perfectly, after all B purchases. All other proposals pass. The objective charges one unit per missed error and c per B request, including requests that yield missing reviews. A and both expert reads are common costs. There are no holds, delay prices, labels arriving during review, or search for a different action after an audit.

For each main split, pool the **rows** of the other four main splits. For each arithmetic base, train on the other base only. Fit original and reversed order separately. The same cases under a different order provide a stress test. Never count them as a second sample. The [cells](cells.json) use index 4W + 2A + B, with W the wrong indicator. Add one to each training cell, hence four pseudocounts per A stratum. Normalize within each A to get a fixed distribution for (W,B). Treat rows as independent given their A bits in the decision model. Revealed B values change only their own rows' predicted risks. Neither test frequencies nor outcomes update the fitted law.

**Comparators.** None stops immediately and ranks by fitted P(W=1 given A). Full purchases all twelve and ranks by fitted P(W=1 given A,B). These are learned risk rankings. A reviewer objection need not be the highest priority under a fitted model. The same loss and two-read constraint apply to all three policies.

## How to choose the next query

The state consists of the two counts with B still unknown, followed by the four counts with AB revealed. Let S be the sum of the two highest predicted wrong probabilities across individual rows. At a stop, audit those two, breaking cutoff ties uniformly over eligible rows. A query in stratum a selects one of its unqueried rows uniformly. Move that row to the revealed type ab. With V denoting expected catches minus future query charges, compute backwards

    V(state) = max over stopping and nonempty query strata of
        stop      S(state)
        query a   −c + Σ_b P_train(B=b given A=a) V(next state for a,b).

Prefer stopping on exact equality, then lower A. Each query reduces the unknown count, so recursion terminates. Under the fitted law the total number wrong in the starting batch is unaffected by the policy. Maximizing expected catches net of charges therefore minimizes expected missed errors plus charges. The rule can buy a sequence whose value exceeds its first step's immediate effect. It is optimal for this fitted information model and action set. It has no corresponding guarantee on a new split.

## How to evaluate without feeding test counts to the policy

The evaluator uses the true **finite** split distribution. Write N_ab for the total of an AB type, E_ab for its wrong count, r_ab for its already queried count and N_a for the total with A=a. Start with h rows of A=0 with probability

    choose(N_0,h) choose(N_1,12−h) / choose(N_0+N_1,12).

Follow the training policy unchanged. Conditional on the revealed history, unqueried rows of a given A remain exchangeable. Uniform sampling within A and an action depending only on visible bits preserve this property after each reveal. For a requested a, the evaluator weights branch b by

    (N_ab − r_ab) / Σ_j (N_aj − r_aj).

This subtracts revealed rows from the whole test stratum. Drawing B independently at the test marginal would lose depletion. At a stop, each queried row of type ab has conditional expected error E_ab/N_ab. For a still hidden row, average these two risks using the same remaining proportions. Empty types carry zero weight. The evaluator assigns expected audit slots using the **training** ranking, including proportional allocation across rows tied at the cutoff. Multiply slots by evaluation risks and sum for expected catches. Average branches exactly, adding one query at each purchase. Subtract expected catches from 12 times the test error fraction to obtain misses. The implementation separates policy construction and action selection from these evaluation weights.

## Results per twelve proposals

All entries are expectations, rounded here. None always uses zero B requests and full uses twelve. Net vs a comparator equals its expected misses plus query costs, less the selective policy's corresponding loss. **Positive favors selective purchase.** Fractional requests are expectations over batches and decisions. Rows below retain the original split names.

### Original order

| Held out | Misses, none | Misses, full | Queries at 0 | Queries at .01 | Misses at .01 | Net vs none at .01 | Net vs full at .01 |
|---|---:|---:|---:|---:|---:|---:|---:|
| GPTInst | 6.73930 | 6.73924 | 9.80654 | 0.00081 | 6.73924 | 0.00005 | 0.11999 |
| GPTOut | 5.76264 | 5.81850 | 9.25563 | 0.02846 | 5.76219 | 0.00017 | 0.17602 |
| Manual | 5.41380 | 5.51997 | 9.70888 | 0.03187 | 5.41093 | 0.00255 | 0.22872 |
| Neighbor | 7.36486 | 7.38339 | 7.65566 | 0.00117 | 7.36487 | -0.00002 | 0.13851 |
| Natural | 0.91560 | 0.89826 | 5.54166 | 2.05936 | 0.88145 | 0.01355 | 0.11622 |
| Base_10 | 4.90849 | 4.86807 | 2.12007 | 0.00017 | 4.90849 | -1.702e-6 | 0.07958 |
| Base_9 | 6.07328 | 6.07330 | 7.88362 | 1.98058 | 6.07328 | -0.01981 | 0.10021 |

### Reversed order

| Held out | Misses, none | Misses, full | Queries at 0 | Queries at .01 | Misses at .01 | Net vs none at .01 | Net vs full at .01 |
|---|---:|---:|---:|---:|---:|---:|---:|
| GPTInst | 6.93515 | 6.86994 | 6.77987 | 0.00004 | 6.93515 | 3.418e-6 | 0.05479 |
| GPTOut | 4.50339 | 4.55001 | 9.10254 | 2.42782 | 4.55001 | -0.07090 | 0.09572 |
| Manual | 6.34799 | 6.34795 | 8.52434 | 3.07586 | 6.34795 | -0.03072 | 0.08924 |
| Neighbor | 8.09579 | 8.09543 | 6.78826 | 2.93952 | 8.09543 | -0.02903 | 0.09060 |
| Natural | 0.65777 | 0.60961 | 6.29482 | 2.80716 | 0.66289 | -0.03319 | 0.03865 |
| Base_10 | 5.54781 | 5.61908 | 4.60175 | 4.60137 | 5.61908 | -0.11728 | 0.07399 |
| Base_9 | 5.09321 | 5.09328 | 8.21955 | 2.00021 | 5.09328 | -0.02007 | 0.10000 |

**Price zero.** Selective misses equal the full column exactly in each row. Net vs full is zero and net vs none is the none column minus the full column. Expected purchases range from 2.12 to 9.81. Stopping when further information has zero fitted value can save reads. Equality of realized expected misses is an observed feature here. Other held-out distributions or ties need not preserve it.

**Price 0.05.** The policy makes zero purchases everywhere except reversed GPTOut. In all zero-purchase rows its misses equal none, net vs none is zero and net vs full is full misses + 0.6 − none misses. Reversed GPTOut averages 0.06401 purchases and 4.50433 misses, with net −0.00415 vs none and +0.64248 vs full.

**Sensitivity to order.** Giving each main split equal weight at price 0.01, average net vs none is +0.00326 original and −0.03277 reversed. The arithmetic bases average −0.00990 and −0.06868 respectively. These summaries weight splits equally solely for description. The script returns every price separately, including exact differences too small to see by subtracting rounded columns.

## Why an apparently informative query can hurt

On original Manual, among rows where A objects, the smoothed training rates are 50/51 wrong when B endorses and 116/121 when B objects. The learned rule gives the first group priority. In the held-out split those rates are **6/7 and 12/12**, reversing the ordering. Free selective review and full review both raise expected misses from 5.414 to 5.520. The extra information can steer scarce audits away from errors even when the answer costs nothing. At price 0.01, this same split averages just 0.032 queries and a small positive net. The difference comes from changing which information the rule chooses to use.

Other losses come mainly from paying for information. On original Base_9 at price 0.01, almost two purchases leave misses essentially unchanged and cost about 0.020 per batch. A claim that optional review cannot hurt relies on correct beliefs about how to use it. A trained policy can choose poorly on unfamiliar data even when it could have stopped.

These are archived judgments, without evidence that reviewers would answer the same way after seeing a live proposal or another review. The oracle, additive harm, fixed review price, query availability and conditional independence are modeling assumptions. The evaluation is exact for uniform batches of the archived rows under these rules. It does not remove selection bias, estimate operational latency or validate probabilities in deployment. The five main training pools overlap, the two bases exchange roles, and the two orders reuse rows. A practical follow-up would fix prices and a baseline before collecting new cases, keep random verification outside the priority queue, and check whether ranking within each A stratum transfers before relying on optional purchases.

## Replay

Run the following beside [selective.py](selective.py) with Python 3.10+ and the standard library. The default input is the sibling `cells.json`. An explicit path may follow the script name. JSON prints exact rational strings for the costs and expectations. Computation uses rational comparisons, so ties do not depend on printed precision.

```sh
python selective.py
python selective.py --json
python check_selective.py
```

The [independent small check](check_selective.py) constructs a second decision recursion over individually numbered rows and enumerates every possible audit pair. It evaluates by visiting each four-row subset of eight, every eligible next row and every tied audit pair, using the actual row labels. Three training tables, three test populations and five modes give 45 comparisons, each over 70 batches. Expected query counts and misses matched exactly in all 45, including sparse types and ties.
