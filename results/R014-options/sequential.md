# What if the first booking is binding?

[R014 r1](README.md) · [Unexecuted proposals](retries.md) · [Exact check](sequential.py)

The [batch rule](README.md#exact-batch-admission-rule) waits for both people. Suppose the first member must receive their room now. The second may choose after seeing which rooms ordinary jobs occupy. **At most four ordinary jobs fit, even with unlimited moves. Four require exactly five moves in the worst case, counted across both deliveries.** The same disclosure cap allows seven jobs with five moves in a batch.

## Contract

There are 16 slots and $m$ ordinary jobs in known homes $O$. The first member privately claims one slot $a$ or none. Honor that choice immediately. Publish the ordinary layout $X$. The second member privately claims one slot $b$ or none, possibly as a function of $X$. Keep the first booking and publish the new ordinary layout $Y$. Requests must be compatible. Everyone knows the protocol. Ordinary jobs really can move twice at no cost to the workers. Charge at least $|X\setminus O|+|Y\setminus X|$ moves. Keeping jobs in place on each intersection attains this charge.

The observer sees $(X,Y)$ and nothing more about the requests. Both layouts contain $m$ slots. Compare changes to the first claim with the second strategy fixed, or changes to the second strategy with the first claim fixed. Require total variation distance at most 1/2 for every comparison. Strategies must be feasible where used, in particular on all common observations. A strategy requesting an occupied slot automatically avoids the first claim. Earlier assignments cannot depend on the future strategy. Randomized strategies with independent private randomness are covered by mixing deterministic strategies.

## Two lower bounds

Fix a first claim on a home and a second strategy requesting one occupied slot of $X$, say the first in public order. For each of the other $m-1$ occupied slots, compare with a strategy requesting that slot by its rank in the same order. The event that it is still occupied in $Y$ is observable and impossible under the alternative. So each has retention probability at most 1/2. The targeted slot cannot stay. Consequently

$$
E|Y\setminus X|\ge (m+1)/2.
$$

Now change the first claim to any one of the other 15 slots, keeping the second strategy. That slot cannot occur in **either** layout under the changed claim. Its probability of appearing in the original union is therefore at most 1/2. Summing over the 15 choices gives

$$
m+(m+1)/2\le E|X\cup Y|\le15/2.
$$

This rules out five or more jobs. Moreover at most $(m-1)/2$ original homes remain occupied in expectation at the first delivery, by applying the same argument just to $X$ and the other homes. At least $(m+1)/2$ moves are needed in expectation at **each** delivery on this same input. A hard budget for four jobs must therefore allow at least five moves.

## A rule attaining both bounds

Start four jobs at four homes. Call the other twelve slots outside. All choices of subsets below are uniform among the indicated possibilities.

1. Toss a fair coin to move $s=2$ or $3$ jobs. Keep $4-s$ homes and take $s$ outside slots, excluding $a$ throughout. Publish $X$.
2. Receive $b$. If $s=2$ and $b$ is absent from $X$ (including no request), leave everything unchanged with probability $1/9$.
3. Otherwise move $r=5-s$ jobs. Keep $4-r$ slots of $X$ excluding $b$. Fill the rest from outside slots absent from $X$ and free of both claims. Publish $Y$.

The rule never reoccupies a vacated home. There are always enough outside slots. The only possible costs are two and five in total. Assign moved jobs in a fixed order, making the cost and destinations recoverable from the public layouts.

**Change the second strategy.** Conditional on $X$ with $s=3$, a change to $b$ costs at most $2/3$ in TV. A new claim can remove a retained slot with probability at most $2/3$ or a new outside slot with probability at most $2/7$. The two uniform laws restricted to common outcomes are proportional, so the larger excluded probability bounds TV.

For $s=2$, two claims in $X$ give TV $1/3$. With both claims off $X$, the common chance of pausing reduces the bound to $(8/9)(3/8)=1/3$. For one in $X$ and one off it, common outcomes require moving three jobs, avoiding the inside claim and avoiding the outside claim if relevant. Under the off-$X$ request their mass is $(8/9)(3/4)=2/3$. Under the inside request it is at least $1-3/9=2/3$. Uniformity on the common support gives overlap at least $2/3$. Averaging the two coin outcomes bounds TV by 1/2 even for strategies chosen as functions of $X$.

Without the pause this fails. Let $a$ be outside. At $s=2$ compare two distinct outside requests absent from $X$ and different from $a$. At $s=3$ compare two different occupied slots. The observer sees which case occurred. The TV is $(3/8+2/3)/2=25/48$.

**Change the first claim.** The second request is identical on each common $X$. The pause probability then agrees as well. Conditional on $s$, the first layouts each have uniform probabilities under either input. For any common $X$, a rival outside claim could exclude some new destinations. Bound the surviving probability on each side by counting avoidance first in $X$, then in the next move. Here are lower bounds on overlap conditional on $s$.

| First claims | Lower bound |
| --- | --- |
| Two homes | $(s-1)/3$ |
| One home and no request | $s/4$ |
| Outside and no request | $A_s$ |
| One home and one outside | $\min(s/4,A_s)$ |
| Two outside | $B_s$ |

$$
A_s=\frac{12-s}{12}\left(1-\frac{5-s}{11-s}\right),\qquad
B_s=\frac{11-s}{11}\left(1-\frac{5-s}{10-s}\right).
$$

For example, against a rival outside claim, a home claimant's layout initially avoids the rival with probability $(12-s)/12$. Given a common first layout, at least $11-s$ outside slots are available after excluding the second request. At most $5-s$ are used. If the first claim is itself outside, both pool sizes decrease by one. Against a rival home, it suffices to avoid it at the first stage.

To see why the smaller surviving mass works, condition on each common $X$ and whether there is a pause. The nonconstant second layouts are uniform on each side. Their common support contributes the smaller of the two masses there, including the first-layout probabilities. The survival bounds apply uniformly over common $X$ and pausing can only increase survival. The first-layout probabilities are constant across common $X$ on each side. Thus the same lower bounds apply after summing, even when $b$ varies with $X$. Both $A_s$ and $B_s$ exceed 1/2 for $s=2,3$. Every row averages to at least 1/2 over the fair coin.

## Check and limits

[sequential.py](sequential.py) enumerates all 1,820 possible first layouts. At each shared move count it uses one common first layout up to permutations fixing both first claims and preserving the home set. It builds the actual second-layout masses, including the first-layout probabilities, and minimizes overlap over legal common requests or pairs of different requests as appropriate. In the table order above the five exact first-claim distances with the pause are $1/2,3/8,41/96,15/32,36/77$. The second-strategy maximum is 1/2 for a home, outside or absent first claim. The check also repeats the failed rule. [Replay instructions](README.md#replay).

The result depends on being allowed to move the same ordinary job twice. Suppose even one displaced job cannot move again and the second member can claim any occupied slot. After the first delivery there is a possible second request for that job's destination. Randomizing where it went cannot guarantee service for every request. A service facing that restriction must revisit the timing, the rights or the decision to assign ordinary jobs early.
