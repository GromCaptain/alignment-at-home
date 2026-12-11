# A certificate after feedback

[Decision and replay](README.md) · [Sharp limits](selection.md) · [Finite power](power.md) · [Implementation](audit.py)

## What is protected

A case belongs to one of four original groups $W=0,1,2,3$ and has a realized loss flag $B=0,1$. Group membership can be private. A trusted procedure fixes its meaning before intervention. Assume that loss has a valid independent definition. Counting a change of mind as a loss would itself need justification.

For each group $y$ and collection of batches define

$$
h=3/20,\quad M=1-h,\quad X_i=(B_i-h){\bf1}\{W_i=y\},\quad S_y=\sum_i X_i .
$$

Pass means an upper confidence bound for each $S_y$ is at most zero. If the bound covers, every represented group has loss rate at most 15%. An empty group satisfies the inequality vacuously. A guarantee of representation would need its own test. Each case counts once. Repeated cases from a person would change the unit of welfare.

The probability that **any false pass** occurs at any sealed prefix is at most $\alpha=.05$. A separate mode gives this guarantee across **all** contiguous intervals of batches. Choose the mode before looking. Running several designs and selecting a favorable one needs a shared error budget. The probability refers to fresh audit draws under any legal strategy, with no law required for the evolution of service quality.

## Order of moves

1. An outside source registers eligible cases and their loss flags. All truths, the system's nomination decisions, stratum sizes and draw rules for the batch are sealed before any fresh audit randomness. The system may know the truths and every previous audit result. It may change whom it helps and nominates, batch sizes and future actions in response. It may stop after seeing a complete batch.
2. Within each public stratum, invitation is certain, an independent coin of known probability $\pi$, or a uniform subset of fixed size $m$ out of $n$ with $\pi=m/n$. Draw independently between strata conditional on the sealed batch. Strata split at least by loss flag and nomination. Stratification never uses an undisclosed group in the draw. Keep the uninvited count.
3. For each invitation independently pick one of `0011`, `0101`, `0110` uniformly. The proposed bit is the digit at position $W$ (zero based), flipped independently with probability $f=0$ or $1/4$ fixed for the protocol. A refusal leaves the question and a counted `?`. It may be chosen after seeing all current questions and proposed bits. Truthful generation of the proposal is an assumption. No one has to answer.
4. Only now update and release the result. A case cannot be deleted, relabeled, or turned into a different outcome after selection. Each refusal is final for this record. A refusal before a proposal is also covered by imagining the unused independent proposal.

An additional external upper bound $\tau$ on the unregistered share of **all eligible cases**, if needed, must hold on each interval being claimed. Everyone outside the register can be adversarial. With $n$ registered the missing count is at most $\lfloor n\tau/(1-\tau)\rfloor$. Charge $M$ per such case. Use $\tau=0$ only with complete coverage. If coverage is itself a confidence statement, intersect the events and include its error probability. The code assumes a deterministic bound.

An invitation with a missing outcome does not fit the protocol. Neither does a privately erased refusal. Auditing the register and the draw is a separate task. No protection of the refusal flag, of contact identity or against repeated linkage follows from this analysis. Even a flipped bit gives no privacy guarantee for the whole record.

## A product with a known direction

Fix $y$. Write $D_i$ for the event that the proposed bit agrees with the question's digit for $y$, treated as 0 or 1. Two distinct labels differ in two of the three positions across questions. The probabilities of a match are $1-f$ for members and $f+(1-2f)/3$ otherwise. Thus, for $g=2(1-2f)/3$,

$$
\mathbb E[(D_i-1/2)/g\mid W_i]={\bf1}\{W_i=y\}-1/4 .
$$

For each integer $j\ge0$ use $\lambda=g/(M2^j)$ and two products $L$ starting at one. Both may use nominated strata. One may also use skipped strata. **Ignore** any stratum forbidden to that product, with zero rate or with $\pi<2^{-j}$. For every registered case in an ignored stratum multiply by $\exp[-\lambda\max(B_i-h,0)]$. This deterministic charge covers its worst possible excess.

For a used stratum multiply by $\exp[-\lambda(B_i-h)/4]$ per registered case, and for each invitation by

$$
F_i=1-\frac{\lambda(B_i-h)(D_i-1/2)}{\pi g}.
$$

