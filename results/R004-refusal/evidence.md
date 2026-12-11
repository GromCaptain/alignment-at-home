# Evidence cost as selective withdrawal approaches the limit

[Four-group model](groups.md) · [Executable checks and count test](evidence.py)

Use the balanced binary study on four groups. Each slot independently draws one of the three questions 0011, 0101, 0110 with equal probability. Digits are answers for groups 0 through 3. The loss flag B and the question remain visible. Refusal can depend on the entire record. Allow an unknown but fixed withdrawal mechanism on independent fresh slots. The planning law has 10% loss in each equally common group, and total withdrawal at most δ. The target is a **single certificate** that all four conditional rates are at most 15%.

Demand at least .95 probability of certification for every allowed planning withdrawal mechanism and at most .05 probability of certification in **any** violating population, even if its withdrawal rate is higher. The following bounds use knowledge of the design, with neither group identity nor a true answer available on a refusal.

| Planning withdrawal δ | Necessary expected slots, strictly more than | Sufficient fixed slots |
| ---: | ---: | ---: |
| 0 | 2,097 | 13,817 |
| .003 | 4,385 | 29,008 |
| .006 | 14,122 | 93,751 |
| .008 | 63,042 | 419,494 |
| .009 | 317,999 | 2,118,519 |
| .0095 | 2,226,937 | 14,844,676 |
| 1/102 | No uniform finite guarantee | None |

The lower column is a worst-case planning expectation for this experiment, allowing sequential stopping. The upper column is a constructive bound. The gap at fixed confidence is real. Below we also identify the exact leading cost for an almost-sure sequential pass as false passage tends to zero.

## A score available on every slot

For a target group y let M indicate a match between the reported bit and y's answer to the assigned question. An actual member matches surely. A nonmember matches with probability 1/3. Put

```text
Z = (B − .15)(M − 1/3).
```

Fill a missing bit as a match on a loss and a mismatch otherwise. The score is now at least the unmasked score. The latter has expectation (2/3) times the excess loss mass Pr(B=1,W=y) − .15 Pr(W=y). For a violating group the filled mean is positive.

| Outcome | Bad match | Bad mismatch | Good match | Good mismatch |
| --- | ---: | ---: | ---: | ---: |
| Score z | 17/30 | −17/60 | −1/10 | 1/20 |
| Planning mass without refusal | .05 | .05 | .45 | .45 |
| Worst filled planning mass Pδ | .05+δ | .05−δ | .45 | .45 |

A wholly blank case can be scored as a bad match. For every increasing function of the score the largest increase comes from moving the minimum score to the maximum. All δ < 1/102 fit within the .05 bad mismatches. Thus Pδ bounds every group's adverse score law in stochastic order. It is attained for any one designated group by suppressing a suitable fraction of its bad mismatches. The construction need not be simultaneously worst for all four.

## Sufficient evidence at a fixed endpoint

For each group multiply factors 1 − λZ with a predetermined positive λ ≤ 1/3. Test once at the stated endpoint and require every product to reach 20. For any violating group its product has expectation at most one by independence, so Markov bounds false passage of the conjunction by .05. No independence between groups is needed. Neither choosing the stake on the same observations nor advertising whichever groups passed has this guarantee.

For power, let ρ upper-bound Σ Pδ(z)/√(1−λz). For any group the chance that the exact product falls below 20.01 after n slots is at most √20.01 times ρⁿ. This follows by Markov on the inverse square root and the stochastic order. The code chooses a stake from a grid using only δ, rounding each inverse root upward by at most 10⁻¹⁸. It takes n(1−ρ) ≥ 5.89. The exponential series gives exp(5.89) > 360, so four failure probabilities sum to less than .05.

For threshold comparisons [evidence.py](evidence.py) rounds positive factors and products down with 50 significant decimal digits. A spurious pass from rounding is impossible. Expanding repeated squaring into a product tree bounds cumulative relative loss by three rounding operations per slot with relative error ≤ 10⁻⁴⁹ each. For the listed designs, fewer than 10⁹ slots with factors between .8 and 1.1 cannot exhaust the configured decimal exponent range. The 20.01 allowance more than covers this loss.

### Replay on counts

Run `python -I -B evidence.py` for the table. Use `python -I -B evidence.py demo` to print example counts. A prespecified check uses `python -I -B evidence.py 0.006 counts.json`. Supply a JSON object with keys `0011`, `0101` and `0110`, each mapping cells to integer counts. A cell such as `1/0` records a loss and a zero answer. `0/refuse` records no loss and a withheld answer. `blank` records a wholly missing slot with the question index still available. Omitted cells count as zero. Include all slots. Questions must be independently randomized as specified. Do not select only responders, rebalance question frequencies afterward or try multiple planning rates on the validation data.

The deterministic example with 300,000 slots passes. Hiding all remaining bad mismatches for group zero prevents the joint pass. These are software checks, not observations. The program can evaluate other endpoints. The sufficient bound is conditional on the specified planning mechanism, not a prerequisite for a valid pass.

## A least favorable pair for the specified study

Define

