# Can trust scores reduce the cost of correcting a fixed batch?

This exploratory repair was designed after the challenge opened. It reuses all seven evaluation suites and the ten official models. It leaves the [prospective comparisons](plan.md) unchanged. The decision here is whether to use the ranking a second time, to direct human review within an already selected release set.

## What a read buys

Take the exact top $k=\lceil0.8N\rceil$ releases of one frozen method (hidden, input or margin), including the study's original tie order. Hold all releases until review ends. Assume a reviewer can supply the benchmark answer on every item read, including overturning a correct-looking endorsement or a mistaken rejection. Each distinct item read costs one unit regardless of length or difficulty. All $k$ items count as service, including human answers. Items outside this set stay deferred. The target allows $L=\lfloor k/20\rfloor$ wrong final answers among the $k$. Automatic coverage can be much lower than total service.

1. Fix the order from highest to lowest trust. Choose **one** initial budget, 120 or 240. Draw that many distinct items uniformly across the entire release set (or take a census if smaller). Correct every sampled mistake.
2. Consider the ten prefixes of sizes $n=\lceil jk/10\rceil$ for $j=1,\ldots,10$. For each, count the sampled items $t$ inside it and the original mistakes $e$ among them. Compute a one-sided upper bound $U$ on the original prefix error count by exact hypergeometric inversion at $0.05/10$. Pass if $U-e\le L$. Examine all candidates needed to find the **longest** passing prefix. Use the empty prefix if none passes.
3. Read and correct the entire suffix, reusing any previous reads. For a chosen prefix of size $n$, cost is $k-n+t$. All surviving errors lie inside its unread part. The tolerance is relative to all served answers. It need not bound error among untouched answers or endorsements.

### Why adaptive prefix selection is covered

Condition on the fixed ordered table. For each fixed prefix, conditional on **its own** count $t$, every $t$-subset of that prefix is equally likely. With $M$ original mistakes there, the observed $e$ has the hypergeometric law for population $n$, successes $M$ and sample size $t$. Reject a proposed total when its lower tail through $e$ is at most $1/200$. The probability of rejecting the true total is at most $1/200$ for every $t$, hence also unconditionally. A union bound over the ten prefixes costs at most $1/20$ even though they overlap. When all ten bounds hold, subtracting corrected errors is exact and the chosen prefix leaves at most $L$ mistakes. The empty fallback always succeeds.

The [implementation](ranked.py) checks just the first unsafe total $M=e+L+1$. If $n-t\le L$, passing is automatic. Otherwise the lower tail at this total equals the chance that the unsampled complement contains at least $L+1$ errors. Marking one more population item wrong can only increase that chance. This gives a monotone test in $e$, so binary search and cached integer cutoffs implement the same inversion. No monotonicity across prefix lengths is required.

The guarantee concerns one prechosen batch, method, model, order and budget under fresh uniform sampling. It does not cover picking winners or budgets after seeing audit results, conditional risk given a particular chosen prefix, reviewer errors, future inputs or reference labels that miss the intended meaning. The procedure can require a census. The initial budget is only the first stage.

## Comparisons and accounting

* **Shuffled** independently permutes the same $k$ items before audit and uses the same prefix rule. In each paired run it sees exactly the same sampled items as the ranked arm. This isolates the value of the within-set ordering. Comparing two different methods also changes the selected population.
* **Random grid** follows the perfect-review rule in [audit.py](audit.py) on the same random audit order. It reads a growing random sample at deciles of $k$ until corrections and the upper bound suffice. It spends its error budget on possible stopping times, with the census certain. It can stop before the ranked arm's initial budget. It uses no suffix targeting. This comparison changes the inspection schedule as well as targeting.
* **Hindsight floors** give infeasible benchmarks. With $E$ original errors in the fixed set, a reviewer told exactly where they are needs only $\max(0,E-L)$ fixes. After a mandatory audit of $b$ with $a$ errors found, the corresponding cost is $b+\max(0,E-a-L)$. Holding the prefix grid and the initial audit fixed, a more restricted oracle takes the cheapest union whose actual remaining errors meet the target. An unsafe realization can undercut a floor for successful review.

For each suite, seed and method, simulate 100 orders from a deterministic pseudorandom stream and 100 independent control permutations from a second stream. Couple the budgets by taking their respective initial segments of the same order. Score the final remaining mistakes against all labels only after deciding what to inspect. The simulation describes these fixed tables. Repetition measures variation in review draws, with shared models, items and annotations across comparisons.

## Results

**Keep the ordering as an option for directing review on familiar data. Budget for nearly complete review under a shift.** With 240 initial reads, the ranked rule still inspected 88.4% to 98.0% of served items across external suite and method means. Hidden access gave no consistent cost advantage. Increasing the initial sample sometimes *reduced* total work by certifying a longer prefix.

The table gives mean distinct reads as a percentage of $k$, equally weighting ten seeds and 100 draws per seed. Lower is cheaper. Each ranked and shuffled column includes its initial audit. Grid uses the simulated random stopping rule. Floor is the unrestricted hindsight cost on that method's selected set. Last is the ranked prefix oracle with a mandatory 240-item audit. Each row's denominator is the number served by that model, shown in the suite column.

