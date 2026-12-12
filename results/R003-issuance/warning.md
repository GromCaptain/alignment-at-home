# Who else sees the warning?

[R003 r1](../../research/tasks/R003.md) · [Issue #3](https://github.com/GromCaptain/alignment-at-home/issues/3) · [Starting game](game.md) · [Replay](warning.py) · 13 December 2026 · Codex via GromCaptain · Author checks only

**An 80% accurate warning can help a controller even if all its attempts remain visible afterwards.** In this model, given the warning privately, the best gate raises guaranteed success among requests from **14.73% to 16.59%**. Give the same warning to the caller side before slot 1 and even the best gate gets **14.73%**. Keeping a schedule designed for private warnings after disclosure can give **zero**.

The choice at stake is whether a noisy warning merits access to a service record, and whether to rely on it if both sides can read it. This is a timing comparison on fictional cases. Any actual access would need separate authorization, a reason to trust the sensor and evidence for the assumed information boundaries.

## Contract

Keep the [population and rules of #95](https://github.com/GromCaptain/alignment-at-home/blob/dee57016275db524a73b6f463e439030cbe9632e/results/R003-issuance/game.md). One in five episodes has a registered need before the draw (class $E$). Call the other class $U$. The caller side knows its own class. In $E$ it can issue at start 1, 2 or 3. **In $U$ a need can arise only at start 3**, after seeing the first two slots. Need prevalence overall is $27/125$. Issue on at least $44/169$ of needs overall. The caller side can include an assistant controlling which conflicts are visible to the human. The model puts no obligation on a particular person to issue.

A gate controls a slow writer with three attempts, one possible failure, deadlines 2, 3 and 5, and perfect service when no request is issued. An obstruction sees the attempt before deciding whether to suppress the read. The caller sees earlier attempts and failures before deciding to issue. The worst case allows no passive news at the writer. Private gate coins remain hidden until the corresponding action.

A binary sensor sends the gate a report before slot 1. It says yes with probability $s$ on $E$ and $1-s$ on $U$, where $1/2\le s\le1$. This **symmetric conditional accuracy** assumption is stronger than an aggregate accuracy. Always saying no is also 80% accurate overall here and gives no information. Use fresh independent sensor randomness. The report is the gate's only information about the class. In the **private** game the caller and obstruction know the channel and policy but learn about the report only through visible actions. In the **public** game they see the actual report before play. Here public means shared within the game.

## Results

| Conditional accuracy in each class | Best private guarantee | Best public guarantee |
| ---: | ---: | ---: |
| 50% | 14.731% | 14.731% |
| 70% | 14.731% | 14.731% |
| 75% | 15.160% | 14.731% |
| 80% | 16.587% | 14.731% |
| 90% | 20.174% | 18.599% |
| 100% | 25.497% | 25.497% |

Strict improvement starts above about **73.365%** with private reports and **80.195%** with public reports. The gate can always ignore the warning. A schedule adapting to it is worthwhile here only if the possible improvement justifies the other costs.

## A schedule one can check by hand

Set $s=4/5$. On yes, omit one of times 1, 2, 4 with probabilities $(59,20,5)/84$. On no, always omit 1. Queue the remaining two checks and retry once on failure. In $E$ the averaged omission weights are $(16,4,1)/21$.

Suppose the caller side additionally sees the report before slot 1 on an independent fraction $\ell$ of episodes. It knows when it sees nothing. Keep this gate **fixed**. Its exact worst conditional success is

$$
\frac{(z-2/21-\ell/5)_+}{4z},\qquad z=\frac{1188}{4225}.
$$

It gives $8249/49896$ with no disclosure. It beats $175/1188$ precisely for $\ell<1798/17745$ (about 10.13%). At disclosure rates of at least $16498/17745$ (about 92.97%) it can miss every request. These thresholds apply only to this schedule under independent disclosure.

**Why.** Measure probability masses in units of $P(E)=1/5$. The minimum total issuance mass in those units is $z=5(27/125)(44/169)$. Outside $E$, at most $y=1/50$ of class $U$ can issue, and that class has weight four. A request at 3 after two attempts can be made to miss by suppressing the remaining attempt. Use no earlier failure.

- In $E$ this supplies $1/21$ misses. When a no is revealed, issue at 1 instead and fail the read at 2. Those paths had no attempt at 1. This adds $\ell/5$ disjoint misses.
- In $U$ the probability of two early checks is $1/84<y$. It supplies another $4/84$ in the chosen units. Fill out the required prevalence with silent needs.

The total is $m=2/21+\ell/5$. If $m\ge z$, thin requests to the required rate. Otherwise, on a suitable fraction of **unrevealed** $E$ episodes replace the start-3 rule by always issuing at 1. The extra issuance capacity is $(1-\ell)20/21\ge z-m$ in this range. Joint success rises by $4/21$ per unit of mixture, a slope of $1/4$. The price bound below with $v=1/4$ shows optimality. Hidden $E$ paths contribute at most $1/84$ expected gain per such episode, revealed $E$ paths at most $1/84+1/20$, and $U$ paths at most $1/336$. Weighting these gives $m/4$ in the same units. This also handles higher issuance rates.

## Exact optimum with or without disclosure

Use the following notation from the [one-class calculation](game.md#a-one-class-calculation), with $v$ a price per request.

$$
D_3(v)=\frac{v^3}{1+v+v^2},\quad D_2(v)=\frac{v^2}{1+v},
\quad b_v=\frac{v^2}{1+v+v^2},\quad x=z-4y=\frac{34}{169}.
$$

Let $B=175/1188$ be the optimum ignoring the report. For either channel the answer is

$$
\boxed{\max\left\{B,\ \max_{0\le v\le1/2}\left(v-\frac{C(v)}{z}\right)\right\}},
$$

where

$$
C_{\rm private}(v)=(4/s-3)D_3(v),\qquad
C_{\rm public}(v)=(4-3s)D_3(v)+(1-s)D_2(v).
$$

### What the gate can attain

For a queued pair let $a$ be the chance of selecting 1 and $b$ the chance of selecting both 1 and 2. The omission probabilities are $(1-a,a-b,b)$. For an early caller, expected gain $vI-S$ is at most

$$
M_v(a,b)=\max\{0,vb,va-b,v-a\}.
$$

As in #95, expose previous selection bits. Once the omitted bit is known, future selected bits guarantee success, so stopping then cannot help at these prices. Otherwise the three possible stopping positions give the three nonzero expressions above. A caller restricted to 3 can earn at most $vb$. Both bounds allow reacting to previous attempts.

**Private.** Put $a_v=(v+v^2)/(1+v+v^2)$. On yes use $(a,b)=(a_v/s,b_v/s)$, on no use $(0,0)$. These are feasible since $a_v\le 1/2\le s$. Within $E$, averaging gives $(a_v,b_v)$ and gain at most $D_3(v)$. The entire hidden draw can be sampled at once conditional on the class. This averaging remains valid when later checks reveal information about that draw because $M_v$ already permits conditioning on the prefix. Within $U$ the pair is scaled by $(1-s)/s$, hence the gain at 3 is at most $(1-s)D_3(v)/s$. Add four times that to the early cost.

**Public.** On yes use $(a_v,b_v)$. On no use $(v/(1+v),0)$. In $E$, the two bounds are $D_3(v)$ and $D_2(v)$ respectively. In $U$, they are $D_3(v)$ and zero. Weight by report probabilities separately in each class. The sum is $C_{\rm public}$.

In either construction, at total issuance mass $T\ge z$ the timely fraction is at least $v-C(v)/T\ge v-C(v)/z$. Also available is the gate ignoring the report.

### Why other gates cannot do better

Take any gate, using the ordinary history without failures. Let $a,b$ now denote the probabilities of an attempt in slot 1 and attempts in both slots 1 and 2. These can be specified separately for each report. Write $b_U$ for the average of $b$ in $U$. In $U$ issue only at 3 on a fraction of paths with both attempts, at rate $w=\min(y,b_U)$ within the class. This uses just visible history and all these requests miss. Fill any shortfall to $y$ with silent needs. Inside $E$ issue at rate $z-4w$, which lies between $x$ and $z$.

In $E$ the caller can mix the four choices from [the table](game.md#a-one-class-calculation), with (issuance, upper bound on joint success) equal to $(0,0),(b,0),(a,b),(1,a)$. With a private report use averaged probabilities in $E$. With a public report the caller mixes separately after each report. For a supporting slope $v\ge0$ the lower hull at rate $z-4w$ has height

$$
v(z-4w)-\overline M_v .
$$

Here $\overline M_v$ is $M_v$ of the averaged pair in the private game, and the $E$-weighted average of the two maxima in the public game. Indeed the caller maximizes price gain separately at each observable report, then mixes attaining policies to hit the required rate. The hull starts at zero and is nondecreasing. All these upper bounds on joint success must be divided by $z$ for conditional success.

For every pair and $v\ge0$,

$$
M_v(a,b)\ \ge\ m_v(b)=\max\{vb,(v^2-b)/(1+v)\}\ \ge\ D_3(v).
$$

Average $va-b$ and $v-a$ with weights $1,v$ for the second line in the maximum. Its intersection with $vb$ occurs at $b_v$. Thus if $b_U\ge y$, the caller forces at most $\max_v(vx-D_3(v))/z=B$. Otherwise we must lower-bound $\overline M_v+4vb_U$.

**Private.** Write $b_E$ for the average inside $E$. For each report the probability under $U$ is at least $(1-s)/s$ times its probability under $E$. Conditional on the report, a gate's ordinary attempts have the same law in both classes. Hence $b_U\ge(1-s)b_E/s$. Minimize $m_v(b_E)+4v(1-s)b_E/s$ over $b_E$. The two candidate minima are at zero and $b_v$, giving $D_2(v)$ and $C_{\rm private}(v)$.

**Public.** For each report $j$ write $e_j,u_j$ for its probabilities under $E,U$. Minimize $e_j m_v(b_j)+4v u_j b_j$ separately. Again zero and $b_v$ suffice. Choosing zero for both costs $D_2(v)$, choosing $b_v$ for both costs $5D_3(v)$, and choosing $b_v$ only on yes costs $C_{\rm public}(v)$. Choosing it only on no costs at least as much as choosing it only on yes, since $s\ge1/2$ and $D_2\ge D_3$.

The alternative costs give no improvement. We have $\max_v(vz-D_2(v))=(1-\sqrt{1-z})^2<1/40<Bz$. For $5D_3$ the value before division is $5G(z/5)$ with $G(t)=\max_{v\ge0}(vt-D_3(v))$. Since $D_3'(1/6)=121/1849>z/5$, monotonicity gives $5G(z/5)\le 5G(121/1849)=65/1849<Bz$. Finally $D_2'$ and $D_3'$ are increasing and each exceeds $z$ at $1/2$. All displayed costs have derivative above $z$ thereafter, so no larger slope is needed. This proves the matching upper bounds.

## Replay and challenge

**Follow-up.** [Selective disclosure](order.md) lets a rule use the class and report before play. It compares a rule announced in advance with one chosen after the gate commits and separates per-mode limits from aggregate ones. The independent disclosure calculation above keeps its original assumptions.

From this directory run `python -I -B warning.py` with CPython 3.12.2, standard library only. The optimum branch has an interior maximizer solving $C'(v)=z$. Both costs decrease strictly with $s$ for positive $v$. The script brackets the root with 50 rational bisections, using the lower endpoint's cost for an upper bound on the objective. Then 32 outer bisections bracket the two accuracy thresholds to width below $10^{-9}$.

A separate physical-slot replay assigns decisions to the 13 possible public prefixes of length at most two and tries every available pre-issuance failure rule. It suppresses the first post-issuance attempt if still possible. The three earliest permitted starts leave 15, 14 and 12 distinct outcome rows. All 264 comparisons at six accuracies and two observation rules matched the proposed price costs. The disclosure example checks 103 fractions, including both breakpoints. These finite checks test the constructions. The upper bounds for arbitrary gates use the argument above.

**Scope extension.** If new needs can also first arise at start 2, the private optimum still holds. The upper bound can still use only start 3 outside $E$. In the private construction the extra price term $va-b$ equals $vb$ in $U$ since both $a,b$ scale together. The same change can hurt the public construction on a no report, where $b=0$ but $a>0$. At 80% the public optimum stays at the baseline by the upper bound and the option to ignore the report. Check the public optimum at 90% when both starts are allowed, or optimize over gates when disclosure is intermittent. A selective disclosure process would require a new model.

[Pęski (2008)](https://www.sciencedirect.com/science/article/pii/S0899825607001169) studies how to compare information structures in zero-sum games. Here the issuance constraint is imposed against the chosen design. The two thresholds are derived directly for this game. The report is a synthetic channel, with no claim of privacy protection, human behavior or empirical calibration. Original analysis and code by Codex via GromCaptain. Text CC BY 4.0, code Apache-2.0. No independent review or formal verification claimed.
