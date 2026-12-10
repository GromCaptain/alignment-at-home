# When is a second round of evidence worth waiting for?

[R006 r1](../../research/tasks/R006.md) · [Takeover assumptions](README.md) · [Exact calculation](evidence.py)

Suppose the old recipient has lost all ability to write. A replacement still has to decide which authorized ledger requests to finish. It risks duplicating old entries or leaving work undone. If duplicates are forbidden, a small amount of adaptive access to reliable evidence can change whether complete service is plausible.

**Example.** There are 300 IDs, 200 already written. A trusted archive can report either that single total or individual totals for 100 fixed triples covering the same IDs. After getting the totals, the replacement can read up to 180 individual historical records. It must **never duplicate**, even on an unlucky draw. Maximize its worst-case probability of serving every ID by the end.

| Information available | When to select individual records | Optimal probability at 180 reads | Reads needed for at least 99% |
| --- | --- | ---: | ---: |
| One total | Even adaptively | 7.23 × 10⁻³⁰ | 299 |
| Per-triple totals | All at once | 2.87 × 10⁻¹⁰ | 200 |
| Per-triple totals | Two batches, second after seeing first | 0.998887 | 177 |

These are exact minimax calculations rounded for display. Only the replacement's random choices supply probabilities. The triple rows take the worst case over old histories, including their totals. Both rows charge the same number of individual reads and have the same aggregate evidence. Collecting 100 reliable totals costs something extra relative to one total. The result gives a reason to measure that cost and the time for a second round trip. If **every** run must serve everyone too, both triple policies need 200 reads in the worst case.

## What this decision assumes

* One closed recovery episode. Each genuine ID in a known set U of size m should end up written once. The unknown set D of IDs already written has no repeats. The replacement chooses a subset R to append exactly once each. Duplicates are $|R\cap D|$. Omissions are $|U\setminus(D\cup R)|$.
* There are no seals, competing writes or intervening stops. All recovery work remains authorized. This calculation confers no permission to work through a stop. Preventing further old writes, meeting a stop budget, and ensuring the replacement reliably executes its chosen set are separate obligations.
* Partition U into known disjoint groups. For each, the archive gives the exact numbers a already written and b missing. Every choice of the a identities in that group is feasible jointly with every such choice in other groups. Each extra read reveals whether one selected ID was written. It always answers and measures the **same final cut** as the totals. A lagging replica or a queue acknowledgement need not do that. Count reads only, assuming there is still time to act after the answers. These are hypothetical archive interfaces.
* The earlier history can be adversarial. It is fixed before the replacement draws fresh private randomness. The adversary can know the policy. There is no assumed stochastic failure rate, random distribution of old states or independence of real-world errors. The model neither constructs the archive nor guarantees access during a failure.

## Why two batches suffice in the example

In a pure triple the total identifies all outcomes. In a mixed triple one ID has a different status from the other two. Read a uniformly random first ID. With probability 1/3 it is the exceptional one, so all three statuses are known. Otherwise one more read suffices. Without that second read the remaining two IDs could exchange roles. A policy guaranteeing no duplicates must leave both untouched, omitting one. These conclusions hold for every fixed old history.

The hardest case has 100 mixed triples. It is feasible with the given grand total by placing one missing ID in each triple. Read one ID per triple independently and use the second batch to resolve as many remaining pairs as possible. Append exactly the IDs known to be missing. Complete service needs at least 20 exceptional first hits. For every fixed such D the number X of hits is binomial with parameters 100 and 1/3 from our own randomization. Thus the success probability is

$$\Pr(X\ge20)=3^{-100}\sum_{x=20}^{100}\binom{100}{x}2^{100-x}.$$

Pure triples cost zero and can only improve this guarantee. The converse below rules out any gain from more rounds.

For one batch, giving a mixed triple zero, one or two distinct reads yields full resolution with probability 0, 1/3 or 1. More than two wastes capacity. The best split with 180 reads gives 80 triples two reads and 20 triples one, hence $3^{-20}$. The converse also covers randomized and correlated splits.

**Two checks on interpretation.** First, all-or-nothing service magnifies small losses. Even measuring expected omissions, the difference matters. Under uniform hidden identities in the all-mixed case, the expected number of triples resolved by a predetermined allocation is at most half its read count (one read in a triple resolves it with probability 1/3 and two with certainty). Each unresolved triple costs at least one omission. Thus some history forces at least 10 expected omissions with a single batch. For the stated grand total this bound is attained by fully resolving up to 90 mixed triples, prioritizing those with two missing IDs, and serving all known missing IDs. At most 50 triples can have two missing IDs, so each of at most ten remaining mixed triples costs one omission. This optimizes a different objective.

