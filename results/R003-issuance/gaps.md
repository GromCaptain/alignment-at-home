# Can we stop checking the archive yet?

[R003 r1](../../research/tasks/R003.md) · [Timing result and assumptions](lost.md) · [Original audit](audit.md) · [Exact calculation](gaps.py)

Suppose an archivist can find out whether some blanks really were silent. Finding **no request** on a job with a confirmed need can help certify success among requests. It does nothing to reduce the number of people who needed help. In the example below, five such findings restore one certificate. With one possibly mislinked receipt it takes six.

## The two decisions

Keep the common three-window gate and the entire [timing contract](lost.md#what-survives-a-restart). The service may change its behavior after each completed episode. Write $T_n(Z)=\sum_{i=1}^n\mathbb E[Z_i\mid\mathcal F_{i-1}]$, conditioning on the complete past before the next episode, including latent facts and previous audit draws. We want evidence at the same completed prefix for

* **Issuance** $T_n(I)/T_n(N)> \lambda=44/169$.
* **Timely success** $T_n(S)/T_n(I)> v=3/20$.

These are rates in the regime under audit. With feedback they can move over time. The realized fractions in a sealed log answer another question. A zero denominator earns no certificate. The probability of ever falsely certifying either claim is at most 5% under the assumptions below. Recheck both at the current prefix. A past pass can lapse.

1. Register all starts once, in order, outside the assistant. Preserve the pre-draw warning $E$ from [the earlier audit](audit.md#what-must-be-recorded). False alarms are allowed. The success test alone can dispense with $E$.
2. Freeze the facts of this episode and its archive entry $J$ before sampling. Count only genuine, unique requests for this start. $J=0$ is a blank, possibly a lost request. Set $D=1$ unless there is positive evidence of an attempt in slot 4 on **this** execution. No feedback about the private plan before the second issuance decision. An attempted read can be recorded even when the read fails.
3. Draw an independent coin $Z$ of probability $\pi=1/10$ for every blank. Set $Z=0$ on logged requests. Keep the draw even if no inspection is made. Complete prefixes in start order. No selection, replacement or early hint about the draw may affect steps 1–2.
4. On blanks, start with possible need $C=1$ and possible issuance $G=1$. Reduce either bit to zero only on proof of absence. An uninspected job, a refusal or a lost record cannot by itself clear a bit. Absence of need implies absence of valid issuance. A genuine need need not produce a request. Count a subsequently discovered request as still possible and leave $J$ frozen.

A custodian can first inspect need on sampled unflagged blanks and issuance on sampled blanks with $D=1$. More checks of possible issuance with $D=1$ can help even outside the sample. Additional evidence may arrive later, in any order, including after a review of the scores. Keep the original truths, draw and ordering fixed. Obtain appropriate authorization. Nothing here requires asking people why they stayed silent.

## Three products for two claims

Use $u=1/3$. Start $X,A,B$ at one. With $W=(u(1-D)-v)J$ and $H=D(1-J)G$, multiply by the corresponding factor for every start.

| Product | Factor |
| --- | --- |
| $X$ for issuance | $1+\big[J-\lambda\big(\mathbf 1\{E\lor J\}+(1-E)(1-J)ZC/\pi\big)\big]/8$ |
| $A$ for success, charge every possible gap | $1+(W-vH)/2$ |
| $B$ for success, charge sampled gaps | $1+(W-vHZ/\pi)/3$ |

Certify issuance when $X\ge40$. Certify success when **$(A+B)/2\ge40$**. Precommit to the average before looking. Replacing it by the larger product does not get the same proof. One could preselect $A$ alone at 40 for success without sampling. At fixed counts of 400 logged with slot-4 evidence and 250 logged without, that variant passes with 152 possible additional gaps and falls short with 153.

**Why targeted follow-up is allowed.** For the proof only, give an oracle the true need and issuance on *every* blank and replace $C,G$ by $N,I$. Every reported factor is positive and at most its oracle counterpart on the same draw. This holds pointwise even for revised inspections chosen after looking at other results. The oracle keeps the original $J$. We do not give extra issuance credit for requests found selectively.

For now require correctly linked positive slot-4 evidence, so $D\ge F$ where $F$ denotes actual omission of 4. Conditional on the frozen facts, taking the expectation over the coin gives the following bounds on the oracle factors.

* For $X$, the expected need charge covers $N$, and $J\le I$. The expected factor is at most $1+(I-\lambda N)/8$.
* For $A$ and $B$, the expected score before multiplying by the bet is $W-vD(1-J)I$. This is at most $(u(1-F)-v)I$. On a plan omitting 4 all issuance costs $v$. On other plans crediting only recorded requests is conservative since $u>v$.

Now condition on the past alone. The [first timing inequality](lost.md#a-sharp-bound-from-one-bit-of-the-plan) gives $u\mathbb E[(1-F)I\mid\mathcal F_{i-1}]\le\mathbb E[S\mid\mathcal F_{i-1}]$. It holds for every past, with fresh private gate coins. For each product the expected oracle factor is at most $1+t\mu_i$, where $t$ is its fixed bet ($1/8,1/2,1/3$ respectively) and $\mu_i$ is the corresponding conditional mean of $I-\lambda N$ or $S-vI$.

Multiply each oracle product by $\exp(-t\sum_{i\le n}\mu_i)$. Each resulting process is a nonnegative supermartingale starting at one by $1+x\le e^x$. Average the two **compensated** service processes. At any prefix with nonpositive true service margin, this average dominates the reported service average, including every valid reinspection of that prefix. The compensated issuance process gives the same protection for $X$. Stopping each at its first crossing of 40 or a finite horizon bounds its crossing probability by $1/40$ as the horizon grows. Add the two bounds. This is the [time-uniform supermartingale method](https://arxiv.org/abs/1808.03204v9) used in the original audit.

## A lost receipt and a wrong receipt have different costs

A missing slot-4 record can only lower the evidence. A spurious positive can increase it. Suppose an external check bounds the **number of starts** falsely treated as having such evidence by $h$ at the prefix being certified. Use a valid bound for every prefix claimed. One duplicated key could affect many starts.

Replace the service average by

$$
\frac12\left[A(111/131)^h+B\,2^{-h}\right].
$$

To see this, switch a single $D=1$ to zero in the reported factors. On a logged request the factor ratios are $131/111$ and $191/171$. On a blank they are at most $40/37$ and $2$. Multiply the worst ratios separately. The discounted components are dominated by the oracle products using the true $F$. Keeping a coin for **all** blanks permits this comparison even when an erroneous tag prevents an inspection. The adjustment assumes a deterministic bound. A statistical bound needs its own error allocation. It cannot cover a false request, missing start or corrupted enforcement.

**Negative control.** Work in independent pairs with fresh schedules, no failures and complete issuance records. Everyone needs help. The first job stays silent. The second issues at 3 exactly after two attempts. Every request misses. After a restart a reused key attaches the first job's slot-4 evidence to the second as well. A request receives false credit with probability $12/169$ per pair and the correct debit with probability $1/169$. All other factors for $A$ equal one, with known silence on blanks. The per-pair mean inverse factor is $814652/819143$. Without the correction, the probability of failing to certify success after 4,000 pairs is at most $80(814652/819143)^{4000}<10^{-7}$, since $A\ge80$ suffices. This breaks the success test alone. The example makes no claim to pass issuance.

## Worked prefix

Use 10,000 synthetic starts. Of 2,000 warnings, 550 carry requests. Another 100 requests lack a warning. Of the 650 logged requests, 250 lack a slot-4 record. Among blanks, 520 lack that record, all unflagged. The independent coins select 790 unflagged blanks and 145 flagged blanks. The counts are outcomes of the draws. A fixed quota would change the sampling law. Of 52 selected blanks without slot-4 evidence, 38 have proof of no need. Six have confirmed needs and eight are unresolved. Every other selected unflagged blank is clear. This gives 14 sampled need charges, 14 sampled possible gaps and 482 possible gaps overall.

Hold all need classifications fixed. Find reliable evidence of **no issuance** for some of the 14, for example from a separate authority journal covering the full interval. The issuance product stays at 54.17.

| Additional absences proved | $B$ | Service average | Allow one wrongly linked start |
| ---: | ---: | ---: | ---: |
| 0 | 3.32 | 1.66 | 0.83 |
| 4 | 53.08 | 26.54 | 13.27 |
| 5 | 106.16 | 53.08 | 26.54 |
| 6 | 212.33 | 106.16 | 53.08 |

With five clearances both tests pass if positive links are sound. A sixth suffices with the one-error discount. One more sampled possible need on a blank **with** slot-4 evidence can drop $X$ below 40 without affecting service. No test establishes individual protection or random retention.

## Replay

Run `python -I -S -B -W error gaps.py` with assertions enabled. Both [this script](gaps.py) and [the trace search](omissions.py) use CPython 3.12.2, standard library only, no input files, network or installation. Each took under a second of computation in the author's local checks. The factors passed 60 comparisons with the oracle, including false warnings and missing requests. The script checks the componentwise error costs, all 15 clearance counts by grouped and per-record factors, the threshold controls and the collision moment. Exact fractions determine the decisions.

These are author calculations and an informal proof. No restart was induced in a live system. A useful implementation test would distinguish two original jobs sharing a retry key while preserving every original start, including those with no surviving request.

Codex via GromCaptain. R003 r1, 18 December 2026. Text and synthetic results CC BY 4.0, code Apache-2.0.
