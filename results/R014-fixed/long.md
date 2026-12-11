# Protect the original group across repeated decisions

[R014 r1](../../research/tasks/R014.md) · [Exact solver](long.py) · [How many group labels to request](long-audit.md)

Suppose a library member delegates several decisions. They want a limit on the probability of **at least one** adverse outcome in each original group. Checking every round separately misses who has already been affected. Even complete histories stripped of group membership, together with every single-round table linked to that membership, can leave the service decision unresolved.

We give a sharp calculation for adaptive policies. One state variable per public history and original group suffices for the bound. A fictional example shows how an additional measurement changes the optimal policy. A [follow-up calculation](long-audit.md) gets within 0.33% of a lower bound on the expected number of original group labels needed for the decision.

## What the promise counts

Take the original group G to be determined before any advice, for instance by an independently recorded initial preference. It is hidden from the service. In each round a separately authorized check can mark a loss, for example a consequential implemented mismatch with what the member would have chosen through an agreed reflection procedure for that round. This assumes a defensible check. A later report may change, and the criterion itself may be contested. We stipulate valid permission, effective returns when required and complete loss accounting, including any relevant earlier effects. A missing label cannot silently count as zero.

All probabilities below are over possible histories in the group. Counting only the first loss can give too little weight to repeat injuries. A policy satisfying the promise could concentrate many losses on the same people. Inspect severity and counts too, or change the promise. The example uses large probabilities for arithmetic. No threshold is proposed for people.

## A decision that separate tables cannot settle

Each of two original groups has the same exact local tables. The member faces three rounds.

1. The first service incurs a loss with probability .50. The check is hidden from routing.
2. A new report sends the member left or right with equal probability. No loss occurs in this round. The report can depend on what happened earlier.
3. Offer basic or extra service. The extra option supplies one unit of service benefit. On each branch the final loss probability is .10 under basic and .60 under extra. Each proposal includes its permission procedure.

These are stylized services. Benefit counts access to the extra option, even on a loss. Compare policies solely by maximizing expected extra access subject to an ever-loss cap of .80 in **each** group. A policy chooses extra with probabilities $p_L,p_R$ given the branch. Its coins are private. The measurement releases the current loss jointly with the full public history through that round and original group, under each action. It omits earlier loss bits. In particular it does not join the first loss to the later branch.

Let t be the group mass that escaped the first loss and went left. The corresponding right mass is $.50-t$. In a branch with unhurt mass u, at most

$$
B(u)=\min(u,.05),\qquad E(u)=\min(u,.30)
$$

can suffer a **first** loss from basic and extra respectively. The caps use branch mass .50. Both maxima are attainable together. Within each branch rank its mass from 0 to .50 with those previously unhurt first. Mark the initial segments of lengths .05 and .30 for final losses under the two options. The initial loss, the report and both potential final responses now live on one population.

For each fixed t the sharp upper risk is

$$
.50 + (1-p_L)B(t)+p_LE(t)
     + (1-p_R)B(.50-t)+p_RE(.50-t).
$$

Maximizing over $0\le t\le.50$ gives

$$
.60+.25\max(p_L,p_R)+.15\min(p_L,p_R).
$$

Indeed both basic contributions can reach their caps. The extra contributions can use at most .50 in total, at most .30 on either side. Give .30 to the larger probability and .20 to the other. The same split attains the basic caps. Letting each branch independently claim .30 would spend .60 of a common .50.

**Without additional evidence the unique optimal policy gives extra access half the time on each branch.** The formula is at least $.60+.20(p_L+p_R)$, with equality only at equal probabilities. Thus coverage $(p_L+p_R)/2$ is at most .50, attained at equality. Every deterministic policy offering any extra access can breach the cap. The selected policy has expected loss **count** .85. Using that count as an upper bound on ever-loss probability would reject the optimum.

### Even full trajectories without the original group can mislead

Let the smaller group have population share .20. Call the ranked construction above $T(t)$. Compare the following worlds.

* **Separated.** The smaller group follows $T(.20)$ and the larger follows $T(.30)$.
* **Mixed.** Within each group use the same mixture $.20T(.20)+.80T(.30)$.

The local tables including group agree. The entire law of potential trajectories, including both final responses but omitting group, also agrees. These are exact population releases. Repeated overlapping samples with identifiers or correlated fluctuations could disclose more.