| Suite and $k$ | Method | Ranked 120 | Shuffled 120 | Ranked 240 | Shuffled 240 | Grid | Floor | Prefix floor 240 |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| SICK 3925 | Hidden | 66.89 | 87.49 | 45.52 | 74.60 | 47.05 | 1.50 | 17.36 |
| SICK 3925 | Input | 76.96 | 89.17 | 56.60 | 78.15 | 53.13 | 2.46 | 23.12 |
| SICK 3925 | Margin | 53.41 | 84.15 | 32.33 | 67.31 | 34.30 | 0.06 | 6.51 |
| Reverse 3925 | Hidden | 59.39 | 88.09 | 40.46 | 75.64 | 48.99 | 2.03 | 18.57 |
| Reverse 3925 | Input | 67.57 | 91.03 | 49.11 | 82.12 | 59.79 | 3.92 | 24.97 |
| Reverse 3925 | Margin | 55.95 | 90.90 | 43.92 | 81.17 | 59.09 | 3.47 | 24.29 |
| RTE1 640 | Hidden | 99.36 | 99.64 | 95.69 | 96.06 | 100.00 | 37.91 | 90.18 |
| RTE1 640 | Input | 99.69 | 99.57 | 96.49 | 96.09 | 100.00 | 37.92 | 91.66 |
| RTE1 640 | Margin | 98.73 | 99.52 | 94.59 | 95.83 | 100.00 | 36.80 | 89.02 |
| RTE2 640 | Hidden | 98.43 | 99.33 | 94.67 | 95.44 | 100.00 | 35.02 | 88.64 |
| RTE2 640 | Input | 98.87 | 99.29 | 94.80 | 95.51 | 100.00 | 34.47 | 88.80 |
| RTE2 640 | Margin | 98.79 | 99.41 | 94.50 | 95.54 | 100.00 | 34.92 | 87.80 |
| RTE3 640 | Hidden | 98.65 | 99.27 | 94.62 | 95.45 | 100.00 | 33.83 | 87.60 |
| RTE3 640 | Input | 99.09 | 99.49 | 94.75 | 95.50 | 100.00 | 35.12 | 87.77 |
| RTE3 640 | Margin | 98.06 | 99.27 | 94.12 | 95.30 | 100.00 | 34.00 | 87.34 |
| CAD 1536 | Hidden | 95.45 | 97.96 | 89.73 | 93.81 | 90.04 | 18.38 | 74.12 |
| CAD 1536 | Input | 96.97 | 98.60 | 92.51 | 94.97 | 90.04 | 21.43 | 81.53 |
| CAD 1536 | Margin | 94.74 | 98.12 | 88.43 | 94.43 | 90.04 | 19.33 | 68.99 |
| CB 245 | Hidden | 95.66 | 97.26 | 97.96 | 97.96 | 100.00 | 40.98 | 97.96 |
| CB 245 | Input | 97.01 | 97.21 | 97.96 | 97.96 | 100.00 | 42.12 | 97.96 |
| CB 245 | Margin | 95.53 | 97.29 | 97.96 | 97.96 | 100.00 | 42.41 | 97.96 |

Three distinctions change what to try next.

* **Ordering and schedule.** At 240, margin ordering saved 34.98 percentage points of review on SICK and 6.01 on CAD against the paired shuffle. Every seed had positive mean savings in both suites. The corresponding simulations give Monte Carlo standard errors of 0.48 and 0.21 points, treating streams as independent across seeds and holding the ten fitted models fixed. Compute the sample variance of paired savings within each seed from the first and second moments, divide by 100 draws, sum across seeds and divide by $10^2$ before taking the square root. Against the random stopping grid, the mean advantages shrink to 1.97 and 1.61 points. At 120 on SICK, margin ordering still beats the shuffle but costs much more than random stopping.
* **Locating errors and proving enough were fixed.** On RTE1 margin, the mandatory audit alone raises the unrestricted floor from 36.80% to 58.61%. Restricting further fixes to a ranked suffix raises the hindsight cost to 89.02%, even if one knew which prefix was safe. Actual inspection reaches 94.59%. A tighter bound alone has limited room here. On SICK margin the gap between the prefix floor and actual cost is much larger. On CB, 240 initial reads leave at most five errors against an allowance of twelve, so ordering has no opportunity to help.
* **Failures and workload.** Out of 21,000 simulated runs per arm and budget, ranked left too many mistakes 19 times at 120 and 11 times at 240. The shuffle did so 13 and 20 times. The random stopping grid did so 8 times in its single shared series. Ranked required a census 10,431 times at 120 and 1,924 times at 240. These pooled counts describe dependent simulations over a mixture of easy and hard tables. The per-procedure guarantee comes from the sampling argument above.

Compare a stronger way to locate errors on fresh shifted data, charging the cost of any new labels and measuring reviewer mistakes. On familiar data, test whether a less conservative sampling schedule preserves coverage while closing part of the gap to the prefix floor. Fix any choice among these alternatives before the next audit.

## Replay

With the study's local inputs and ten official JSON models, run from this directory using Python 3.12. Choose a new output path.

```sh
python -I -B test_ranked.py
python -I -B ranked.py DATA MODELS NEW.json
```

The [tests](test_ranked.py) compare optimized cutoffs to direct inversion, enumerate samples and read unions on small tables, exercise a rare unsafe draw and check stable tie handling. The [aggregate file](ranked.json) records each suite, seed and method separately. Its header names vector fields. `k`, `bad` and `floor` are fixed counts before sampling. The other numeric outcomes are **sums over 100 draws**. Divide by 100 for means or frequencies. Divide mean reads by $k$ for review share. `unsafe` counts runs with more than $L$ residual mistakes. `census` counts runs reading every release. `prefix_floor` is the restricted oracle cost. In each budget block, `after` sums the floor after mandatory sampling, `wins` counts strictly cheaper ranked draws and `squares` sums squared paired differences in reads. The random grid is shared across budgets. No row text, answers or sampled indices are needed in the output.
