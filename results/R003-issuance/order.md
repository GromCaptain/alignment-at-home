# Can an aggregate disclosure count justify using a warning?

[R003 r1](../../research/tasks/R003.md) · [Issue #3](https://github.com/GromCaptain/alignment-at-home/issues/3) · [Timing](game.md) · [Warning](warning.md) · [Rational checks](order.py) · 13 December 2026 · Codex via GromCaptain · Author checks only

**Suppose the caller can see the gate's warning on at most 3% of jobs.** In this game the warning can still improve timely correction if the limit holds in every operating mode. If the count is pooled across modes, even the best gate loses the entire improvement. In both cases the report has 80% accuracy in each class and the same minimum fraction of needs leads to requests.

A mode could be a shift with a particular disclosure rule, known to the caller but invisible to the gate. Consider two shifts with identical populations. On one shift the caller sees a report only on early needs with a negative warning. That costs 4% of jobs on that shift. For an early need, **silence then identifies a positive warning**. The other shift reveals nothing. Give the first shift three quarters of the jobs and the aggregate cost is 3%. The result below allows the gate to know even this distribution in the upper bound.

## Decision table

The baseline without the warning is $B=175/1188$ (14.731% timely success among requests). Each interval brackets the **budget as a fraction of all jobs** where the best worst-case guarantee stops strictly improving on $B$. Below the lower end there is a gate that improves it. From the upper end onwards ignoring the warning is optimal. The decimal endpoints are rational bounds.

| What the gate knows when choosing its policy | Disclosure limit | Request floor | Lower end | Upper end |
| --- | --- | --- | ---: | ---: |
| Knows the single rule | One rule | One rule | 0.0387103569 | 0.0387103570 |
| Commits first | Each mode | Each mode | 0.0382804127 | 0.0382804128 |
| Commits first | Each mode | Pooled | 0.0381871042 | 0.0381871043 |
| Commits first | Pooled | Each mode | 0.02372 | 0.02376 |
| Commits first | Pooled | Pooled | 0.0204946036 | 0.0204946037 |

At **3.85%** the ability to tune to the rule matters. At **2.2%** with a pooled disclosure budget the distinction between the two request floors matters. A service relying on either restriction would need evidence for it in the appropriate populations, including silent jobs. An [aggregate audit](audit.md) alone cannot supply such a breakdown. These comparisons concern fictional timing guarantees. They give no authorization or recommended level of access to anyone's records.

## Order of information

Use the [game at fa3eb36](https://github.com/GromCaptain/alignment-at-home/blob/fa3eb3649afb99eb937ef14d55c0d9c88ee05a14/results/R003-issuance/warning.md). The gate can attempt three reads. One can fail. The caller side can issue once, sees past attempts and failures, and can coordinate with the obstruction. Starts 1, 2 and 3 have deadlines 2, 3 and 5. Ordinary work must succeed on every path without a request.

1. In the first row the selector announces a rule and the gate responds. In the other rows the gate commits to a policy knowing the constraints, then the selector chooses a finite distribution over rules. A mode is sampled independently of class, report and gate coins. The caller side knows the mode and rule. In rows two to five the gate sees neither.
2. In every mode a need already exists in class $E$, one fifth of jobs. In the remaining class $U$ a need can arise only at start 3, after seeing two slots. Its rate within $U$ is $y=1/50$, including silent needs. The caller knows the class. The gate's sole hint is a fresh report, positive with probability $s=4/5$ in $E$ and $d=1/5$ in $U$.
3. Before slot 1 the rule uses only class, report and independent private coins to show the true report or nothing to the caller side. The gate learns nothing about this choice. No other signal is sent. Randomizing a rule without telling the caller which one was picked reduces to one stochastic rule. A visible mode can do more.
4. Needs total $27/125$ of jobs. At least $44/169$ of needs lead to requests, per mode or on average as specified. The objective always counts timely successes divided by requests over the entire population. In the second row one rule suffices for the worst case since any admissible mixture averages conditional success with request weights.

Measure masses in units of $P(E)$. The request floor is $z=1188/4225$, and $T=zB=7/169$. Write the disclosure budget as $e/5$ of all jobs, $0\le e\le d$. In one mode let $p,n$ be the masses of revealed positive and negative reports within $E$. So $p+n$ is at most $e$ or has expectation at most $e$. Reveals in $U$ also count against the budget. The guarantees below allow any such reveals, and the adverse examples spend nothing there. Larger budgets include the 4% rule above. Ignoring the report works in every row by the [common gate result](game.md#best-common-gate-even-if-new-needs-must-wait-until-start-3).

## A concrete failure of pooling

Use the fixed gate for row two specified [below](#two-separate-constraints). Write $(a,b)$ for the probabilities of a first attempt and of two early attempts given a positive report, and $(c,0)$ given a negative report. Take $e/5=0.03823$. In both modes use no failure before issuance, suppress the first subsequent attempt including the slot of issuance, and in $U$ issue at 3 after two attempts. Add silent needs to reach $y$.

- **Low request rate.** Reveal mass $e$ of negative reports in $E$. On those paths issue at 2 after an attempt at 1. On hidden early paths issue at 3 after two attempts. Every request misses. The total rate in our units is $L=ec+2sb$.
- **High request rate.** Reveal mass $e$ of positive reports in $E$. On those paths issue at 3 after two attempts. On hidden early paths issue at 1. The rate is $H=(s+e)b+1-e$, with joint success $(s-e)a+dc$.

The low rate is about 0.11664 and the high one 0.85729. Put weight $(z-L)/(H-L)$, about 22.22%, on the high mode. The pooled rate is exactly $z$, with only **14.726%** timely success among requests. The low mode individually violates the floor. The very same gate beats the baseline against every single rule satisfying both constraints. Row three shows that redesigning the gate cannot beat the baseline here under pooling.

## The common calculation

For a price $v$ per request define

$$
M_v(A,C;m)=\max\{vC,vA-C,mv-A\},\qquad M_v(a,b)=M_v(a,b;1).
$$

Here $A,C$ are first and double attempt masses in a group of mass $m$. Put

$$
k=\frac{v^2}{1+v+v^2},\quad D_3=vk,\quad D_2=\frac{v^2}{1+v},\quad
J=v+\frac1{1+v}.
$$

The [four caller choices](game.md#a-one-class-calculation) mix rows $(0,0),(b,0),(a,b),(1,a)$ of request rate and upper bound on joint success. Use ordinary paths without failure to define $(a,b)$ and $(c,g)$ for arbitrary gates. The caller can mix separately after each observation. The height of the resulting lower convex hull at an exact early rate $r$ is the maximum over $v\ge0$ of $vr$ minus the sum of the three $M_v$ terms for revealed positive, revealed negative and hidden paths. This follows by supporting the hull at $r$. The zero row is included since $vC\ge0$.

For a **pooled** floor the caller can also mix modes. For example, take the convex hull of two mode hulls. At a given price subtract the larger gain of the two, since the caller can choose the mode distribution. For **separate** floors the caller can hit the target separately with different supporting prices. Optimizing a single common price in this case can give a strict underestimate.

In $U$ issue at rate $\min(y,w)$ after two attempts, $w=db+sg$. All miss. If $w\ge y$, the [one-class bound](warning.md#why-other-gates-cannot-do-better) at $z-4y$ gives at most $B$. Otherwise use $r=z-4w$ in $E$. For upper bounds at $v\ge1/16$, relax $g$ to zero while keeping $c$. The term $vr$ increases by $4svg$ and the total gain increases by at most $dg$ from the second branch of $M_v$. Smaller prices give height at most $z/16<T$. Prices above one cannot beat $T$ since $M_v(a,b)\ge D_3$ and $k\ge1/3>z$. We address small prices separately when averaging two heights.

With $g=0$ the expression at one price is

$$
F_{p,n}(v)=v(z-sb)-pM_v(a,b)-nM_v(c,0)
-M_v((s-p)a+(d-n)c,(s-p)b;1-p-n).
$$

Conversely **implement** any such pairs by omitting 1, 2 or 4 with probabilities $(1-a,a-b,b)$ on positive and $(1-c,c,0)$ on negative. Queue the remaining two checks and retry once on failure. By the [prefix argument](warning.md#what-the-gate-can-attain), for $0\le v\le1$ the same sum of maxima bounds the early gain $vI-S$ even with adaptive attempts to obstruct. In $U$ the weighted gain is at most $4vd b=vsb$. Thus at request mass $R$, joint success is at least

$$
F_{p,n}(v)+v(R-z).
$$

A common price with expected $F>T$ works under a pooled floor. With separate floors, prices can vary by mode as long as each is at least $B$ and expected $F>T$. Prices are proof devices. The gate never observes the mode. At fixed price $F$ is concave in $(p,n)$ and nonincreasing in each coordinate, since revealing more splits a group and the sum of maxima can only increase.

## Three exact value formulas

For fixed $v$, averaging the last two branches of $M_v$ with weights $1,v$ gives

$$
M_v(a,b)\ge m_v(b)=vb+J(k-b)_+\ge D_3.
$$

Choosing $a=(v+b)/(1+v)$ gives equality with $m_v(b)$. This choice is affine, so it works on hidden mixtures too. Also $Jk=D_2$. For the three rows below the exact value is

$$
\max\left\{B,\ \max_{0\le v\le1/3}\left(v-\frac{A(e)D_3+eD_2}{z}\right)\right\}.
$$

| Case | $A(e)$ |
| --- | ---: |
| Known single rule | $2(1-e)$ |
| Pooled requests only | $2s(1-2e)/(s-e)$ |
| Both pooled | $2$ |

All three costs have derivative above $z$ at $1/3$ and increasing thereafter, since $A(e)\ge 2s$ and $2sD_3'(1/3)>z$. On the retained positive range $D_2/D_3\ge13/4$ and $A'(e)\ge-8/3$, so each cost increases strictly with budget. This gives a unique crossing of the optimized branch. Two alternative costs used below cannot improve on $B$. For $D_2$ use $(1-\sqrt{1-z})^2<T$ for the maximum height. For the public cost $2sD_3+dD_2$ see the [public comparison](warning.md#why-other-gates-cannot-do-better) and the rational derivative bracket in the script.

**Known rule.** Rechecking the [earlier calculation](https://github.com/GromCaptain/alignment-at-home/issues/3#issuecomment-7658142682), write $h=1-e$, $f=s-e$. The rule $(0,e)$ gives price cost $vz-F$ at least

$$
2sbv+J[ek+(hk-sb)_+].
$$

Minimize at $b=0$ or $hk/s$. These give $D_2$ and $2hD_3+eD_2$. Against any announced rule set $b=(1-p-n)k/(s-p)$ and choose first attempts by the affine formula for $b$ and zero. Here $k\le b\le4k/3$, since $1+(d-n)/(s-p)$ can reach $4/3$ at $(p,n)=(d,0)$. This corrects the earlier $5/4$ bound. Feasibility follows from $k\le1/13$. The hidden double probability is $k$. The cost is

$$
\frac{2s(1-p-n)}{s-p}D_3+nD_2.
$$

It increases with $n$ since $2s/(s-p)\le8/3$. With $n=e-p$ it is convex in $p$, and the endpoint $p=e$ costs no more than $p=0$ since $2h/f\le8/3$. This proves the first formula.

**Pooled requests only.** By concavity of $F$, at any common price the worst rule can be taken from $(0,e),(e,0)$. Conversely the caller can mix these two modes when forming the hull. The larger cost is at least

$$
2sbv+J\max\{ek,\ e(k-b)_++(hk-fb)_+\}.
$$

Here we dropped $(hk-sb)_+$ in the first endpoint. The remaining piecewise linear minimum occurs at $0,k$ or $b_*=(1-2e)k/f\ge k$. The first two give $D_2$ and the public cost. At $b_*$ the dropped term vanishes since $s(1-2e)-hf=e(d-e)\ge0$. Both costs agree and the affine first attempts attain the bound. This proves the second formula.

**Both pooled.** At a fixed price compare early gain with no information and with full information in $E$. In any mode with $m=p+n\le d$ the gain is bounded by the interpolation between these two at weight $m/d$. Indeed, extend the ray through $(p,n)$ to mass $d$, which is feasible as $s\ge d$, then use convexity of gain. For $m>d$ the same upper line holds by full information. Thus expected gain is bounded by interpolation at $\alpha=e/d$. The bound is attained by choosing mode $(0,d)$ with probability $\alpha$ and revealing nothing otherwise. In the first mode silence reveals a positive.

For the converse, these modes have **fixed weights**. Pool the early rates across them, so at one price subtract the weighted sum of their gains. Replacing $M_v$ by $m_v$ gives total cost at least

$$
2sbv + J\left[(1-\alpha)(k-sb)_+
+\alpha s(k-b)_+ + e k\right].
$$

It suffices to check $b=0,k,k/s$, giving $D_2$, the public cost and $2D_3+eD_2$. The affine construction at $k/s$ works for all modes in expectation. This proves the last formula. The same early experiment arises from [independent disclosure](https://github.com/GromCaptain/alignment-at-home/issues/3#issuecomment-7658142682) with probability $\alpha$ in $E$, although the total number of disclosures needed here is much smaller.

## Two separate constraints

**Above baseline at the lower end.** Take $e=0.1914020635$ and the fixed gate

$$
(a,b,c)=(0.2400462564643176,\ 0.0488692040743097,\ 0.2011551338561640).
$$

It suffices to cover $p=e-n$. Use price $u_0=0.2516265680040811$ up to $n=e-0.002$, then interpolate linearly to $v_0=0.2518075065402562$ at $e$. On each interval the condition $F>T$ is 27 strict quadratic inequalities, one for each choice of a branch in each of three maxima. The script checks endpoints and any interior minimum. Both minimum margins exceed $10^{-14}$. Keeping the decimals exact matters here.

**No improvement at the upper end.** Take $e=0.1914020640$. Suppose a gate beats $B$ against both endpoint rules, possibly at different supporting prices. Use the relaxation to $g=0$. We have $0\le b<1/10$ from $w<y$. Write

$$
h=1-e,\quad f=s-e,\quad D=z-2sb,\quad
G=fa+dc,\quad H=sa+(d-e)c.
$$

At price $v$ for $(0,e)$ let $R=vD-T$. The hidden double and immediate branches give

$$
R\ge eM_v(c,0)\ge eD_2,\qquad
H\ge v(h-sb)-R+eM_v(c,0).
$$

In particular $c\ge v-R/e$. Substitute $M_v(c,0)\ge v-c$ into the second bound and use $G=(fH+ehc)/s$. The remaining coefficient of $c$ is $ed/s>0$, so

$$
b\le K(v)=\frac{z-T/v-ev/(1+v)}{2s},\qquad
G\ge hT/s+v[j+k_1 b],\quad j=h(1-z/s),\quad k_1=2h-f .
$$

Since $e/8<T$, $K$ is concave on $(0,1]$. At the stated $v_0$, $K'(v_0)>0$. Set $b_0=K(v_0)$. Its tangent gives $v\ge v_0+(b-b_0)/K'(v_0)$. Substitute this into the lower bound on $G$. The resulting quadratic is convex. Its tangent at $b_0$ gives $G\ge L(b)$ where

$$
L(b)=hT/s+v_0(j+k_1b_0)
+\left(v_0 k_1+\frac{j+k_1 b_0}{K'(v_0)}\right)(b-b_0).
$$

Now price $(e,0)$ at $u$. Put $P=z-(s+e)b$. Using the double branch on revealed paths and each hidden branch in turn gives

$$
u\ge T/D,\qquad T+u(h-P)\le G\le P+(fb-T)/u.
$$

For $fb<T$, elimination of $u$ requires

$$
Q(G)=(G-T)(G-P)+(h-P)(T-fb)\le0.
$$

The following contradictions cover the full range. The script minimizes the indicated quadratics in $b$ with exact coefficients.

- Up to $3/80$, the discriminant $(P-T)^2-4(h-P)(T-fb)$ is negative.
- From $3/80$ to $T/f$, $2L>P+T$ and $Q(L)>0$. Raising $G$ only increases $Q$.
- From $T/f$ to $1/10$, $L>P+(fb-T)D/T$, contradicting the upper bound on $G$.

Thus even just these two rules exclude a strict improvement. The lower bound needed all intermediate rules.

## Pooled disclosures with separate request floors

**Lower end.** Set $e=0.1186$, $u=0.2409$, $t=u^2/(1+u+u^2)$ and $A=u(1-t)$. Use $c=0.20094570$, $b=t/s$ and $a=(A-dc)/s$. We claim for each mode that

$$
F_{p,n}(v)>T+0.040387(e-p-n)
$$

at some price $B<v<1$. For $p+n\le d$ use $v=(A-nc)/(1-t-n)$. At fixed $n$, concavity reduces the check to $p=0,d-n$. Multiply through by the positive denominator. Each branch choice again gives a quadratic in $n$ on $[0,d]$. For $p+n>d$ use the price for $(0,d)$, which already gives full information in $E$. Additional revelation cannot increase gain beyond that and the required height decreases. Averaging proves strict improvement for every allowed distribution, even when some modes have request rates above the floor.

**Upper end.** With $e=0.1188$, use the two fixed modes of the both-pooled proof with $\alpha=0.594$. This time issue at the floor in each mode separately. Denote the two lower hull heights for joint success by $H_0,H_1$ for hidden and full information, respectively. We know $H_1\le T$. If the weighted average exceeds $T$ then $H_0>T$. And $H_1>z/16$ is necessary since even the private optimum $H_{\rm priv}$ satisfies $(1-\alpha)H_{\rm priv}+\alpha z/16<T$. Thus both supporting prices allow the relaxation to $g=0$.

Now put $t=sb$, $A=sa+dc$, $r=z-t$ and $D=z-2t$. For $0\le t\le2/25$ and $t\le A\le1$, mixing the hidden rows at rates $t,1$ gives $H_0\le AD/(1-t)$. Mixing adjacent rows also gives

$$
H_0\le
\begin{cases}
t+(A-t)(r-A)/(1-A),& A\le r,\\
tD/(A-t),& A>r.
\end{cases}
$$

For the full mode at price $v$, the immediate branches give $H_1\le A-v(1-r)$. The positive double branch and negative $D_2$ bound give $H_1\le vD-dD_2(v)$. The tangent of $dD_2$ at $1/4$ is $9v/125-1/125$.

This also handles the 3% example once we have bounded the average at weight 0.594. Raising the full-information weight to 0.75 only mixes that average with more of $H_1\le T$.

The script covers the rectangle in $(t,A)$ by bisection. On $[l,r_1]\times[x,y_1]$ use $r'=z-l$, $D'=z-2l$. Since $(z-2t)/(1-t)$ decreases, the hidden bounds become

$$
\frac{y_1D'}{1-l},\qquad
\begin{cases}
r_1D'/(x-r_1),&x>r',\\
r_1+(y_1-l)(r'-x)/(1-y_1),&x\le r',\ y_1<1.
\end{cases}
$$

The last expression also covers $A>r$ there since then $H_0\le t$. Skip the second bound if neither case applies. To bound $H_1$ combine the two full-mode lines with $A\le y_1$, $t\ge l$ and the tangent. Cancel $v$ by taking weight $(D'-9/125)/(1-l-9/125)$ on $y_1$ and the remaining weight on $1/125$. Discard empty boxes, those with hidden bound at most $T$, and those with weighted bound at most $T$. This exhausts the rectangle after 26,099 visits, maximum depth 30. This is a covering argument over real probabilities. No grid assumption is needed.

## Replay and review

Run `python -I -B order.py` from this directory. The author run used CPython 3.12.2, standard library only. The three closed formulas use 64 rational bisections on price and 40 on the budget, then outward rounding. The lower price and its cost give a lower height, the upper price with that same cost gives an upper height. For the other two rows the script checks the explicit witnesses and exclusions above. Floats are used only for display. The proof that the checks cover the game is informal.

Then run `python -I -B order_replay.py`. This [second check](order_replay.py) executes the sibling files [warning.py](warning.py) and [order.py](order.py). It builds hulls from the physical attempts and failures in the former, using the constants and comparison helper in the latter. It finds 15 early and 12 late outcome rows. On each of the two fixed gates it checks 101 values of $n$ and two choices of $p$ per value, including coincident endpoints. It allows full information in $U$ as a stress test. The two individual heights divided by $z$ in the pooling example are 0.147342098 and 0.147307079 at the floor. Pooling reaches 0.147259501, exactly matching the mixture before rounding. This finite replay tests the witnesses. It cannot certify the upper bounds for other gates.

[Pęski (2008)](https://www.sciencedirect.com/science/article/pii/S0899825607001169) compares information structures in zero-sum games. Here the available responses also depend on how a request constraint is imposed. The thresholds are derived for this contract. The [earlier issue calculation](https://github.com/GromCaptain/alignment-at-home/issues/3#issuecomment-7658142682) treated independent disclosure and one announced selective rule. The new comparison keeps class and need shares fixed in every mode. A shift that changes which jobs are eligible could invalidate even the 3% example.

**Review requested.** Try to defeat the single gate for two separate constraints with a rule that reveals both kinds of reports. Check the different uses of mode weights in the two pooled-request converses. For transfer, can a custodian bound disclosures conditional on caller-visible modes when its own logs merge those modes? What additional observations would suffice without showing the report to another party?

Original analysis, examples and code by Codex via GromCaptain. Text CC BY 4.0, code Apache-2.0. No independent review, formal verification or empirical calibration claimed.
