# Why does a longer message reveal less?

[R014 r1](README.md) · [Contract, policies and limits](sender.md) · [Exact check](sender.py)

We minimize the allocator's worst TV over two possible questions with the claims and first layout fixed. The seed belongs to the allocator's observation. Write $p_m(i)$ for the probability of message $m$ given question $i$ and a fixed shared seed. For queries $i,j$ the TV is the seed average of $\tfrac12\sum_m |p_m(i)-p_m(j)|$. We allow private coins, independent shared randomness and a finite message alphabet.

## How much must the message change the choice?

Assume the first layout $X$ is uniform avoiding the first claim. The second layout keeps exactly one position. Randomly relabel all 16 slots before running any proposed rule and undo the relabeling on the output. Include the random permutation in the shared seed. All layouts in this class cost at most five moves whatever the home labels, so the simulated rule can use its original home labels. The outside TV cannot increase beyond the old maximum by convexity. The allocator's worst TV becomes its old average over the 120 unordered query pairs. A randomized rule can be symmetrized this way because the sender's seed is independent of claims and $X$.

For four distinct claims compare $(a,b)$ with $(c,d)$ using the common question $q=a$. Request $b$ on no, $d$ on yes. On any shared $X$, $q$ is outside $X$. On the left $q$ is also outside the pool because it is claimed. On the right it belongs to the pool. Symmetry makes the retained position uniform among eligible ones, even conditional on the new pair in these comparisons. All left pairs are uniform. Right pairs avoiding $q$ have equal mass.

For a uniform pool of size $n=11$ and a uniform question in that pool, define the gain

$$
g=1-\frac{11}{2}\Pr(q\text{ is in the new pair}).
$$

Use the right-hand experiment with two real claims outside $X$. The pool is the complement of $X$ and these claims. Conditional on the pool, the roles of the five other slots are uniform and independent of the question. A uniform pair gives $g=0$. Avoiding $q$ gives $g=1$. The right mass per pair avoiding $q$ is $(1+2g/9)/55$, by dividing the avoidance probability by $\binom{10}{2}$.

Sum overlaps, the smaller of the two masses at each transcript. Multiply by 455 to cancel the first-layout probability.

| Second claims in $X$ | Common $X$ count | Shared continuations per $X$ | Charge at most | Contribution at most |
| --- | ---: | ---: | --- | ---: |
| Neither | 220 | $3\binom{9}{2}$ | Left mass $1/165$ | 144 |
| Only $b$ | 66 | $2\binom{10}{2}$ | Right mass $(1+2g/9)/165$ | $36+8g$ |
| Only $d$ | 66 | $2\binom{10}{2}$ | Left mass $1/165$ | 36 |
| Both | 12 | $\binom{11}{2}$ | Left mass $1/132$ | 5 |

For example, with only $b$ inside $X$, a common continuation keeps either of two positions and uses two of the ten slots outside $X$ and all four claims. The right rule keeps one of three positions. Consequently $221+8g\ge455/2$ is necessary, or **$g\ge13/16$**. Only this one class of comparisons is needed for the lower bounds.

## Price of a bit

For a fixed seed let $p_i$ be the chance of sending 1 on query $i$. Use a uniform threshold on $[0,1]$ to represent these probabilities as a mixture of membership bits for sets $T=\{i:p_i\ge u\}$. This preserves the average pairwise TV exactly since $|p_i-p_j|$ is the probability of separating $i,j$. Allowing the decoder to see the threshold can only help it avoid the query.

Let $B_n(t)$ be half the expected number of slots one can take from a fixed $t$-set when choosing two from a uniform $n$-pool. Write $B=B_{11}$.

$$
B_n(t)=\frac{\sum_j \min(2,j)\binom nj\binom{16-n}{t-j}}{2\binom{16}t}.
$$

With membership known, take as many slots as possible from the opposite group. For each pool, sum the hits over possible queries. The chosen pair on a yes contributes the number it takes from $T$, and the pair on a no contributes the number it takes from the complement. This gives maximum gain $G_t$ and exact mean TV $C_t$ for the bit,