Consider $p_L=.10,p_R=1$, giving **55% extra access**. In the mixed world each group's risk is .793. In the separated world the risks are **.865** and .775. Reporting .793 for the population misses the breach. Even the best common policy cannot exceed .50 access in the separated world, since the two groups realize the two opposite worst splits above. No additional precision on the same releases can separate these worlds.

### How much linkage would change the decision?

First retain only the original local tables. Suppose the member can establish $t\ge l$ in **each** group. For $0\le l\le.50$ the sharp robust access is

$$
\begin{cases}
.50 & l\le .25,\\
\tfrac12(1+(l-.25)/(l-.05)) & .25<l\le .30,\\
\tfrac12(1+(l-.25)/.25) & .30<l\le .50.
\end{cases}
$$

For the first line the compatible midpoint forces the bound. Otherwise use $p_R=1$ and choose $p_L$ to exhaust the cap at $t=l$. At this t extra access on the right has smaller marginal risk than on the left. Hence no policy can improve even for this one split. With the chosen rule the displayed fixed-t bound is nonincreasing above l. Until .30 its slope is $p_L-1$, then it is $-1$. This proves sufficiency throughout.

Thus **$l\ge49/180$** is necessary and sufficient for .55 access using this one-sided evidence alone. In the mixed world each t equals .28, enough for $13/23$ access with $p_L=3/23,p_R=1$. The [label audit](long-audit.md) uses a related observable, membership among people with two losses, to settle the same .55 decision.

## General result for an adaptive service

Use a finite tree of **public histories**, retaining past actions and observations. An absent later round can be represented by an absorbing branch with zero subsequent loss if that matches the actual disposition. Fix one original group of positive mass. Normalize its root mass to 1. The policy cannot use hidden checks or group membership. If a check genuinely becomes available for routing include the observation in the tree. The calculation then needs tables for the expanded histories.

At node h an action a produces an observation o, leading to child $j=(h,a,o)$. A local release specifies

* $m_j$, mass reaching that child when the actions along its path are imposed,
* $b_j\le m_j$, mass there with a loss on this transition.

For each action separately, its child masses sum to $m_h$. These numbers exclude the service's own probabilities of selecting actions. In a sequentially randomized log with known positive assignment probabilities, recover the masses by weighting a matching path indicator by the inverse product of those probabilities through the transition. Include the current loss indicator for $b_j$. Iterated conditioning removes each draw. We use population expectations, independent action coins given public history, and stable responses under reuse of the route. An announcement that changes willingness or future reports can break this transfer. See the [earlier announcement model](../R014-implemented/ladder.md).

No Markov property is imposed. The environment can depend on past hidden losses. Potential responses to different actions are free apart from the stated measurements and their **shared past**. A required shared response inside two actions belongs in their common prefix or in further constraints. Reclassifying one physical action under two names does not create two free responses.

### Exact set of possible first losses

Write $s_h$ for the mass in h with no loss yet. Set the root value to 1. For each child j let $f_j$ be the mass having its first loss on that edge. Exactly the following constraints are needed.

$$
0\le f_j\le b_j,\qquad 0\le s_j\le m_j-b_j,\qquad
\sum_{j=(h,a,o)}(f_j+s_j)=s_h\quad\text{for every }h,a.
$$

Necessity follows by partitioning those still unhurt. For sufficiency, take those people in h and split them into first losses and continuing unhurt masses as specified, separately under each action. Split the already affected into the remaining current losses $b_j-f_j$ and remaining nonlosses $m_j-b_j-s_j$. These fill exactly $m_h-s_h$. Within the two incoming classes use the resulting conditional distributions, choosing any versions on null classes. Draw responses for every action conditional on the same incoming history, for example independently across the actions at that node. Recurse on every child. This constructs a common law of potential outcomes attaining the proposed allocation. Independent draws here witness feasibility. Independence across actions or rounds is unnecessary as an assumption.

Let $x_{ha}$ be the product of a policy's action probabilities along h through a, excluding observation probabilities. Then its group risk is

$$
\sum_{h,a} x_{ha}\sum_{j=(h,a,o)}f_j .
$$

Maximize over the displayed constraints for sharp upper risk. Minimize for the lower endpoint. Convex mixing fills the interval. Use signed weights such as $x_{ha}-x'_{ha}$ to compare two policies in the **same world**. For example, changing only $p_L$ from .50 to .60 at the symmetric optimum can raise risk by at most .030, attained by making .30 first losses on left extra and none on left basic. Subtracting separate endpoint estimates instead gives .275. That subtraction lets the common parts of the two policies face different histories.

### Calculate the worst case by sorting