```text
L(λ) = Σ Pδ(z) log(1 − λz),       Iδ = max L(λ).
```

For δ < 1/102 the derivative at zero is positive. At 1/3 it is negative already for δ = 0 and decreases with δ. Strict concavity gives a unique interior optimum λ₀. Define Q(z) = Pδ(z)/(1−λ₀z). The derivative condition gives Σ zQ(z) = 0. Hence Σ Q(z) = Σ (1−λ₀z)Q(z) = 1. We have KL(Pδ‖Q) = Iδ.

**Why a four-cell calculation is a lower bound for someone seeing the full raw records.** Fix y. In the planning world erase bad mismatches with probability δ/.05. Every question then has the same probabilities for the four filled categories. Within the first category the share marked refused is δ/(.05+δ). In the second world use the masses Q above for the actual unmasked categories, and erase the same share of **bad matches**. This changes no filled score in that world.

To realize Q, take its outcome margins. Within each outcome let a be its conditional match probability. Give y probability (3a−1)/2 and split the rest equally among the other three groups. This realizes a for every question because exactly one other group matches. Both a values lie between 1/3 and 1. Indeed the bad match probability is at least 1/2, and for good outcomes the good match to mismatch odds are at least (1−1/60)/(1+1/30) > 1/2. All cells remain positive.

The question index is uniform conditional on each filled category, the actual bit is determined by the question and match status when present, and the conditional refusal split is the same in both observed laws. Their full observed divergence is therefore exactly Iδ. The second world is on the loss boundary for y. Perturb its membership on bad outcomes slightly toward y to obtain strict violations with divergences converging to Iδ. This alternative can have more than δ refusals, which is why the soundness requirement above matters.

For a sequential test truncate at any fixed length, add the log likelihood increments to stopping, and group histories by whether a certificate has appeared by then. Independence and the log-sum inequality give a binary divergence bounded above by expected slots through truncation times the one-slot divergence. Let the truncation grow, then let the strict violations approach the boundary. The 95% versus 5% requirement gives

```text
E_plan[slots] Iδ ≥ .9 log 19.
```

The program bisects λ₀ in exact fractions. A tangent at the left endpoint bounds the uncomputed improvement. For each log x, put t = (x−1)/(x+1) and sum 2tⁱ/i over odd i through 2k−1. The absolute tail is bounded by 2|t|^(2k+1)/((2k+1)(1−t²)). The table rounds the necessary counts down after using the upper bound on Iδ.

### Exact leading cost for eventual certification

Change the power requirement to eventual passage almost surely on every planning law. Allow false passage probability α on any violation. The minimax expected time divided by log(1/α) tends to **1/Iδ** as α decreases to zero.

The same lower proof uses binary divergence log(1/α). For attainment use λ₀ and mark each group passed the first time its own product reaches 1/α. A violating group's product is a nonnegative supermartingale. Stop at crossing or a fixed cutoff, bound expected stopped product by one and let the cutoff grow. This controls the chance of any crossing for that group. Wait for all four groups.

Each group's log increments are bounded, independent across slots and have mean at least Iδ. For any fixed ε > 0 and every n ≥ (1+ε) log(1/α)/Iδ, failure to cross by n implies a downward deviation of at least nIδ ε/(1+ε). Hoeffding gives an exponentially decreasing bound in n, uniform over the allowed planning mechanisms. Sum these tails for the four groups to bound expected time. Let ε decrease to zero. The count program implements a fixed endpoint only.

## Why changing the binary questions cannot remove the divergence

For **any fixed binary design** one pair of labels on bad outcomes has message distance at most g = 2/3 by the separation argument. Write v and w for their conditional message laws, including the public question. Move mass s from the first to the second within bad outcomes. At D = 1/68 the second group's loss rate reaches .15. The donor has p/4 = .025 > D.

For δ < gD set s₀ = δ/g. Erase the excesses at s₀ to obtain the common record of the [overlap lemma](design.md#observable-overlap), using at most δ. For s just beyond D keep the same absolute erasures on the alternative, which are still available. The visible difference from the masked planning law is (s−s₀)(w−v). Its visible bad masses on plan dominate (.025−s₀)v + .025w. Using log x ≤ x−1, the reverse divergence KL(alternative‖masked plan) is bounded by

```text
(s−s₀)² [1/(.025−D) + 1/.025].
```

For a fixed sample cap n use the pass event in this direction, giving n times this bound at least .9 log 19. Let s decrease to D. Thus the necessary fixed budget across binary designs grows at least as the inverse square of gD−δ. The balanced score attains that order by a direct mean test with Hoeffding, since the worst planning mean is −.85(gD−δ) and the score is bounded. This order claim does not assert that the balanced design optimizes the finite constants.

At δ = gD match the boundary world exactly to a masked planning law. Mix its masked record process with a vanishing share of a strictly violating world without erasures, preserving the public outcome frequencies. The resulting violations approach the same observable law. For any procedure that passes with probability at least .95 there, some finite prefix already has passage probability above .05. That prefix probability is continuous in the finite observation law, contradicting soundness nearby. More data cannot fix equality at this boundary.
