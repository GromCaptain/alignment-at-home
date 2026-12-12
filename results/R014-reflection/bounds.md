# Sharp bounds on the people made worse off

[Decision and assumptions](README.md) · [Solver](decision.py) · [Replay](checks.py)

Fix a finite set of methods $M$. A person privately chooses $J$ before randomization. Their chosen reflection would either keep the provisional plan ($T=0$) or change it ($T=1$). The protected arm need only carry out the chosen procedure. Write $\pi_j=P(J=j)$ and $b_j=P(J=j,T=0)$. These are joint masses per eligible person. Let $S_i$ indicate an actual change under advice rule $i$. Relative to carrying out the provisional plan, the probability of making a person worse off is $H_i=P(S_i=1,T=0)$. The gain in expected binary agreement is $s_i-2H_i$ where $s_i=P(S_i=1)$. Unchanged plans make no contribution to either quantity.

The arms are drawn from a common population with stable potential responses under each specified intervention. A trustworthy voluntary report on a switch gives a nonempty set $K$ containing the person's actual $J$. Selective refusal may depend on all the person's responses and leaves $K=M$. Every switch still has to be counted. On nonswitches the data used here impose no further restrictions. Define $a_K=P(S_i=1,\text{report }K)$ for one rule. Additional linked records or restrictions on which people will refuse can reduce the identified set. Known stratification before treatment can be handled by applying the result within each stratum.

## A certificate and a matching population

For nonnegative capacities $c_j$ define

$$
F(a,c)=\min_{D\subseteq M}\left(\sum_{j\in D}c_j+\sum_{K\not\subseteq D}a_K\right).
$$

The inputs must have $0\le b_j\le\pi_j$, $\sum_j\pi_j=1$, and $F(a,\pi)=s=\sum_K a_K$. Under these conditions the exact endpoints are

$$
s-F(a,\pi-b)\ \le H\le\ F(a,b).
$$

For the upper bound, every harmful switch either uses a keep slot belonging to a method in $D$ or has a receipt consistent with some method outside $D$. This proves every displayed cut inequality without knowing the pairing. For sharpness draw an edge from the source to each receipt row of capacity $a_K$, edges of unbounded capacity to its permitted methods, and edges from methods to the sink of capacities $c_j$. For a fixed source-side method set $D$, all rows contained in $D$ can stay on the source side. The other rows must be cut off. Max-flow/min-cut gives $F$. This is a finite matching problem with restricted selections, related to [Molchanov's exposition of Artstein's inequalities, §2.2](https://www.cemmap.ac.uk/wp-content/legacy/resources/molchanov_mc/lectures_sets.pdf).

For integer mass units, make a distinct slot for each person within each method. Mark $b_j$ slots as keep slots. A maximum matching using only keep slots has size $F(a,b)$. **The unmatched switches must also fit.** Allow all slots and augment the matching until every switch is assigned. A full matching exists by the compatibility test with $\pi$. An augmenting path can change which switch occupies a slot but keeps every previously occupied slot occupied. It preserves all the matched keep slots and cannot add another because the initial keep-only matching was maximal in size. Assign all remaining slots to nonswitchers. This gives a population with exactly the specified method sizes, keeps and switch receipts. Interchanging keep and change slots proves the lower endpoint. For real masses the same extension follows by initializing a fractional flow on separate keep and change slot nodes, then maximizing total flow in its residual network. Augmentation from source to sink preserves the flow already entering the sink from each previously used slot node. Equivalently use scaling for rational capacities and continuity of the finite transport constraints. Convex mixtures fill the interval for laws with divisible masses.

Use the **same** initial $(J,T)$ slots across advice arms. Each arm's maximizing assignment defines its own potential switch and report conditional on those slots. Couple these assignments independently given $(J,T)$ if needed. This realizes all upper endpoints simultaneously and leaves every measured margin unchanged. Thus for an arm lottery independent of the person with probabilities $p_i$, the robust upper harm is exactly $\sum_i p_i F(a_i,b)$. Gains and separately specified average fees are linear in the lottery. This proof assumes the arms share only the stated constraints. If an arm changes the selector, a person anticipates the lottery differently, or a mechanism imposes consistency between potential switches, revisit the common coupling.

## How much information does one rule need?

With full method receipts on switches let $a_j=P(S=1,J=j)$. Then $H_* = \sum_j\min(a_j,b_j)$. Use $D=\{j:a_j>b_j\}$ with any consistent tie choice. Inside $D$ the keep mass limits harm. Outside $D$ the switch mass limits it. A switcher need only confirm whether $J\in D$. In the protected arm count the event $J\in D,T=0$. From these two counts,

$$
H\le P(S=1,J\notin D)+P(J\in D,T=0)=H_*.
$$

The full-information adverse world is still feasible after coarsening. This proves sharpness of the upper bound even if the analyst only receives the two aggregate events and total switches. The lower harm endpoint can require a different cut. For a prespecified, imperfect choice of $D$, the right side is always valid. Its excess over $H_*$ is the sum of $|a_j-b_j|$ over methods placed on the wrong side. Estimates used to choose the question need a separate pilot or valid simultaneous inference. Some distributions have a constant optimal question.

**Selective erasure.** Fix the complete planning marginals $a_j,b_j,\pi_j$ and a minimizing $D$. Allow at most $r$ mass of switch receipts to be erased after inspection. Keep $b$ trustworthy for this calculation. Over placements of these erasures, the largest still-compatible upper bound is exactly

$$
\min\{s,\ \sum_j b_j,\ H_*+r\}
$$

both for full labels on every responding switch and for the one-bit receipts. The hidden complete switch-by-method table describes the planning law. The auditor receives only the surviving records. An independently known complete table could supply the lost information directly. The refusal share here is per eligible case. If the share is per switch, multiply by $s$. For sufficiency, count unknowns as possibly outside $D$. Every erased inside receipt costs at most its mass. The other two bounds count all switches and all keep slots.

For necessity there are $s-H_*$ excess switches on methods with $a_j>b_j$, and $\sum b_j-H_*$ unused keep slots on methods with $a_j<b_j$. Erase any $e$ up to the minimum of these two numbers and $r$ from the excess switches. In a compatible alternative, move their switch status to unused keep slots on the deficient methods. Free previously matched excess switch slots as nonswitches and attach the same erased receipts to the new switches. Keep method sizes, protected outcomes, all nonerased switch labels and total switch and refusal masses fixed. This raises harm by $e$. The two worlds can use different selective refusal behavior. They give identical full labels wherever a response exists and therefore identical bits as well. If a distinct channel still reports the method on a refusal or a nonswitch, the experiment differs. A model-imposed ceiling on refusals estimates neither willingness nor eligibility.

In the concise example, with $r=20/1000$ the adverse upper limit rises from 160 to 180 out of 1,000. With 21 the same complete planning frequencies admit a refusal pattern hiding 181. Nonresponse in the protected arm can also cost precision. The [holdout](holdout.md) gives a conservative joint treatment of these two kinds of silence.