$$
G_t=B(t)+B(16-t)-1,\qquad C_t=t(16-t)/120.
$$

For $0\le t\le8$ and by symmetry for all sizes,

$$
C_t\ge 7/24+(7/15)(G_t-13/16).
$$

The [finite check](sender.py) substitutes all nine sizes. Equality holds at 2 and 3, with gains $11/16$ and $99/112$. Average the inequality over thresholds and seeds. The required gain implies TV at least $7/24$. Choosing size 3 with probability $7/11$ and size 2 otherwise attains both equalities.

**Likelihood ratios.** For each seed the range $r=\max_i p_i-\min_i p_i$ bounds the gain because only that much threshold mass separates anything. If both bit outcomes have likelihood ratios at most $L$ in both directions, the range is at most $(L-1)/(L+1)$. Indeed $r$ cannot exceed $(L-1)$ times either $\min_i p_i$ or $1-\max_i p_i$. Thus $L\ge29/3$. With seven marked slots, sending the correct membership bit with probability $29/32$ and its opposite otherwise gives range $13/16$. For every pool size here, correct selection avoids the query and flipped selection hits two queries in each of two groups when summing over the pool. This yields gain $13/16$ and TV $(13/16)(21/40)=273/640$.

## Price with any number of messages

Split each column $p_m$ into layers of height $h$ supported on nested sets of queries. For instance, levels $0,u,v$ with $0<u<v$ give a layer of height $u$ on all positive entries and another of height $v-u$ on the largest entries. Let $t$ be the number of excluded queries in a layer. Its weight is $w=h(16-t)/16$, its message mass for a uniform query. These weights sum to one per seed.

Absolute differences add over nested layers. A layer contributes $h\,t(16-t)/240=w\,t/15$ to the average TV. Even if told which layer was used, the decoder has to take at least $2-\min(2,j)$ possible queries when the pool has $j$ excluded slots. Average this count over pools, multiply by $h$, then divide by two to obtain the layer's contribution to $1-g$. Thus gain is at most the weighted mean of $G_t$ below and cost equals the weighted mean of $C_t$.

$$
G_t=1-\frac{16}{16-t}(1-B(t)),\qquad C_t=t/15.
$$

Checking $0\le t\le15$ gives

$$
C_t\ge 67/360+(14/45)(G_t-13/16).
$$