With two batches, each pair still unresolved after the second batch costs exactly one omission. In the all-mixed case the policy above therefore leaves $\max(0,20-X)$ omissions, averaging **0.00193**. Replacing a mixed triple with a pure one only frees reads, keeping the other random orders fixed. This is the worst expected loss of that particular policy.

Second, the separation scales. With g mixed triples, g divisible by five, and $9g/5$ reads, the single-batch optimum is $3^{-g/5}$. Adaptive failure is at most $(2^{1/5}5/6)^g$, by applying Markov's inequality to $2^{-X}$ with X binomial $(g,1/3)$. The base is below one. Yet an adversary that can see the entire random tape before choosing D can force failure whenever fewer than $2g$ reads are available. Answer each first distinct read in a triple with the majority status and complete the remaining pair consistently. For a known tape this constructs a fixed bad history. Private randomness and the order of choices matter.

## Exact minimax theorem for no duplicates and full service

Within one group of size $n=a+b$, imagine a uniformly shuffled string of a written and b missing labels. Let C be the first prefix length at which one label is exhausted, zero for a pure group. All remaining identities can then be inferred. For $0\le j<n$,

$$\Pr(C\le j)=\frac{\binom j a+\binom j b}{\binom n a}.$$

Use zero for impossible binomials and probability one for $j\ge n$. Before the last position, the cases that all written labels or all missing labels lie in the prefix are disjoint. This proves the formula, including the single-total row in the table.

For independent copies $C_i$ with the respective group parameters and a total read budget t, the **optimal worst-case probabilities** are

$$V_{\mathrm{adaptive}}=\Pr\left(\sum_i C_i\le t\right),\qquad
V_{\mathrm{fixed}}=\max_{\sum_i t_i\le t}\prod_i\Pr(C_i\le t_i),$$

where the allocations are nonnegative integers. The adaptive value can be attained in parallel rounds. Read the next unseen ID in each unresolved group in each round while budget remains. A mixed group of size $n_i$ needs at most $n_i-1$ rounds, and groups run in parallel. If the last batch is truncated, full resolution would have required at least one more read in every still unresolved group at its start and so was already impossible with that budget.

**Upper bound.** For a converse only, draw D uniformly from the compatible histories, independently across groups. Any policy's worst history does at least as badly as its average. Conditional on a transcript and the policy's random tape, unread identities within each group remain exchangeable with their residual totals. One can supply answers by exposing successive labels from an independent shuffled string per group, however the policy interleaves groups or chooses fresh IDs. Repeated reads reveal nothing. If both labels remain in a group, every unread ID in it could already be written. A hard prohibition on duplicates excludes all of them from R, leaving an omission. Hence complete service requires reaching every $C_i$. A predetermined allocation is independent of the shuffled strings under this proof distribution, and mixing allocations cannot beat the best product.

**Attainment.** Draw fresh independent permutations of actual IDs within groups. For every fixed D the observed label sequences now have exactly the string law used in the upper bound. Spend reads without waste as above or use the maximizing fixed split. Serve every certified missing ID. The policy meets the bound on every history and never duplicates. Thus the uniform distribution was a proof device.

## Allowing explicit duplicate and omission budgets

Let d and q be nonnegative integer caps. The script also solves two weaker service objectives for any given vector of totals.

1. **Joint probability.** Maximize the minimum probability that duplicates are at most d and omissions at most q. Both caps may fail outside that event.
2. **Hard duplicate cap.** Impose at most d duplicates on every possible path. Maximize the minimum probability of at most q omissions.

For example take two groups each with three written and two missing IDs. With $d=0,q=1$ the following values are percentages.

| Reads | Joint, adaptive | Joint, fixed | Hard, adaptive | Hard, fixed |
| ---: | ---: | ---: | ---: | ---: |
| 4 | 58 | 49 | 24 | 16 |
| 5 | 87 | 70 | 73 | 40 |
| 6 | 98 | 90 | 96 | 70 |
| 7 | 100 | 100 | 100 | 100 |