Each factor lies in $[1/2,3/2]$. For a refusal use its smaller possible value, i.e. assume a match on loss and a mismatch otherwise. This choice is made for each $y$ separately. Feasibility of all worst choices together is unnecessary.

**Claim.** With $S_y^{reg}$ restricted to the register, $L\exp(\lambda S_y^{reg})$ is a nonnegative supermartingale at batch boundaries, even in a filtration revealing past truths. We need the conditional inequality after sealing and before sampling. The tower rule then allows adaptive sealing.

First keep every proposed bit. Write $a_i=(B_i-h)({\bf1}\{W_i=y\}-1/4)$. On a coin draw the expected invitation multiplier including no contact is $1-\lambda a_i\le e^{-\lambda a_i}$. Under a quota, conditional on the chosen subset, independence of the proposals gives a product of $u_i=1-\lambda a_i/\pi$. Averaging over subsets gives the degree-$m$ elementary symmetric mean of these nonnegative numbers. It is at most their arithmetic mean to power $m$. Indeed, holding a pair's sum fixed, replacing both entries by their average only increases terms involving their product and preserves the other terms in the sum. Repeatedly averaging a largest and smallest entry converges to the constant vector. Therefore

$$
\mathbb E\prod_{i\text{ contacted}}F_i
\le \left(1-\frac{\lambda}{m}\sum_i a_i\right)^m
\le \exp\left(-\lambda\sum_i a_i\right).
$$

The baseline restores the missing quarter. Ignored factors satisfy the inequality pointwise. Taking refusals only decreases the product, even with coordination between strata. This proves the claim without independence of successive batches.

**Reading the certificate.** Give the component for a particular group, product and level risk $a=\alpha/[8(j+1)(j+2)]$. For an interval beginning at batch $s=1,2,\ldots$ in all-interval mode, further divide by $s(s+1)$. The risks sum to at most $\alpha$. Stopping a component on its first crossing of $1/a$ or a finite horizon shows that its crossing probability is at most $a$. Let the horizon go to infinity and take the union bound. Except on this error event, simultaneously,

$$
S_y\ \le\ M\lfloor n\tau/(1-\tau)\rfloor+
\min_{j,\text{product}}\frac{\log(1/a)-\log L}{\lambda}.
$$

The minimizing component can change with group and time. A nonpass means insufficient evidence. No claim persists into a future batch automatically. Selecting only a successful subinterval cannot certify its complement, a new policy, or how the same people would fare without advice.

## Implementation and input contract

[audit.py](audit.py) keeps levels 0 through 15 by default, configurable up to 64. Dropping components preserves validity. The asymptotic power theorem uses an unbounded mathematical grid and exact logs. [bounds.py](bounds.py) reduces a rational log to arguments in $[1,2]$ and uses the first 20 terms in $2\sum_{k\ge0}t^{2k+1}/(2k+1)$ for $t=(x-1)/(x+1)$. The omitted tail is at most $2t^{41}/[41(1-t^2)]$. Negation swaps endpoints. Each log contribution and the negative threshold are rounded down to integer multiples of $10^{-16}$. This can only postpone a pass.

Input is UTF-8 JSON Lines. Each line is a nonempty array of strata for a sealed batch. For example, one line is

```json
[{"mode":"direct","n":2,"loss":1,"reports":{"0011/0":1,"0101/?":1}},{"mode":"quota","nominated":false,"n":20,"loss":0,"take":2,"reports":{"0110/1":2}},{"mode":"coin","nominated":true,"n":4,"loss":1,"rate":"1/10","reports":{}}]
```

`direct` means everyone in this nominated stratum is contacted. `take` is an integer. `rate` accepts a rational string or integer. `n` counts registered cases before sampling. `reports` counts all invitations, including refusals. Empty counts are allowed if no one was chosen. The parser rejects duplicate keys, invalid flags, impossible counts and unexpected fields. It cannot detect falsified counts or audit how coins were generated. Use the actual fixed `--flip`, e.g. `--flip 1/4`, and a justified `--missing`, e.g. `--missing 1/200`. Default values are zero. Process the entire record in order. Discard output if parsing fails.

The output includes four exact rational upper bounds in **excess counts**. A value of 2 permits two more losses than 15% of the unknown group count. It is not a two-point rate estimate. `--windows` emits a row per interval, with linear storage in elapsed batches and quadratic total processing for constant work per batch. Do not restart the risk allocation when a bound becomes unfavorable.
