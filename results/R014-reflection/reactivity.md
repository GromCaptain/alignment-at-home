# What survives if asking about a method changes people's decisions?

[Fixed holdout rule](holdout.md) · [Paired-world enumeration](reactivity.py)

A receipt can be offered after a choice and still affect it if the member anticipates the question. Randomly comparing a measured and an ordinary service can detect a change in the *number* of switches. Opposing changes in different people can cancel exactly. This section gives a sharp sensitivity calculation for **one frozen policy** when both the implemented action and the result of protected reflection may change.

Write $S$ for switching plans under the measured policy and $B$ for keeping the fallback under the measured reflection procedure. These are potential binary outcomes on one population, measured in separate arms. Their masses are $s,b$ and the largest compatible intersection is $U$ from the [receipt analysis](bounds.md). Assume it is attainable for this policy. In the ordinary service the two events are $S',B'$ with known marginal masses $s',b'$. These can come from additional, separately authorized arms without the method question, provided even these records have a valid interpretation. All four potential events refer to the same eligible people and meaningful comparisons with their fallback. There is no assumption that asking moves everyone in the same direction.

Suppose external evidence bounds the population mass whose switch status changes by $e_S$, and whose protected keep status changes by $e_B$. Equivalently, the symmetric differences of the respective event sets are bounded. The inequalities $|s'-s|\le e_S$ and $|b'-b|\le e_B$ are necessary for feasibility. They are all the marginal experiments can directly establish about the *minimum* amount of change. Assume no further restrictions on the ordinary events, beyond these budgets and marginals.

Define the greatest allowed additions to a set of mass $p$ that changes to mass $q$ by

$$
k(p,q,e)=\min\{q,1-p,(e+q-p)/2\}.
$$

Additions minus removals equal $q-p$ and their sum is at most $e$. On an integer count scale replace 1 by the population size and round the last term down. The **sharp upper ordinary-service harm** is

$$
H'_{\max}=\min\big\{s',b',U+k(s,s',e_S)+k(b,b',e_B)\big\}.
$$

Every new harmful case outside $S\cap B$ needs an addition to at least one set. This proves the upper inequality. For attainment start at a measured population with intersection $U$. Let $h$ be the claimed maximum, and abbreviate the budgets for additions by $k_S,k_B$. To make a set $E$ of mass $h$ belong to both ordinary events, it needs at least $u=(h-k_S)_+$ old switch mass and $v=(h-k_B)_+$ old keep mass. The marginal constraints give $u\le s$ and $v\le b$. Choose these portions of the old sets with the largest possible overlap, $\min(u,v,U)$. Their union has mass $\max(u,v,u+v-U)\le h$ by the definition of $h$. Extend it arbitrarily to mass $h$. Fill the new switch set from $E$ to size $s'$ using old switches first. This costs at most $\max(|E\setminus S|,s'-s,0)\le k_S$ additions. Fill the new keep set in the same way. The new marginals imply that both removal budgets also hold. Their common mass reaches $h$. The same construction applies to integer slots. For the lower endpoint apply the upper formula to switches and **change** judgments, starting with their maximal measured intersection $s-H_{\min}$, and subtract from $s'$.

In the holdout's $1/6$ broad-advice mixture, take the underlying exact frequencies $s=.53$, $b=.45$ and $U=.17$. Here the same cut is optimal for both constituent rules. With **identical ordinary marginal frequencies**, budgets .012 and .008 give upper harm .180, exactly at the proposed cap. Raising the first budget to .014 gives .181. Without informative budgets, unchanged marginal frequencies allow harm up to **.45** and net gain as low as **−.37**. In a different ordinary service where switching rises from .53 to .55, a .02 switch budget consists entirely of additions. With stable protected outcomes the upper harm is .19. Halving the total discrepancy budget in that case would be incorrect.

These are population statements. If the measured bound is statistical or conservative, substitution gives an upper bound on the same confidence event. Sharpness then need not survive. Separate uncertainty in ordinary marginals or budgets also needs to be included. A crossover in which the first exposure changes the second cannot by itself justify a small flip budget. The [replay](reactivity.py) tests the formula against all 65,536 assignments of four event sets to four people, aggregated into 10,611 margin and budget cases.
