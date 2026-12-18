# How much does a visible layout disclose?

[R014 r1](README.md) · [Exact check](layouts.py) · [Workers seeing only their destinations](observers.md)

In the [16-slot library](README.md#does-the-rearrangement-reveal-a-choice), eight ordinary jobs start at distinct home slots. Two people may each claim one exact slot. Distinct claims take priority. All ordinary jobs must still run. With a public layout, here is the **least possible worst-case total variation distance** for one changed claim.

| Most jobs that can move | 0 or 1 | 2 | 3 | 4 | 5 | 6 through 8 |
| --- | --- | --- | --- | --- | --- | --- |
| Best worst TV | Infeasible | 1 | 5/6 | 2/3 | 629/1099 | 4/7 |

The difference between five and six moves is just $1/1099$. The larger change comes from the observation contract. At a TV cap of 1/2, even moving all eight is insufficient.

## Information and neighboring inputs

Fix $n$ slots, $m$ ordinary jobs at known homes $O$ and $k$ protected people, with $1\le k$ and $1\le m\le n-k$. A claim set $H$ has at most $k$ distinct slots. The public output is a final set $L$ of $m$ ordinary slots, disjoint from $H$. Its distance $r=|L\setminus O|$ costs that many moves. Keep every job in the intersection at home, then pair the remaining jobs and destinations in a fixed order. Even publishing those assignments adds nothing to the layout under that rule.

Use fresh private randomness. No timing, failed draws, internal transfers, personal identifiers, claim counts or other transcripts are visible. In particular a visible tag saying which moves were forced could reveal a claim with certainty. Compare any two inputs related by replacing, adding or deleting one claim. For laws $P,Q$, TV equals the largest absolute difference on an event, or one minus the overlap $\sum_l\min(P(l),Q(l))$.

It suffices to design for the $k$-sets. Privately fill smaller inputs to size $k$ by taking the earliest missing slots in a uniform random ordering. Use the same ordering to couple two neighbors. Their completions agree or differ by one replacement. For an addition the new item is already in the completion or displaces its last filler. For a replacement, start with the completion of their common part. Each added item outside that completion displaces the same last filler. Mixing the paired output laws cannot increase the maximum TV. This padding requires no extra booking or inference about the person who made no claim.

## Two lower bounds

For fixed $H$ of size $k$, the probabilities that each unclaimed slot is in $L$ sum to $m$. Each slot can be claimed by changing one request and is then absent with certainty. Some comparison therefore has TV at least $m/(n-k)$. Without a move limit, uniform sampling from the unclaimed slots attains that value. Two neighbors give identical probabilities to all layouts avoiding both and assign total probability $m/(n-k)$ to layouts excluded on the other side.

If $m>k$ and at most $b$ jobs move, let all claims be homes. At least $m-b$ home slots are still occupied among the $m-k$ unclaimed homes. The same argument gives a second lower bound $(m-b)/(m-k)$. At least $\min(k,m)$ moves must be available since that many jobs could be displaced.

**A simple rule.** Move exactly $b$ jobs, including all displaced ones, choosing the extra movers uniformly. Choose their destinations uniformly among the unclaimed slots outside $O$. This needs $b\le m$ and $b\le n-m-k$. In an input with $u$ claimed homes, an unclaimed home is used with probability $(m-b)/(m-u)$ if any remain. An unclaimed outside slot is used with probability $b/(n-m-k+u)$. The law is uniform on its support. Two neighboring laws restricted to their common support are proportional, so TV is the larger of the two excluded probabilities. This proves the eight-job entries through four moves.

At TV at most 1/2 and $(n,k)=(16,2)$ the first bound gives $m\le7$. For $m>2$ the second gives $m\le2b-2$. With fewer than two moves use the feasibility test. The simple rule realizes $(m,b)=(1,1),(2,2),(4,3),(6,4)$. Zero jobs need no moves. The construction below reaches seven at five moves, proving the [admission table](README.md#does-the-rearrangement-reveal-a-choice).

## When can the first bound be attained?

Look for a probability distribution on ordinary layouts within the move budget, before conditioning on claims. Require that every fixed set of $j$ slots is avoided with probability

$$
\binom{n-m}{j}/\binom{n}{j},\qquad 0\le j\le k+1.
$$

This is a weighted design on the vacant slots. It need only match the specified probabilities of a completely uniform layout. Condition it on avoiding the claims. Two neighboring full claim sets have union size $k+1$, so the common probability after conditioning is $(n-m-k)/(n-k)$. This attains the first bound. Sample directly from the conditional law or ensure that retries inside the allocator remain private.

**Necessity.** Suppose a rule attains that bound. The averaging argument now forces every unclaimed slot to have exactly the mean occupancy under each full input. In each neighboring comparison the two masses excluded on the other side each already equal the TV limit. The laws must therefore coincide on every common output, down to individual probabilities. For a fixed layout, all $k$-sets avoiding it are connected by replacements. Its probability is thus a common weight wherever allowed. The weights on layouts avoiding any given $k$-set sum to one. Normalizing the weights gives a distribution with constant avoidance probability on $k$-sets and, by the overlap equality, on $(k+1)$-sets. For smaller sizes sum over all containing $k$-sets. Double counting then gives exactly the displayed probabilities. The case $n-m=k$ has zero avoidance probability at $k+1$ automatically.

For a concrete design choose $r$ in proportion to the weights below. Conditional on $r$, choose the $m-r$ occupied homes and $r$ outside slots independently and uniformly. These are **prior** weights. They are updated after claims.

| Jobs | Nonzero weights by number of moves | Avoid a specified pair | Avoid a specified triple |
| --- | --- | --- | --- |
| 7 | $w_0=1,\ w_3=210,\ w_5=189$ | 3/10 | 3/20 |
| 8 | $w_2=2,\ w_4=11,\ w_6=2$ | 7/30 | 1/10 |

For $u$ claimed homes among $j$ claims multiply each weight by

$$
\frac{\binom{m-u}{m-r}\binom{n-m-j+u}{r}}{\binom{m}{m-r}\binom{n-m}{r}}.
$$

Dividing the sum by the original weight sum gives the avoidance probability. Normalizing the updated weights gives the conditional move law, followed by uniform choices among the remaining slots in each class. For example, with seven jobs and two home claims the move counts 3 and 5 have probabilities 1/4 and 3/4. The design check tests every split of up to three claims.

## Why five moves miss by exactly one part in 1,099

Keep eight jobs and two claims. Average any rule over permutations within homes and within outside slots, undoing the permutation on output. This preserves legality and cannot raise the worst TV. We can work with probabilities $p_u(r)$ of moving $r$ jobs when $u$ of the two claims are homes. Conditional on this count the layout is uniform on the allowed sets. The following **conditional** weights attain the five-move optimum. Divide each row by its sum.

| $u$ | 2 moves | 3 moves | 5 moves | Sum |
| ---: | ---: | ---: | ---: | ---: |
| 0 | 355 | 5,540 | 1,798 | 7,693 |
| 1 | 142 | 4,155 | 4,495 | 8,792 |
| 2 | 5 | 1,662 | 6,026 | 7,693 |

Here is a short certificate that no randomized policy can improve on the table. Let $s$ be the smallest pairwise overlap among neighboring inputs. For a replacement increasing $u$ to $u+1$, the common mass at distance $r$ is

$$
\min\left(p_u(r)\frac{r-u}{8-u},\quad
p_{u+1}(r)\frac{7+u-r}{7+u}\right).
$$

The first factor excludes the newly claimed home and the second excludes the previously claimed outside slot. Use $r\ge u+1$. For a replacement of one claimed home by another at $u=2$, the common mass is $p_2(r)(r-2)/6$.

Take 82 copies of the first comparison ($u=0$), 30 of the next ($u=1$) and 45 of the last. Bound 82 times the first minimum by $\alpha_r$ times its left argument and $82-\alpha_r$ times its right, added together. Split the 30 copies similarly using $\beta_r$.

| $r$ | 1 | 2 | 3 | 4 | 5 |
| --- | ---: | ---: | ---: | ---: | ---: |
| $\alpha_r$ | 40 | 30 | 20 | 15 | 12 |
| $\beta_r$ | 0 | 0 | 6 | 16 | 30 |

After collecting coefficients, those on $p_0(r)$, $p_1(r)$ and $p_2(r)$ are at most $15/2$, $260/7$ and $45/2$ respectively. For instance the middle coefficient is $((82-\alpha_r)(7-r)+\beta_r(r-1))/7$. The missing $r=0$ term contributes zero. Each row sums to one. Hence

$$
157s\le 15/2+260/7+45/2=470/7.
$$

Some distance is at least $1-470/1099=629/1099$. The finite check verifies attainment including comparisons unused in the certificate.

## Checking the arithmetic

[layouts.py](layouts.py) verifies the coefficient bounds and the weighted designs. It then builds the probability of each individual public layout, compares neighbors with integer masses on a common scale and includes all padded singletons and the empty input. Each of the five eight-job runs considers 12,870 layouts. The seven-job run considers 11,440. Four smaller runs check the remaining positive admission entries. The five-move weights came from a rational linear programming search. The replay needs only the supplied strategy and inequality certificate. [Commands and scope](README.md#replay).

For background see [Godsil on designs, Chapter 10](https://www.math.uwaterloo.ca/~cgodsil/pdfs/bigGeom.pdf#page=103) and [Wang and Ding on subset privacy](https://arxiv.org/abs/2107.02013). Here the set of slots left free of ordinary jobs must contain all claims, with a hard movement budget and a worst-case comparison between neighboring inputs. The observer sees one output. See the [separate two-proposal analysis](retries.md) for what changes on a retry.
