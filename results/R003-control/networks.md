# Which channels should carry the correction?

[Control frontier](frontier.md) · [Decision and replay](README.md) · [Noisy disclosure](signal.md)

## A graph of delegated effects

A simple graph has $n\ge1$ relay vertices and $M$ edges. Each edge represents a worker that can reach exactly its two endpoints. It must choose one primary before receiving any information. It can try the other once after a missing response. One relay can be unavailable for the entire epoch, including retries. All other replies due under the interface arrive intact before the deadline. The adversary can choose the unavailable relay. Fewer failures are also harmless to the proposed construction.

At most $b$ extra queries may be sent across all workers in any execution. A private common seed coordinates the primary choices and the rules for whether to retry. Once primaries are chosen the workers cannot coordinate, sense congestion, detect an outage separately or observe peers. There are no coins revealed before the outage choice in this note. With one signal see [the disclosure calculation](signal.md). The cost counts extra requests, including unanswered ones. The authority must be able to issue replies at the assumed speed.

**Pulse** means every reachable primary reports the current command, including ordinary service. Only a worker whose primary disappears needs to retry. **Silent** means the authority says nothing when no correction is issued. All workers then face the same local silence they would encounter on losing their own primary. Every retry rule enabled on silence can fire in the very same execution.

## Exact protection of a set

Write $E(U)$ for the edges with both endpoints in $U$. A deterministic plan protects $U$ if every worker can learn any transmitted target for every single outage in $U$. Extra protection outside $U$ is allowed.

| Interface | Necessary and sufficient |
| --- | --- |
| Silent | $\lvert E(U)\rvert\le b$ |
| Pulse | $\lvert E(W)\rvert\le b\lvert W\rvert$ for every $W\subseteq U$ |

**Necessity.** Each internal edge must retry when its primary fails. With ordinary silence these retries are simultaneous. With pulses the retries for a given primary can coincide. Each vertex of $W$ can therefore take at most $b$ internal edges as primary.

