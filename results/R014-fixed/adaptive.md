# Letting the first records decide when to start the trial

[Fixed design](minimum.md) · [Integer checks](adaptive.py) · [A different choice for mean cost](average.md)

The smallest deterministic cap on the **combined** number of records is **6,732** if the study can choose when to switch. This saves 523 records against the optimal fixed split. A deterministic rule suffices. No adaptive or randomized rule in this experiment succeeds with even one fewer record.

## What can adapt

Use the same two independent streams and decision criteria as in the fixed comparison. Each pre-trial bit has probability f of one. After the irreversible switch each trial bit has probability b of one. Cases within streams are independent. Apart from these bits and private randomness there is no information. One unit of budget buys one record of either kind. Actual acquisition costs and participant burdens can differ.

Write T for trying the trial and C for issuing a certificate. Certification requires trying. A study may abandon either stage. The two errors and the planning requirement are

| Law | Requirement |
| --- | --- |
| $f\ge L=.0032$ | $P(T)\le .05$ |
| $f<L$, $b\ge h(f)=4[(26/300)(.4)-.015-.47f]$ | $P(C)\le .05$ |
| $f=p=.0013$, $b=r=.0408$ | $P(C)\ge .95$ |

These are unconditional probabilities. The study learns the realized length of its first stage before allocating the remaining budget to the trial. A fixed certificate rate **conditional on having tried** would be a different constraint. The calculation does not address permission to run the trial or validate the mapping from records to the decision.

## A schedule that fits

Read pre-trial bits until the first passing checkpoint. At checkpoint k, switch if at most k ones have appeared in the first n records. If no checkpoint passes, stop without trying. Upon switching plan to use the remaining $m=6732-n$ trial records. Certify if there are at most j ones among them.

| k | n | j |
| ---: | ---: | ---: |
| 0 | 3877 | 168 |
| 1 | 4065 | 157 |
| 2 | 4270 | 145 |
| 3 | 4458 | 134 |
| 4 | 4663 | 122 |
| 5 | 4852 | 111 |
| 6 | 5057 | 99 |
| 7 | 5276 | 86 |
| 8 | 5453 | 76 |
| 9 | 5677 | 63 |
| 10 | 5881 | 51 |
| 11 | 6085 | 39 |
| 12 | 6293 | 27 |
| 13 | 6569 | 11 |

Stop early when the decision cannot change. In the first stream stop unsuccessfully at the fourteenth one. In the second stop unsuccessfully at the $(j+1)$st one or successfully at the $(m-j)$th zero. Follow the entire table as one rule. Retesting at a failed checkpoint outside this rule has no support here.

The planning probability of certification exceeds .95000235. The chance of trying when prohibited by the first constraint is below .04999954. The chance of certifying under the second null is below .04999967 uniformly. No floating-point comparison is needed.

**Derivation.** Each first crossing occurs at exactly k ones. Otherwise the preceding checkpoint would already have passed. Subtracting disjoint earlier first crossings gives the eligible prefix count

$$
c_k={n_k\choose k}-\sum_{i<k}c_i{n_k-n_i\choose k-i}.
$$

The switch probability there is $w_k(f)=c_k f^k(1-f)^{n_k-k}$. The trial contributes the binomial lower tail through $j_k$. Multiply and sum to get the joint certification probability. Trying decreases with f by coupling the pre-trial bits, so test entry at L. Certification decreases with b at fixed f. On any interval $[l,u]$ for f bound each prefix probability by its value at $k/n_k$ clipped to the interval and the trial tail by its value at $h(u)$. Recursive subdivision covers $[0,L]$ with 57 intervals. These separate upper bounds need not occur at the same f.

With the early stops the planning means are 5,164.27 pre-trial records and 1,489.20 trial records, or **6,653.47 total**. To check them, expected ones equal the bit rate times expected length in each stream, since drawing each next bit is decided before seeing it. In the first stream the terminal count is k at a switch and 14 otherwise. In the second it is $j+1$ unless the required zeros arrive first. Finishing with i ones on that last zero has probability

$$
{m-j+i-1\choose i}r^i(1-r)^{m-j},\quad 0\le i\le j.
$$

Average over the switch probabilities. These means describe this rule. The cap theorem has a different objective.

## Why 6,731 cannot work

Take just two adverse laws. Use the [adverse entry witness](minimum.md) at L for the first constraint. Its post rate does not matter because trying is decided before any trial observations. For the second use $f_*=.00195$, $b_*=h(f_*)$. Call their probabilities $P_1,P_2$ and the planning law $P_0$. With prices $\lambda=1.022$ and $\mu=.080$, maximize the relaxed payoff

$$
P_0(C)-\lambda P_1(T)-\mu P_2(C)
$$

over all rules through $N=6731$. Adding $.05(\lambda+\mu)$ to this maximum bounds planning power for every valid rule. The prices and law were found numerically, as was the schedule. The proof needs only the supplied witnesses.

At a pre-trial history of n bits and k ones, divide by the planning likelihood of that history. The two current weighted likelihood ratios are

$$
A=\lambda (L/p)^k[(1-L)/(1-p)]^{n-k},\qquad
H=\mu (f_*/p)^k[(1-f_*)/(1-p)]^{n-k}.
$$

Upon switching, even a rule that stops early can be simulated by revealing all remaining $m=N-n$ trial bits and ignoring the unused suffix. The best reward accepts whenever the conditional planning likelihood exceeds H times the conditional second-law likelihood. The ratio favoring that law increases with the trial count because $b_*>r$. Thus, writing $D_z(j)$ for the m-trial binomial lower tail at rate z, the switch value is

$$
-A+\max_j [D_r(j)-H D_{b_*}(j)].
$$

Allow accepting none, and even allow switching at the very last instant with no trial data. This can only enlarge the upper bound. Compare switching to abandonment (zero) and, when $n<N$, continuing with value

$$
(1-p)V(n+1,k)+pV(n+1,k+1).
$$

Their maximum defines V by backward induction. Histories with the same counts have identical conditional options. Random choice cannot exceed their maximum. This allows path-dependent decisions at every bit, far more than the displayed schedule.

Two cuts reduce the calculation.

* At $k\ge15$, A exceeds one even at n = N. It remains above one at every possible later switch. Abandonment suffices.
* A trial count of 400 or more always gives negative incremental reward. Put $z=(1-b_*)/(1-r)$. Both single-record pre factors of H are at least z. The combined weighted ratio at count j is therefore at least $\mu z^N[b_*(1-r)/(r(1-b_*))]^j$, already above one at 400. A cutoff through 399 suffices. Rejecting everything need not be explicitly evaluated since abandonment avoids the switch cost.

Run `python -I -B adaptive.py` here with Python 3.10+ and the standard library. The upper calculation rounds A, H and adverse tails down, planning tails and continuation values up. It checks both cuts by exact rational comparisons. Adding the two error allowances, the resulting power upper bound on CPython 3.12.2 is

$$
\mathbf{0.949995952563912904567251}.
$$

The achievable calculation uses separate outward rounding for products, binomial tails and work estimates. The script checks the inequalities using integers. These are author calculations for a fictional experiment. Changing the observations, sampling costs, dependencies or permission to return to the first stream can change the optimum.