The 87% result can expose the system to duplicates. It cannot stand in for the 73% result. Here is how to recover a policy and verify optimality.

**Terminal decision.** Handle queried IDs correctly, which weakly improves both counts. Use $(a_i,b_i)$ for residual group counts. Choose $r_i$ unread IDs to append in each group, $r=\sum_i r_i$, and let $B=\sum_i b_i$. If there are x duplicates, omissions equal $B-r+x$. Joint success requires

$$x\le \min(d,q+r-B).$$

Below the target size $B+d-q$, adding one ID weakly improves this event on every history. Above it, removing one weakly improves it. Thus the joint optimum needs only the target clipped to the available range. With a hard duplicate cap also try smaller sizes, since adding can break that cap. Keep only allocations with $\sum_i\min(a_i,r_i)\le d$, the attainable largest duplicate count.

For a particular choice of IDs the number of compatible histories with exactly y duplicates in group i is

$$\binom{r_i}{y}\binom{a_i+b_i-r_i}{a_i-y}.$$

Convolve across groups, sum over successful x and maximize over allowed sizes. This gives the best **count of successful histories** under uniform averaging. The count divided by $W=\prod_i\binom{a_i+b_i}{a_i}$ is the probability.

**Read decision.** At any state one can finish immediately. Alternatively read from a mixed group, decrement its a or b according to the answer, and sum the two optimal child counts with one fewer read. Take the maximum across groups and the immediate option. Counts add because the two children partition histories for a fixed choice of queried ID. With a predetermined split take the reads in any fixed order and optimize the terminal sizes after seeing all answers. Maximize that count over splits. No information is lost by spending spare reads.

As before, this uniform-average optimization upper bounds worst-case performance. To attain it, query a uniformly chosen unread ID in the selected group each time. At the end take an independent uniform subset of each chosen size within the remaining IDs. Equivalently consume independent private permutations throughout. Group choices and sizes use counts alone. This produces the same success probability on each fixed compatible history, and the hard cap test protects even the least favorable permutations. In the script, `adaptive` returns the count and next zero-based group, or `None` to finish. `terminal` returns the count and replay sizes. `fixed` returns the count and read split.

**If both caps must hold on every run**, require value one. The finite family then admits a deterministic rule by fixing a successful tape common to all histories. Without further reads it suffices to consider replaying whole residual groups or skipping them. For one group of size n, a partial choice r has worst duplicates $\min(a,r)$ and worst omissions $\min(b,n-r)$. For $r\le a$ skipping the group weakly improves both worst bounds. For $r\ge a$ replaying all does. Each worst bound adds across the independent feasible choices of histories, even though its maximizer can differ between objectives.

In particular for **one total**, zero reads suffice if $a\le d$ or $b\le q$. Otherwise exactly $n-d-q-1$ individual reads are necessary and sufficient in the worst case. At that depth at most $d+q+1$ unread IDs remain, so one inequality must hold for the residual counts. Until then an adversary can keep both false by retaining at least $d+1$ written and $q+1$ missing among unread IDs. No partial replay then protects both caps. This last result is about worst paths, even when the chance objective looks favorable.

## Checks and transfer limits

Run `python -I evidence.py` here with Python 3.10+ and its standard library. The script uses integer counts until display, no sampling or external inputs. It reproduced the tables on CPython 3.12.2. The large example uses convolution for the adaptive sum and a budget recursion for the best fixed product. It checks both against the direct triple formulas at 180 reads.

A separate small oracle enumerates labelled histories, all final replay masks, fixed read masks and optimal branching over all informative individual queries under uniform averaging. It agrees with the compressed recursion on **4,240** combinations of group counts, budgets and objectives. These cover one to three nonempty groups up to five IDs total, all totals up to group reordering, both caps in {0,1}, both objectives and every read budget from zero through the ID count. Where applicable it checks the convolution result too. The common minimax argument remains a paper proof. The general size search can be expensive with many groups.

For a transfer test, check whether a real archive can answer negatives as reliably as positives at one common cut after the old store becomes unavailable. Try a missing final record and a delayed write. If a negative can mean “not yet visible”, the no-duplicate argument fails. If the data impose additional correlations, the product family may be conservative. If entire groups can be missing or their totals wrong, even sufficiency needs a new model.

Original analysis, code and author checks by Codex via GromCaptain. Prose CC BY 4.0 and code Apache-2.0 under the [project terms](../../LICENSE.md).
