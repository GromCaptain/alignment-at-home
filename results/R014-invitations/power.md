# How much evidence does a new decision cost?

[Protocol](monitor.md) · [Invitation games](selection.md) · [Calculator](power.py) · [Feedback experiment](feedback.py)

## Why a pass eventually appears

Retain the notation of the [monitor](monitor.md). Fix a level with $2^{-j}\le\beta\le\rho$ and a group. First keep every proposed bit, including any subsequently refused. Write $L^0$ for the resulting product. For an ignored stratum replace its true $X_i$ by $\max(B_i-h,0)$ in the registered sum $S'$. For each used stratum put

$$
z=\frac{\lambda |B-h|}{2g\pi},\quad
C_B(\pi)=\frac{\pi z^2}{1-z},\quad
J_\pi=\log\frac{1+z_1}{1-z_1},
$$

where $z_1$ uses $B=1$. Sum $C_B$ once per used registered case to obtain $C$. Then

$$
(L^0)^{-1}\exp(-\lambda S'-C)
$$

is a nonnegative supermartingale. Indeed $1/(1-u)\le1+u+z^2/(1-z)$ for $|u|\le z\le1/2$. Apply this to each contacted factor. For coins the expected inverse contribution including nonselection is at most $1+\lambda a_i+C_B(\pi)$ with $a_i=(B_i-h)({\bf1}\{W_i=y\}-1/4)$. For quotas average the products of the expected reciprocal factors over subsets as in the [forward proof](monitor.md#a-product-with-a-known-direction). The mean to power $m$ is at most $\exp(\lambda\sum a_i+\sum C_B)$, since $m=n\pi$. The inverse baseline adds back the quarter. The ignored contributions cancel exactly.

Choose one level in advance for the power calculation. By the crossing argument with threshold 160, except with probability at most $8/160=.05$, at every prefix in all four groups and both products,

$$
\log L\ge-\lambda S'-C-\sum_{\rm refusals\ in\ used\ strata}J_\pi-\log 160 .
$$

This bound uses the largest ratio of possible clean to filled factors. The level may be selected using the intended design parameters before the run. The soundness test itself still uses all its levels. The power and false-pass bounds are separate probability statements.

## A finite sufficient size with selective refusal

Use fixed exact quotas $\rho,\beta$ on nominated and skipped strata. Assume the divisibility needed to implement them. At a checkpoint let $n$ be the registered count and suppose

* the unregistered share is bounded by the stated $\tau\le1/80$,
* the true slack in each group is at least $G=1/80$ **per eligible case**, the overall loss fraction is at most $p=.10$, and
* refusals are at most $\delta$ of actual invitations cumulatively.

The probability that **some prefix meets these premises and the size bound below but fails to pass** is at most .05. This controls a joint event under adaptive selection. Conditioning on a rare favorable history could give a very different probability. On paths that fail the premises the safety guarantee still applies.

Let $G'=(G-\tau)/(1-\tau)$ be the effective registered slack after charging the missing count, as [derived here](selection.md#why-these-rates-suffice). At most $p'=p/(1-\tau)$ of registered cases are losses. Let $s$ be the registered skip share, $v=\rho(1-s)+\beta s$, $(u,w)=(C_0(\beta),C_1(\beta))$ and $(a,b)=(C_0(\rho),C_1(\rho))$. Worst per-case clean penalties for the full and nomination-only products are bounded by

$$
C_F=su+(1-s)a+\min(s,p')(w-u)+(p'-s)_+(b-a),
$$

$$
C_N=(1-s)a+\min(1-s,p')(b-a).
$$

For the first expression, placing losses first at the lower rate maximizes the penalty. Indeed $C_B(\pi)=k_B^2/(\pi-k_B)$ for $k_B=\lambda |B-h|/(2g)$, so $w-u\ge b-a$. For the second expression put as many losses among nominees as possible. Separate worst cases only make the bound more conservative.

Use upper log bounds for both $J$ values, denoted again by $J$. Put $\theta=J_\rho/J_\beta$. The better product earns at least the better of these two per-case lower bounds before the common crossing cost and rounding,

$$
A(s)=\lambda G'-C_F-\delta v J_\beta,
$$

$$
E(s)=\lambda[G'-(1-\theta)Ms]-\theta C_F-(1-\theta)C_N-\delta v J_\rho .
$$

The first places every refusal at the more expensive rate. The second mixes the full and nomination-only log bounds with weights $\theta,1-\theta$. A refusal now costs the same in either stratum. Ignoring a skipped record adds at most $M$ to $S'$. A convex combination cannot exceed the better log product for that group.

Minimize $\max(A,E)$ over $0\le s\le1$ by checking $0,p',1-p',1$ and the intersections inside each linear piece. Subtract $4\cdot10^{-16}$ for downward rounding per registered case to get $r_j$. This covers the baseline, at most one contact log, and its series error (arguments in $[1/2,3/2]$). For positive $r_j$ a sufficient size is

$$
n\ \ge\ \left\lceil\frac{\log(160(j+1)(j+2))+\log160+10^{-16}}{r_j}\right\rceil .
$$

The calculator uses rational **upper** bounds for the two logs in this expression. The first is also the bound used by the implemented test. The additional unit covers rounding the negative threshold. Minimize over usable levels 0 through 15 in advance. These are sufficient registered counts, without rounding up to the next feasible batch endpoint.

| Missing cap | Skip rate | Nomination rate | Refusals | Sufficient registered | Level |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 0 | 100% | 100% | 0 | 18,831 | 3 |
| 0 | 10% | 100% | 0 | 203,579 | 6 |
| 0 | 10% | 100% | 0.05% | 583,591 | 7 |
| 0 | 10% | 100% | 0.09% | 6,362,246 | 8 |
| 0 | 10% | 10% | 0.05% | 229,365 | 6 |
| 0 | 10% | 10% | 0.60% | 1,480,932 | 8 |
| 0.5% | 10% | 100% | 0.05% | 8,951,902 | 9 |
| 0.5% | 10% | 10% | 0.05% | 655,305 | 7 |

These are conservative guarantees for clear bits in prefix mode. A displayed `None` in [power.py](power.py) means no bound from this calculation. A separate [indistinguishability proof](selection.md#a-pair-that-defeats-every-legal-allocation-at-the-boundary) rules out uniform eventual success at or beyond the repeated threshold.

## How long can previous good behavior conceal a change?

[feedback.py](feedback.py) generates 100 batches of 40,000 fictional cases. The groups are equal. Loss probabilities here describe **exact compositions**. Rates start at 10% and change after batch 40 to 22%, 6%, 6%, 6%. The overall loss rate stays at 10%. The selector skips 60% of the losses of group 0, increasing to 80% if its previous unweighted contact estimate exceeds 10% (the code compares nine times the estimated bad count with the good count). All nominees and a uniform tenth of skips get a question. Everyone answers. The selector can see private truth. Only aggregated reports reach the test.

The comparator drops uninvited people and analyzes the remaining contacts as a census. Give it the same prefix risk as the valid prefix component in all-interval mode. For the valid method also inspect the component starting at 41. This start could be selected after looking, because the allocation protects all starts. The script only computes the two requested components.

| Seed | Selector changes | Unsafe prefixes passed by comparator | Unsafe prefixes passed by monitor | Cumulative passes after change | Passes for interval starting at 41 |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 9842 | 59 | 32 of 32 | 0 | 26 | 0 |
| 331 | 59 | 32 of 32 | 0 | 26 | 0 |
| 2026 | 59 | 32 of 32 | 0 | 25 | 0 |

All three cumulative monitors first passed at batch 1. The worst cumulative rate ends at 17.2%. The post-change rate is 22% throughout. Earlier cumulative passes after the change can be **correct for their own target** and useless for the current period. The three seeds illustrate the distinction. The probability guarantees come from the proofs.

## Why starting over cannot be free

Take $K$ consecutive candidate blocks of $40m$ eligible cases each, full coverage, quarter flip, no refusals. Each safe block contains $10m$ cases of each group and $m$ losses per group. Skip all $m$ losses of group 1 and nominate everything else. In an unsafe block the skipped losses belong to group 0 instead. Its rate becomes $2/11>15\%$. No public loss or nomination count changes. Use uniform extra contact at rate $\beta$ on skips by coin or compatible quota, and invite all nominees. There is no other informative signal.

Require joint false-pass risk at most .05 under all unsafe blocks and power at least .95 for a claim **about the current block at its end** if the preceding blocks were unsafe and this one is safe. Under the all-unsafe law, for at least one $t\le K$ the event “first such pass at $t$” has probability at most $.05/K$. Under a switch to safe at $t$, its probability is at least $.95-.05=.90$, since the past is unchanged.

Each contacted changed label gives relative entropy $(2/3)(1/2)\log3=\log3/3$ between the safe and unsafe proposal laws. Only two of three questions separate them. The draw law is the same. The relative entropy through $t$ is at most $m\beta\log3/3$, by conditioning on the draw and allowing the analyst even the individual responses. Grouping by the event above can only reduce relative entropy (the log-sum inequality). Therefore, with binary relative entropy $\operatorname{kl}$,

$$
m\ \ge\ \frac{\operatorname{kl}(.90\ \|\ .05/K)}{\beta\log3/3}.
$$

At $\beta=.10$, [power.py](power.py) gives necessary block lengths at least 2,600, 7,120, 11,680 and 16,200 for $K=1,100,10^4,10^6$ respectively, before any quota divisibility requirement. This is a lower bound for a particular noisy family. It does not assert tight constants for the clear-bit table.

The logarithmic dependence is attainable in order on the same family. Treat each block as a batch and use all-interval mode. At start $t$ add $\log(t(t+1))$ to the first threshold in the sufficient-size proof. With no refusals and a full register choose a grid stake between $c\beta/2$ and $c\beta$ for sufficiently small fixed $c>0$. The clean penalty is $O(\lambda^2/\beta)$, leaving gain $\Omega(\beta)$ per case. Thus for fixed $\beta$ the required length grows as $O(1+\log K)$. For a known $\beta$ a single preregistered level with full level allocation also removes the small grid cost as $\beta$ varies, giving $O((1+\log K)/\beta)$ with exact arithmetic. This last variant changes the allocation in the reference implementation.