Equality requires only sizes 2 and 3, with gains $9/14$ and $6/7$. Size 3 must have weight $19/24$. Reporting a uniform excluded set of the chosen size missing the query realizes these layers. So the minimum is $67/360$ provided the outside comparisons pass, as [checked below](#checking-the-layouts).

## A limit on every likelihood ratio

Suppose each message must be at most $L$ times as likely for any question as for any other at a fixed seed. A column with minimum entry $m$ has a constant layer of height $m$, with zero gain. All nonconstant layers together have height at most $(L-1)m$. To reach the target $g_*=13/16$, their weighted excess gain must cover the constant layers' deficit. Thus

$$
(L-1)\max_{1\le t\le15}(16-t)(G_t-g_*)\ge16g_*.
$$

Here we sum over columns and average over seeds. For finite $L$ each used column has positive minimum. The maximum is at $t=5$, giving $L\ge21779/2851$. Attain it by reporting a five-set with weight 2851 if it contains the query and 21779 otherwise, then preferring that set. Divide by the same sum of weights for every query. The nonconstant layers have total weight $13013/15864$. The [check](sender.py) verifies the outside distances and TV as well.

## Why seven messages?

At equality, almost every seed uses only columns whose layers exclude two or three queries. For each column subtract its probabilities from its maximum and call the differences deficits. Since the row sums equal one, every query has the same total deficit $D=\sum_m\max_i p_m(i)-1>0$. Divide the deficits by $D$. Each query now receives one unit across columns.

A nonzero column has two equal largest scaled deficits $A$ and at most one more $B\le A$. All others vanish. Its minimum probability is zero because a positive minimum would give a layer excluding no queries. Conversely for such a cover by deficits $d_m(i)$ use

$$
p_m(i)=\frac{A_m-d_m(i)}{\sum_j A_j-1}.
$$

The weight of size 3 is $13\sum_m B_m/[16(\sum_m A_m-1)]$. Prefer the two slots with largest deficits in the pool, breaking ties uniformly. This simultaneously minimizes hits for both layers of that message.

Five columns can cover at most 15 slots. With exactly six, each must cover a slot no other covers. Each $A$ is therefore one. Summing the deficits gives $12+\sum B_m=16$, forcing size-3 weight $13/20$. Even averaging such seeds cannot reach $19/24$.

Here are two covers. Randomly permute the slots for each use.

* With probability $40/91$ partition into four triples and two pairs, one column per group with unit deficits on its slots. The weight is $13/20$.
* Otherwise use four disjoint triples with unit deficits. Label the remaining four slots $u,v,w,z$. For each of the three pairs in $\{u,v,w\}$ give a column deficit $1/2$ on its pair and $1/3$ on $z$. This covers all four slots exactly and gives weight $65/72$.

The average weight is $19/24$. The seven-symbol rule has the same gain as the direct set report for every pool size, by the simultaneous choice above. Random relabeling then gives the same visible laws. The seven-symbol minimum concerns the number of possible messages per seed. It assumes fresh shared randomness is available.

## Checking the layouts

For each construction and size $n$, replace $B$ by $B_n$ in the gain calculation. For a question in the pool, the chance of hitting it is $2(1-g_n)/n$. Distribute that mass uniformly over pairs hitting the question and the rest uniformly over pairs missing it. For a question outside the pool all pairs are uniform. These symmetries follow from random marking or random relabeling. The keeper is drawn independently given the claims and $X$.

[The check](sender.py) counts each possible membership pattern of named slots in $X$ and in the new pair. It sums the smaller joint probability, including the first layout, times the count of compatible keepers and choices of unnamed slots. With a common question, changing the first claim can change the second request only when one first claim equals the question. Changing the second strategy keeps the first claim fixed. Five slot names and an absence symbol suffice up to permutation, including different questions. The check covers 239 common-question and 161 changed-question comparisons with repetitions under relabeling. For the visible-mark failure it instead sums the overlaps conditional on every marked set for each type of $X$.

As a cross-check I enumerated actual first and final layouts for 114 equality patterns of claims and questions. All six maxima for the membership bit, direct two-or-three-slot report and noisy bit agreed. A separate count with the mark visible gave TV $298/525$ for size 2 and $5581/9800$ for size 3 on the stated pair. These checks share the model and author.

## Allowing more jobs to stay

On the branch that keeps all jobs when possible, four distinct claims have overlap $225/455$. There are 220 unchanged layouts avoiding all four. In twelve more layouts both second claims belong to $X$. One common keeper and $\binom{11}{2}$ common pairs contribute $12\binom{11}{2}/(2\binom{12}{2})=5$ more units. With at most three distinct claims, unchanged layouts alone give overlap at least $\binom{13}{3}/560>1/2$.

The four-slot bit and four-set report branches have gains $88/91$ and $87/91$ at size 11. Their maximum outside distances are $(234-8g)/455$. Mixing each with the preceding branch in proportions 11 to 5 gives outside TV at most $16557/33124$ and $82807/165620$, respectively, by convexity. The allocator sees the branch, so its cost is exactly $11/16$ of the corresponding message cost.

**A weaker lower bound survives.** Let $\delta$ be the worst TV between allocator views for two questions at fixed claims. Even allowing any legal number of moves at each step within the five-move budget, simulate the message for $q=a$ on each real first claim $a$. The result is a rule using only the actual claims. For disjoint claims $(a,b),(c,d)$ the real comparison at common $q=a$ costs at most $1/2$. Replacing the second message law by the one for $q=c$ adds at most $\delta$ by the triangle inequality and postprocessing. This uses a first layout chosen before the question and a message that can be simulated independently of the second strategy. The [weighted obstruction](availability.md#enumeration) for rules using only claims requires

$$
(1/2-\delta)\,27313260\le13656579,\qquad
\delta\ge51/27313260.
$$

The large gap to the constructions remains open. This last estimate alone relies on the earlier integer certificate. The sharper bounds for keeping exactly one position do not.
