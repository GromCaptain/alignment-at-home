# Exactly 7,255 records with a fixed split

[What the two bits guarantee](universal.md) · [Integer checks](minimum.py) · [Adaptive timing](adaptive.md) · [Mean cost](average.md)

In a specific experiment the smallest budget with one deterministic split is **6,455 protected records followed, on passage, by 800 trial records**. This includes learning whether to try and whether the trial beats an oracle fallback for every fixed group of mass at least half. It does not require estimating any person's group. The [adaptive design](adaptive.md) lowers the cap to 6,732.

A random choice between different splits before sampling is outside this minimum. Its errors and power can average across splits. The [exact minimum with this randomization](split.md) is 7,252. The adaptive lower bound allows it too. Choose a design before reading any bits.

## Information and errors

Keep the [changed service](universal.md), exact exclusion mass .10 and initial justification $\Pr(R)\le.04$. Start with independent representative P-only cases. The auditor receives **one bit per case**, F with probability f. Once the auditor switches, fresh independent trials yield one miss bit per case with probability b. The switch is irreversible. No record carries further information, including the route, eligibility, identifiers or waiting time. The service must actually execute its disclosed assignment and count dispositions correctly. The evaluator's restricted interface is a model of what it can use for a decision. A richer log can change the minimum.

Each record counts one case in either stream. All cases remain in the denominator. The probabilities are constant in their respective streams. A positive first decision means **actually trying** the lottery. Certification requires trying. A valid study has probability at most .05 in every permitted world of either trying when the strict handback guarantee fails or certifying when the strict oracle comparison fails. Require at least .95 probability of certification at

$$
p=.0013,\quad r=.0408
$$

for f and b respectively. All probabilities average over sampling and study coins. This is a joint error criterion, with no assurance conditional on having passed a selection step. It presumes continuing permission for the power calculation.

Sufficient error constraints are

* at $f\ge L=.0032$, probability of trying at most .05,
* at $f<L$ and $b\ge H(f)=4[(26/300)(.4)-.015-.47f]$, probability of certification at most .05.

Only one constraint applies in any world. In the first region any false certificate requires trying. In the second region trying is justified regardless of b. This explains why both limits may use .05. A study with a third decision or additional retries needs a fresh proof.

**Necessity at the laws used below.** At $f=L$ an adverse pairing attains zero gain before learning ordinary outcomes. Put all .10 excluded cases and all faults in a fixed half. In that half let mass L be wrong ordinary executions and protected returns. Let the remaining admitted mass decline V but do well on P. This uses only $\Pr(R)=L$. The chance of trying depends only on the first stream, so its .05 limit transfers to **every** second rate at L. It need not be unsafe for all those second rates. Likewise at each required post boundary $f=p$ or $.00195$, $b=H(f)$, the [witness](gate-formal.md) attains zero advantage over the oracle with $\Pr(R)=f$. Hence the lower bounds for the fixed, adaptive and mean problems apply to the actual welfare error criterion. They do not require treating loose upper estimates as observed harms.

## Achieving the fixed cap

Let K count faults in 6,455 first records. Try if $K<13$, try with probability .9997 if $K=13$, and stop otherwise. Let J count misses in 800 subsequent trials. Certify if $J<49$. For $J=49$ alone use these independent pass probabilities.

| K | Pass at the tie |
| --- | ---: |
| 0 through 7 | .82 |
| 8 | .64 |
| 9 through 13 | .20 |

Use exact coins. Stop without certification on a failed test. The planning probability of certification exceeds .95000950. Trying decreases with f, with probability below .04999982 at L.

At fixed f, passage decreases with b. Evaluate the second null on $b=H(f)$. Write A(f) for probability of trying and D(f) for expected product of the trying probability and the tie probability as functions of K. Both are nonincreasing by coupling. The chance of a certificate is

$$
A(f)\Pr_b(J<49)+D(f)\Pr_b(J=49).
$$

Both binomial terms increase as b decreases along this boundary. For the point mass use $H(f)>49/800$. Thus on any subinterval evaluate A,D at its left end and the binomial terms at its right end for a rigorous upper bound. The script bisects until 365 intervals cover the entire range with upper bounds at most .05. The schedule was found by numerical search, using likelihood ordering and shifting acceptance at the second tie toward histories with fewer first-stage faults. Verification is separate from the search.

## Why no fixed split through 7,254 works

Allow arbitrary processing of the n first bits and, on trying, m further bits. Early stopping within a fixed allowance can be simulated by ignoring the unused suffix. Assume no transfer of unused first slots to the second stage. Even a randomized procedure sees no other evidence about the law.

For a binomial sample of size n let $T_n(v,u,d)$ be the largest power at rate u under size d at rate $v>u$. The likelihood ratio favors low counts. Spend the size budget in increasing count order, randomizing at the last count. Moving any budget from a lower ratio to a higher available ratio increases power. Ordered sequences or extra independent coins cannot improve this since the conditional order given count is uniform under both laws.

Let w be the probability of trying at p. The first adverse law gives

$$
w\le w_n=T_n(L,p,.05).
$$

Now compare the planning law with the post boundary at the **same** first rate p. Trying has probability w under both. Conditional on trying, every first-stage detail has identical distribution under both laws and is independent of the trial stream. Thus for $w>0$ the joint power is at most

$$
w T_m(H(p),r,\min(1,.05/w)).
$$

This bound is nondecreasing in w. With a larger trying probability one may thin the conditional test to retain the old joint probabilities. Substitute $w_n$. Each exact optimum also increases weakly with sample size by discarding records. For $n\le6000$ even $w_n$ is too small. On the remaining line $n+m=7254$ the script covers n with 16 integer intervals. For each it uses the largest n and the largest m separately, thereby relaxing the budget. The maximum upper bound is below .949995. This excludes every smaller fixed split too. A random choice of split funded only in expectation is outside this fixed design result.

### Arithmetic and scope

Run `python -I -B minimum.py`. The first binomial mass is enclosed directly by integer powers. Adjacent masses follow by multiplication with positive rational ratios, rounding outward on a $10^{-120}$ grid. In the lower-bound calculation the **exact** optimum is a prefix and possible tie. Rounding null costs down and power rewards up can only improve the best prefix. No likelihood ordering is asserted for the rounded coefficients. The script refuses an inconclusive truncated prefix. Decimal output is for display.

This experiment assumes the [same reference and gate](universal.md) in both phases. If the adviser can detect an audit and behave differently afterward, the conclusion concerns the audited service alone. Requiring power at a range of planning rates, weighting costs differently, revealing the route or going back to protected sampling all define new problems.