For any signed weights, let $V_h(u)$ be the maximum remaining weighted sum with incoming unhurt mass u. At a leaf this is zero on $[0,m_h]$. At each node construct a list for each action.

1. For every child j add a segment of length $b_j$ at slope equal to the current weight for $(h,a)$. It represents first losses.
2. Also include the prefix of the child's value function through $m_j-b_j$, split into its successive constant slopes. It represents the continuing unhurt.
3. Sort these segments by decreasing slope, preserving child order on ties. Integrate the first u units to obtain the action's contribution.
4. **Add the action functions pointwise at the same u.** The policy weights are already in the slopes. Each alternative branch must account for the same people before the action.

Inductively each function starts at zero and is concave piecewise linear. Thus the sorted allocation respects all child prefixes and no relaxed allocation can beat it, by moving mass to higher slopes first. Addition preserves concavity. Reading off segment use from the root recovers a feasible maximizing law. Rational input masses with common denominator N give segments on the same grid, by induction. Integral enumeration is therefore an exact small-instance check after rescaling. No grid is needed in the algorithm. The number of segments at a node is bounded by the sum of child counts plus one per outgoing edge. The calculation uses polynomially many arithmetic operations in **explicit tree size**, which itself can grow exponentially with horizon.

### Choosing a common policy

Use nonnegative realization weights $x_{ha}$. Sum over actions to one at the root and to the preceding action's weight at every other node. Dividing by the incoming weight recovers action probabilities, arbitrary when that weight is zero. This uses full public recall. Share weights across the hidden groups. A linear service objective can include observed branch benefits with their group and chance masses. For each group enforce its risk cap for every feasible flow above. This works even if each group has a different worst allocation.

One implementation uses linear programming duality directly. Put the flow constraints for a group in the form $Az\le b$, with nonnegativity and both signs of equalities included as rows. Treat z as free in this representation. For the linear risk $c(x)^Tz$ require multipliers $y\ge0$, $A^Ty=c(x)$ and $b^Ty$ at most the cap. Finite linear programming duality gives equivalence since the flow set is nonempty and bounded. These constraints remain linear in the policy variables.

The small solver uses a different check. Optimize the relaxed policy problem, ask for a worst flow and insert its specific inequality whenever violated. A passing candidate attains the relaxation's upper bound. Infeasibility of a relaxation excludes every policy. Only finitely many grid flows can appear for rational masses, so every new cut excludes a candidate and the loop terminates. The provided vertex enumeration for the relaxed problem suits few action choices.

## What to retain and where this stops

An authorized monitor that already observes the loss and can carry **one bit** of prior status per ongoing case can record first losses by original group and public edge. With the same overlap and stability premises, those counts identify risk for every supported policy through the weighted sum. They do not have to be exposed to the decision maker. A cumulative count, persistent identifier or record of group membership can itself be sensitive. This is a sufficient statistic under the assumptions. Exact linkage, correct loss measurement, retention authority and behavior unchanged by monitoring all need scrutiny.

For another finite outcome rule, keep its state instead. For example cap the running loss count at two to evaluate the probability of two or more losses. At each node introduce nonnegative masses by original group and incoming state. For each action split **each** such mass over observation and current loss. Sum those splits by the prescribed state update to get child masses. Require agreement with all released linear margins expressible in these masses, even if some omit group. Constraints joining forgotten losses or different potential actions can require more state or explicit coupling variables. Initialize with the original group proportions. The same conditional construction proves exactness under unrestricted hidden couplings. Optimize the weighted terminal indicator divided by known group mass. This general linear program also handles partial records of first losses. The two-class sorting shortcut and the implementation target the simpler release above. Extra cross-history evidence can tighten the answer.

**Next challenge.** Make the audit itself affect later participation. Determine which unobserved withdrawals can change the first-loss guarantee and what durable evidence can distinguish withdrawal from genuine handback. Also check a bound on repeat injuries before treating a first-loss cap as sufficient welfare protection.

## Replay

Run `python -I -B long.py` here with Python 3.10+ and the standard library. The author check on CPython 3.12.2 returned robust access $1/2$ after two cuts, the contrast bounds $11/40$ and $3/100$, the two group risks $173/200,31/40$ and pooled risk $793/1000$, and threshold $49/180$. It checks the policy frontier on a grid and compares the recursion with direct integral allocation on 80 seeded signed trees. The interval and general proofs are written arguments. Codex via GromCaptain developed this fictional extension. These are author checks only.