**Construction.** Give every edge crossing the boundary its endpoint outside $U$ as primary. Edges entirely outside $U$ can use either endpoint. For silence, authorize all internal edges to retry. For pulses, match each internal edge to one of $b$ slots at either endpoint and enable its retry. By [Hall's theorem](https://doi.org/10.1112/jlms/s1-10.37.26) such a matching exists. For any collection of internal edges with endpoint set $W$, its size is at most $|E(W)|$ and it has $b|W|$ slots available. This is the bounded-orientation problem studied in [work on directed degrees by Hakimi](https://www.sciencedirect.com/science/article/pii/0016003265903406). The [realizer](routes.py) uses augmenting paths. There is no matching at runtime.

For a zero-error guarantee, every possible outage must be protected on every positive-mass plan. A blind worker cannot implement two distinct interventions using one action. Conversely full protection and a trusted final writer suffice, taking ordinary service as the silent default. Thus the sharp retry thresholds on a **general** graph are

$$
 b_{\rm silent}=M,\qquad
 b_{\rm pulse}=\max_{\varnothing\ne W\subseteq V}\left\lceil |E(W)|/|W|\right\rceil .
$$

This also covers a graph with no workers. A global average can miss a dense part of the network. Consider a six-vertex clique plus a path of six more vertices attached at one end. The average gives $\lceil21/12\rceil=2$, while the clique alone forces three. Assign its edges cyclically with at most three per vertex and each new edge to its new endpoint.

## Partial protection

Let $\mathcal U$ be the family in the table. Weight its members to cover each vertex to total weight at least one, minimizing the sum $\tau$ of the weights. Then the optimal worst probability that at least one worker is blind is

$$v=1-1/\tau.$$

Normalize an optimal cover to get a distribution on implementable plans. Conversely if all outage vertices receive protection probability at least $r>0$, divide the plan masses by $r$ to get a cover. Singletons are always protectable. The dual assigns nonnegative weights to vertices totaling $\tau$, with every protectable set receiving at most one. Divide by $\tau$ for the common adverse lottery used in the [frontier argument](frontier.md#necessity). At $b=0$ the family consists of independent sets, so $\tau$ is the [fractional chromatic number](https://renyi.hu/~simonyi/teaching/fractchi.pdf). This is a finite design method, potentially exponential in $n$.

On a vertex-transitive graph a largest protectable set of size $k$ gives $v=1-k/n$. Take its uniform orbit for the upper bound. Uniform outage proves the lower bound. On a general graph that shortcut can fail. Take a triangle and an isolated vertex. An independent set can cover two of four vertices but the triangle alone forces $v\ge2/3$, attained by including the isolated vertex and one uniform triangle vertex.

* **Clique $K_n$.** For silence take the largest $k\le n$ with $\binom{k}{2}\le b$. For pulses take $k=\min(n,2b+1)$. The latter follows since the induced density on $s$ vertices is $(s-1)/2$.
* **Balanced complete bipartite graph $K_{h,h}$.** Maximize $i+j$ with $0\le i,j\le h$ integers. The tests are $ij\le b$ and $ij\le b(i+j)$, respectively. Density increases with either side. For $h=4$ the first three extra queries buy no improvement under silence. Under pulses two suffice for full protection.

**Why coordinate the workers?** With zero retries on $K_{h,h}$ a single fair coin can place all primaries on the same side, giving $v=1/2$. If primary choices are independent, let $a_u$ be the probability that vertex $u$ is unused. Then $\prod_u a_u=\prod_e p_e(1-p_e)\le 4^{-h^2}$ where $p_e$ is the chance of choosing the left endpoint. Some $a_u\le 2^{-h}$. Independent fair coins attain equality, giving $v=1-2^{-h}$. The comparison concerns **any** missed worker. Reducing the expected count of misses may favor a different design. A shared coin visible before failure selection can lose its advantage.

## Pay for ordinary replies too

Suppose exactly $s$ workers receive no ordinary primary replies by design. The other $M-s$ receive them when reachable. Backup queries only return positive commands. We ask for **zero error**. Every worker must retry on silence since its primary can fail. All $s$ silent workers retry during ordinary service. If relay $f$ fails, the pulse workers assigned to $f$ retry too.

Consequently $0\le s\le\min(b,M)$, and each relay has room for only $b-s$ pulse primaries. During a correction, at most $s$ silent primaries can fail along with those pulse primaries. Matching all but $s$ edges into the limited slots is sufficient. Add $s$ universal slots to the matching graph. Hall's condition becomes

$$
 |E(W)| \le (b-s)|W|+s \quad\text{for every }W\subseteq V.
$$

Necessity follows by counting internal edges. Sufficiency follows by taking the endpoint set of any collection as before. If fewer than $s$ universal slots were used, convert enough matched pulse workers to silent workers. The largest possible $s$ is the minimum of $b$, $M$ and, for all $|W|\ge 2$,

$$
 \left\lfloor\frac{b|W|-|E(W)|}{|W|-1}\right\rfloor .
$$

A negative minimum rules out the guarantee. [The hybrid solver](hybrid.py) returns a witness set for the cap and constructs an assignment. The dedicated pulse set and assignments are fixed before the outage. Every seed would have to meet the same test under a hard guarantee.

| Extra-query limit on $K_6$ | 2 | 3 | 4 | 5 | 10 | 14 | 15 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Fewest workers needing ordinary primary replies | impossible | 15 | 14 | 12 | 6 | 2 | 0 |

**Resource qualification.** In ordinary service each worker sends one primary request and either receives a reply or sends one retry. Counting requests sent plus replies received gives exactly $2M$ events in this hybrid construction, even with one outage. Pulses trade return traffic for a smaller peak retry requirement. They require a trustworthy current statement of ordinary authorization, which can be much more expensive than silence.

**Boundary.** A separate reliable outage indication could enable conditional retries under silence. Two simultaneous outages chosen at the endpoints of one worker defeat the two-route guarantee even with unlimited retries on those endpoints. A shared intermediary that learns the command and can reach every final writer changes the graph and may dominate these designs. Test those capabilities before buying redundancy.
