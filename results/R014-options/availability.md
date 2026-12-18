# What if the member asks whether a room can be booked?

[R014 r1](README.md) · [Comparison of the questions](signals.md) · [Integer check](availability.py)

The second member can ask “Can I book slot $q$?” before making a request. Every ordinary job can be moved. The truthful answer in this model is **yes unless the first member has claimed that slot**. The second member may learn the first choice with certainty from a single answer. We ask about a different observer, who sees only the ordinary assignments.

Use the [binding-booking contract](signals.md#what-is-protected). The allocator receives the actual claims in order. It does not get the question, answer or strategy. Its one rule must work for every queried slot. We can keep the question fixed across each compared pair of histories. At TV at most 1/2, **two jobs fit with five moves and three fit with six** if the strategy has to be feasible on the compared histories. Requiring a strategy that works for every hidden first booking gives a different result.

## Why all disjoint pairs matter

Compare first claims $a$ and $c$ with $a,b,c,d$ all distinct. Use the same second strategy in both histories. Ask about $a$, request $b$ on no, and $d$ on yes. These requests are feasible in their respective histories. The observer sees the output laws for $(a,b)$ and $(c,d)$ even though only the first member's input changed. Hence these two laws must be close for **every** ordered quadruple of distinct slots. This step uses the timing and information assumptions. It would fail if the allocator could tailor the first layout to the question.

For $m$ jobs fix $a,b$ and choose $c,d$ uniformly from the other 14 slots without replacement. Seeing either rival slot in $Y$ is impossible under the rival history. Under the original history the mean probability is

$$
1-\binom{14-m}{2}/\binom{14}{2}.
$$

At four jobs this is $46/91>1/2$ and the bound increases with $m$.

## A simple upper bound on the cost

For two or three jobs, choose $X$ uniformly avoiding the first claim. If the second claim is absent from $X$, leave everything in place. Otherwise move every job to a uniform set outside $X$ avoiding the first claim. Both bookings are honored with at most $2m$ moves.

With three jobs and four distinct claims, the two laws overlap on $X=Y$ avoiding all four slots, contributing $\binom{12}{3}/\binom{15}{3}=220/455$. They also overlap when $X$ contains both $b,d$ but neither $a,c$. There are twelve choices for the remaining slot. On each, the new positions avoid the rival first claim with probability $9/12$. This adds $9/455$, giving TV $226/455<1/2$. When at most three distinct slots are claimed, unchanged layouts alone give overlap at least $\binom{13}{3}/\binom{16}{3}>1/2$, including absent claims. The [check](availability.py) also gives $496/1365$ as the worst TV at two jobs. These upper bounds even allow comparing arbitrary changes to both bookings.

## Why three jobs require the sixth move

Here is a finite inequality certificate. It allows arbitrary correlations between the two layouts. The margin is small, so all arithmetic is integral.

Give each ordered distinct quadruple $(a,b,c,d)$ a weight $W$, symmetric under reversing the comparison to $(c,d,a,b)$. If the cap holds, the sum of weighted overlaps is at least half the sum of the weights. We bound it from above by counting how much a single observed transcript can contribute.

For a fixed $X$ split $2W$ between the two orientations with nonnegative shares $L$ and $2W-L$. For masses $p$ on the actual side and $p'$ on the rival side,

$$
2W\min(p,p')\le Lp+(2W-L)p'.
$$

Only count terms where the transcript is legal for the rival too. In particular $c$ must be absent from $X$ and both $c,d$ absent from $Y$. Summing once per unordered pair bounds the original ordered sum by the sum of actual-side charges $Lp$ over ordered quadruples.

### Weights

Encode each slot by h for a home or f for any other slot. Take the alphabetically earlier string of the types of $abcd$ and $cdab$, with f before h. The last two columns give $L$ for the earlier orientation. For the reverse use $2W-L$. Equal strings have equal shares. If exactly one of $b,d$ belongs to $X$, give the entire $2W$ to the side whose second request is **absent** from $X$.

| Types | $W$ | Neither in $X$ | Both in $X$ |
| --- | ---: | ---: | ---: |
| ffff | 613 | 613 | 613 |
| fffh | 611 | 668 | 826 |
| ffhf | 616 | 564 | 612 |
| ffhh | 624 | 604 | 826 |
| fhfh | 604 | 604 | 604 |
| fhhf | 588 | 1032 | 396 |
| fhhh | 644 | 1288 | 1242 |
| hfhf | 1087 | 1087 | 1087 |
| hfhh | 1339 | 564 | 564 |

### Enumeration

Fix $a,X$. For each of the 15 second requests $b\ne a$, try every three-set $Y$ avoiding $a,b$ with $|X\setminus O|+|Y\setminus X|\le5$. Sum the actual-side shares over the legal rival choices $c,d$ above. Take the maximum over $Y$ **separately for each** $b$, then sum over $b$. The same $X$ must serve all these requests because the first layout is drawn before the second claim is known. Finally maximize over $X$ for that $a$. Taking maxima bounds any randomization. The home set $O$ has three elements.

| First claim | Zero homes in $X$ | One | Two | Three |
| --- | ---: | ---: | ---: | ---: |
| Home | 904380 | 904362 | 904240 | Impossible |
| Other | 841803 | 841802 | 838614 | 841776 |

There are three possible first home claims and thirteen others. The upper bound and the required minimum contradict each other.

$$
3(904380)+13(841803)=13656579 < 13656630 = \tfrac12\sum W.
$$

The gap is 51. The weights came from a linear search for an inequality separating the two sides. No solver is required to verify it. [availability.py](availability.py) checks all ordered quadruples and both orientations, then enumerates final layouts up to relabeling of the inputs within home and outside groups. An additional count by the numbers of retained and newly used homes gave the same seven maxima. [Replay instructions](README.md#replay).

## Which other bookings must the strategy handle?

Suppose the second member must be able to carry out their strategy for **every** hidden first booking, with no side information. On a yes answer, only a request for the queried slot or no request is guaranteed compatible. On a no answer, the first booking is known, so every other slot is available. Restricting the strategies in this way reduces the comparisons the allocator has to protect.

**Exactly four jobs fit with five moves or more.** To see why five fail, fix a history with a real first claim $c$ and no second claim. Compare with any two distinct claims $a,b$ outside $c$. Ask about $a$, request $b$ on no, and request nothing on yes. This works for every possible first booking. The law for $(c,\text{none})$ is the same across all these comparisons since the allocator cannot observe the query. A uniform pair $a,b$ intersects a five-job $Y$ with probability $1-\binom{10}{2}/\binom{15}{2}=4/7$. Seeing such an intersection is impossible under $(a,b)$.

For four jobs draw $X$ uniformly avoiding the first claim. Only if the second request hits $X$, move the job there to a free compatible slot. The total cost is at most five. The two compared histories now involve at most **three** distinct claimed slots altogether. For a change of second strategy the first claim is common. For a change of first claim, either the second response is common or one of the first claims is the queried slot, which is the only possible nonempty yes response. With an absent first claim on either side there are at most two distinct claimed slots.

Count shared unchanged layouts avoiding all these claims. With real first claims their overlap is at least $\binom{13}{4}/\binom{15}{4}=11/21$. With an absent first claim the lower bound is $\binom{14}{4}/\binom{16}{4}=11/20$. Both exceed 1/2.

**Two questions restore the disjoint comparison even with no side information.** Ask about $a$ and $d$. If $a$ is taken request $b$. Otherwise request $d$ if available and nothing if it is taken. This strategy is feasible against every first booking and realizes the original comparison $(a,b)$ versus $(c,d)$. The two questions can be specified in advance. Likewise one question suffices if the second person already knows that $d$ is free and the service must protect every such choice of $d$ without being told which one it is. The earlier upper construction covers arbitrary compatible pairs, so the two- and three-job limits are exact again.

No conclusion follows about what the library should conceal. The right to verify alternatives and the information the member already has are part of the service specification.
