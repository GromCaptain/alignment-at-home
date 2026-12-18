# Does the choice of question itself need protection?

[R014 r1](README.md) · [Observation contract](signals.md#what-is-protected) · [Exact check](question.py)

With five jobs in 16 slots and no move limit, the least possible worst TV is **83/168** when the occupancy question is common to the two histories. It is **622/1225** when the second member's choice of question can also differ. They lie on opposite sides of 1/2. Neither result requires the observer to see the question, its answer or either request.

Throughout, one allocator must work for every queried slot. It does not learn which slot the member inspects. A slot in the first ordinary layout $X$ is a hit. Let $Y$ be the final ordinary layout and $r=|Y\setminus X|$.

## What second requests can reveal

Fix a real first claim $a$. Average over $X$ and a uniformly random real second claim among the 15 remaining slots. Let $P$ and $Q$ be the mean $r$ given a hit and a miss respectively. For each realized $X$, five slots are hits and ten are misses. No symmetry of the allocator is assumed.

Compare distinct second requests uniformly within each indicated type, conditional on $X$. The following lower bounds on mean TV after observing $X$ follow from impossible events under the alternative.

| Pair | Event under the first request | Lower bound |
| --- | --- | --- |
| Both hit | The rival hit is still occupied | $H=(5-P)/4$ |
| Miss versus hit | The rival hit is still occupied | $M=1-Q/5$ |
| Both miss | The rival outside slot is now occupied | $L=Q/9$ |

For example, after a hit $5-r$ of the other four original positions survive. A uniform rival among them is still occupied with probability $(5-r)/4$. After a miss there are nine other candidates for the $r$ new positions. The marginal law of $X$ is identical across changes of second strategy. As $X$ is visible, the full TV is the average of the conditional distances. The following comparisons generate exactly these uniform conditional pairs by randomizing over **fixed** strategies before $X$ appears. Their average lower bounds the worst fixed comparison.

## Why five moves fail

Select three distinct slots uniformly from the 15 in order. Both strategies ask about the first. On a hit compare the first and second slots. On a miss compare the second and third. The probabilities of both hits, mixed and both misses are $(46,155,72)/273$. For instance on a hit of the first slot, four of the remaining 14 are hits. On a miss there are five hits among 14 and we sample two without replacement. Thus the worst distance $\delta$ satisfies, with $U=P+2Q$,

$$
\delta\ge(46H+155M+72L)/273=(425-23U)/546.
$$

Now let $a$ be a home. If the cap holds, at most two of the other four homes remain occupied in expectation in $X$. Compare each with a first claim on that home, fixing the second strategy to no request. The first layout cannot anticipate the second request. At least three moves are required on average before that request. A five-move budget leaves at most two in expectation, so $U/3\le2$. The displayed lower bound would give at least $41/78>1/2$. This contradicts the cap. A [six-move construction](signals.md#how-to-read-the-constructions) suffices.

## Sharp bounds with no move limit

**Common question.** Keep a fixed real second request $b$. Each of the 14 other potential first claims besides $a,b$ is absent from both layouts if claimed. Under $a$ the sum of their appearance probabilities is the expected size of $X\cup Y$ excluding $b$. Averaging over $b$ gives

$$
14\delta\ge5+U/3-5/15,\qquad \delta\ge 1/3+U/42.
$$

This increasing bound meets the decreasing bound above at $U=27/4$, giving $83/168$.

**Private choice of question.** With no move limit we can average over all permutations of the 16 slots and undo the permutation on output. This preserves legality and cannot increase worst TV, by convexity and closure of the strategy space under relabeling. The initial homes impose no constraint in this calculation. A symmetric allocator chooses $X$ uniformly after $a$. At either hit status the newly occupied slots are uniform conditional on their number. Write $x=P/10$ and $y=Q/9$.

Give each of the two second strategies a pair of slots, drawing all four slots without replacement from the 15. Each asks about the first of its pair, taking it on a hit and taking the other otherwise. Both miss with probability $\binom{10}{4}/\binom{15}{4}=14/91$, and each strategy misses with probability $3/7$. Hence

$$
\delta\ge (27H+50M+14L)/91=(335-270x-304y)/364.
$$

For a change of **first** claim, choose two more candidate slots distinct from both first claims. Use one fixed second strategy in the two histories. With probability $1/3$ the rival first claim is already occupied in $X$. Otherwise the 14 slots excluding both first claims contain five hits and nine misses. The rival slot itself is one more miss. If the second request is a hit, the rival slot is subsequently used with probability $x$. If it is a miss, the probability is $y$. The strategy can prefer a hit by taking the queried slot on a hit and the other candidate on a miss. Or reverse that preference. The two conditional hit probabilities are $1-(9\cdot8)/(14\cdot13)=55/91$ and $(5\cdot4)/(14\cdot13)=10/91$.

The event of seeing the rival first claim in either layout is impossible in the rival history. As $270/574$ lies between those two hit probabilities, a convex combination gives

$$
\delta\ge(1+2t)/3,\qquad t=(270x+304y)/574.
$$

Combining with $(335-574t)/364$ gives $t=641/2450$ at the intersection and the bound $622/1225$.

## Attainment

Use $t=27/112$ in the common case and $641/2450$ in the private case. Choose $X$ uniformly from the slots remaining after the first claim. Move either two or three jobs so that the mean is $10t$ on a hit and $9t$ otherwise, including no second claim. The probability of three is the mean minus two. Keep a uniform subset of the required size in $X$ and fill the other positions uniformly outside $X$, always excluding both claims.

For a first-claim comparison, couple uniform first layouts to agree with probability at least $2/3$. Conditional on agreement, the same response is made. Couple the same move count and survivors. Uniform new sets can agree unless they touch a rival excluded slot, with probability of disagreement at most $t$ after averaging over the count. This follows by matching equal sets on the common support, using at least ten choices on a hit and nine on a miss. The bound also covers an absent first or second claim. Total disagreement is at most $(1+2t)/3$.

For a second-strategy comparison, fix $X$. Distances for two distinct hits, a mixed pair and two distinct misses are bounded above by $H,M,L$ respectively, with $P=10t,Q=9t$. Treat no request as a miss. For a mixed pair, let $p_r,q_r$ be the hit and miss move probabilities. At each $r$ the overlap is at least

$$
\min\{p_r(1-r/10),q_r r/5\}=q_r r/5.
$$

The equality follows by substitution at $r=2,3$ for both values of $t$. The first factor avoids the rival new slot, the second drops the rival old slot. The laws are uniform on the shared support at fixed $r$. The same-status cases follow directly from the counts of available slots. Identical responses give zero distance.

For clarity, [question.py](question.py) checks the finite maximization over all response pairs. Relabel the two inspected slots as 0 and either 0 or 1. Enumerate four responses, allowing absence and introducing new labels in order of first use. This leaves 151 patterns for equal questions and 372 for distinct ones. An inspection of the first member's claimed slot gives a constant response, already covered. For each pattern enumerate the hit indicators on its $k$ distinct named slots. A given vector with $j$ hits has probability $\binom{n-k}{5-j}/\binom n5$ for $n=15$ or 16. The program counts common final layouts at each move count and sums the exact distances. Maximum TV is $83/168$ for common questions and $622/1225$ allowing different questions. [Replay instructions](README.md#replay).

The calculation assumes that the answer is computed solely from $X$. A question about the first booking can change the second person's response even on identical $X$. See the [separate bookability calculation](availability.md).
