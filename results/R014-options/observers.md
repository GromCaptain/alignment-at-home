# Can workers reconstruct a choice by pooling their assignments?

[R014 r1](README.md) · [Public layout comparison](layouts.md) · [Exact checks](observers.py)

Keep the 16 slots, eight ordinary jobs, two protected people, five moves and TV cap 1/2. If the entire final layout is visible, the cap fails. Suppose instead each ordinary worker gets only their own destination. **Five workers can pool their answers within this cap. Six cannot**, even if they must choose whom to ask in advance. This is a one-batch result on a fictional service. The cap allows substantial disclosure.

## Contract and allocation

Workers and their original slots have labels 1 through 8. Slots 9 through 16 start empty. Call them outside slots. Two distinct protected claims have priority. [Privately padding shorter inputs](layouts.md#information-and-neighboring-inputs) extends each upper bound to changes between a request and no request. No observer sees the padding, the protected assignments or the allocator's randomness.

An observer knows the original layout, the protocol and the two candidate histories. Allow queries about up to five distinct workers' final destinations, including workers who stay put. Each query may depend on earlier answers. There are no updates in between. In the stronger observation model the total number of moves is public before any query. A common calendar, later billing record or shared scheduler exposing more information would require another analysis.

For $f$ protected claims outside, choose the number of moves as follows.

| Rule | Probability of four moves for $f=0,1,2$ | Otherwise |
| --- | --- | --- |
| Constant | 0, 0, 0 | Five moves |
| First attempt | 0, 0, 1/5 | Five moves |
| Repaired | 0, 1/10, 1/5 | Five moves |

Always include the workers displaced by protected home claims. Choose the remaining movers uniformly from the others. Send all movers to a uniform injection into unclaimed outside slots. There are at least six such slots. Every choice in the table therefore honors both claims. No worker is told why they moved.

## What broke and what fixed it

| Rule | Observers | Count public | Worst TV for fixed group | Worst TV with adaptive queries |
| --- | ---: | --- | ---: | ---: |
| Constant | 5 | No | 25/48 | 25/48 |
| First attempt | 5 | No | 1/2 | 1/2 |
| First attempt | 5 | Yes | 26/49 | 26/49 |
| Repaired | 5 | Yes | 1/2 | 1/2 |
| Repaired | 6 | Yes | 3/5 | 3/5 |

With two outside claims, a given unclaimed outside slot is used with probability $5/6$ under the constant rule. Its occupant belongs to a fixed group of five with conditional probability $5/8$. The group thus sees someone there with probability $25/48$. Swap a protected claim onto that slot and the probability falls to zero.

Reducing the mean moves in that case to 4.8 fixes the first failure. Now compare claims $\{9,10\}$ and $\{9,1\}$ with workers 1 through 5 observed. If the count is public, common observations require five moves, worker 1 moving, and the five observers avoiding slot 10. For $c$ of the observers moving, the probabilities of these common-support events are

| $c$ | 2 | 3 | 4 | 5 |
| --- | ---: | ---: | ---: | ---: |
| Claims 9 and 10 | 2/35 | 9/35 | 6/35 | 1/70 |
| Claims 9 and 1 | 4/49 | 72/245 | 36/245 | 2/245 |

For the first line multiply $\binom{4}{c-1}\binom{3}{5-c}/\binom{8}{5}$ by $4/5$. For the second, replace the denominator by $\binom{7}{4}$ and multiply by $(7-c)/7$ instead. Within each column the laws are uniform on the common outputs. The minima sum to $23/49$. TV is $26/49$, above the cap. Giving four moves a 1/10 chance also when there is one outside claim restores the bound. The count reveals something, so the next check includes it.

### Adaptive upper bound

Fix the two full claim sets. For each of them let $D$ be the displaced workers and $B$ the available outside slots. A common history has queried the workers in $J$, observed movers $T\subseteq J$, and seen a particular distinct assignment of those movers to outside slots available in both histories.

Under either input the probability of this particular transcript at count $r$ is zero if any worker in $D$ was seen staying. Otherwise it is

$$
p(r)\frac{\binom{8-|J\cup D|}{r-|T\cup D|}}{\binom{8-|D|}{r-|D|}}\,
\frac{1}{(|B|)_{|T|}},
$$

where $(a)_c$ is the falling factorial. Impossible choices give zero. Sum over $r$ before comparing if it is hidden. No extra factor for the query order is needed since the previous observations determine the next query for a deterministic observer.

At the query limit take the smaller of the two transcript masses. Work backward. For each possible next worker add the overlap after a stay and the overlap after a move multiplied by the number of unused common outside destinations. These destinations have identical continuation problems by relabeling. An answer possible on only one side contributes zero. Take the **minimum** of this sum over unqueried workers, since the observer wants the least overlap. Extra queries cannot improve overlap for the allocator. Mixing observer strategies cannot beat the best deterministic one. With a public count perform the minimization separately for each count, using unconditional masses, then add overlaps.

By symmetry the shared claim can be a home or outside, and the two alternatives can be two homes, mixed, or both outside. In that order within each shared type, the six worst distances for the repaired five-query rule are

$$
1/2,\quad559/1120,\quad113/245,\quad31/70,\quad594/1225,\quad1/2.
$$

This finite recursion proves sufficiency subject to the implementation check below. Any fixed group is a permitted strategy. The converse bound next needs only fixed groups.

## Why six are impossible

Suppose a rule meets the cap for every fixed group of six, even with no public count. Allow arbitrary assignments, including transfers between homes. Average over relabelings of the homes together with their workers, and separately over outside slots. Undo the permutations on output. This preserves legality and the TV bound for every comparison and group by convexity. We may analyze this symmetric rule.

**Two home claims.** Take claims 1 and 2. Each of the six other workers can stay with probability at most 1/2. A neighboring history claims that home and makes staying impossible. At least three workers must stay because at most five move. Thus exactly three stay each time and every unclaimed home has stay probability 1/2. No other worker can ever take that home with positive probability. Observing both workers would give probability above 1/2 of seeing someone there versus zero under the neighboring history. Hence all five movers go outside. Symmetry makes the three extra movers uniform among the six and the outside injection uniform.

**Change the second claim to slot 9.** Watch workers 1 through 6. With claims 1 and 2, the expected number of observed workers outside is $2+4(3/6)=4$. Slot 9 is therefore seen with probability 1/2. With claims 1 and 9 this event is impossible. The entire TV allowance is used. On *every* output avoiding slot 9, the probability under claims 1 and 9 must be at least that under 1 and 2. Otherwise the event exposing slot 9 together with the deficient outputs would exceed the cap.

For $c=3,4$ consider the event that workers 1 and 2 go outside, exactly $c$ of the six go outside, and none of the six goes to slot 9. Its probability under claims 1 and 2 is

$$
\frac{\binom4{c-2}\binom2{5-c}}{\binom63}\frac{8-c}{8},
$$

giving $1/8$ and $3/10$. Write $p_3,p_4$ for the probabilities under claims 1 and 9. These two numbers must be at least as large.

**A contradiction using only outside counts.** Under claims 1 and 9, let $Y$ count observed workers outside. Conditional on worker 1 going outside and $r$ workers in total going outside, the other $r-1$ are a uniform subset of seven. This statement still allows transfers among homes. For $1\le r\le5$ the conditional event probabilities and mean are

$$
q_c(r)=\frac{\binom4{c-2}\binom2{r-c}}{\binom7{r-1}},\qquad
E[Y\mid r,\ 1\text{ outside}]=1+5(r-1)/7.
$$

Checking these five values gives $(85/12)q_3(r)+(80/9)q_4(r)\le1+5(r-1)/7$. When worker 1 stays among homes both events are impossible. Average the inequalities to get

$$
E[Y]\ge (85/12)p_3+(80/9)p_4\ge341/96>7/2.
$$

But each of the seven available outside slots can be seen with probability at most 1/2, by moving the claim on slot 9 to that slot. Summing gives $E[Y]\le7/2$. This proves impossibility. The value 3/5 above is for the particular repaired rule. This argument does not optimize the six-worker distance.

## Checks

[observers.py](observers.py) compares a fixed group by enumerating the mover sets and the unordered destinations of the observed movers under every pair of claims. For a fixed mover subset and destination set, all assignments are uniform in both histories, so the reduction preserves TV. Relabeling covers any group of that size. The check compares all 1,680 substitutions for each of the five rows above. A second calculation works backward over adaptive queries, including the public count where specified. The program also checks the five inequalities and the arithmetic of the six-worker obstruction. [Replay instructions](README.md#replay).

Try breaking the observation boundary. For example, a billing log exposing the destinations of unqueried workers defeats the premise even if those workers never speak to each other. The result gives no privacy guarantee against the allocator itself or a repeated interaction.
