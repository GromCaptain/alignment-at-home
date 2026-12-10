# Exact cumulative exposure with joint prerequisites

[Joint model](README.md) · [Solver and certificate checker](cover.py) · [Backward threshold search](backward.py)

Suppose a final effect needs two independently delegated permissions. One may be abundant on some histories and the other abundant on others. Adding separate worst cases can miss that the two can **never meet**. Here we retain their joint possibilities using ordinary weighted Petri net rules. A variant of Karp–Miller coverability gives the exact maximum score over all finite prefixes, including a proof when no finite bound exists.

The output can be checked without trusting the exploration algorithm. For the upper bound check a finite family of boxes closed under transitions. For the lower bound replay a formula for arbitrarily large **finite** runs. This matters because there need not be a single run that keeps scoring forever.

## Contract

The state is a fixed-length vector of nonnegative integer counts. Each rule has two such vectors c and g. It requires the state to dominate c coordinatewise, then atomically subtracts c and adds g. A firing can consume several prerequisites, produce several children, or both. Count each physical effect at its final boundary. Reserve one coordinate for cumulative score. The code checks that no rule decreases this coordinate. The answer includes its initial value, usually zero. For counting only after registration use the phase encoding in the parent report.

Take any enabled rule at each step and allow stopping at any finite prefix. In particular leaving tokens unused is allowed. Extra tokens cannot invalidate a step. An absence test, priority, expiry, negative dependency or reset needs a separate argument. Distinguish stale from current permissions in the state if identity affects what can happen. Ordinary counts can enable spurious combinations if two particular messages must match. A safe overapproximation may give a useful upper bound while losing attainability on the real system.

## What survives the search

Write $\omega$ for an unbounded coordinate. A box b contains all **finite** nonnegative vectors at most b. The downward cover consists of all finite vectors dominated by some reachable state. The solver represents it exactly as a finite union of boxes. This answers whether a joint demand can be met or exceeded. Exact state reachability requires more information. For example, an initially empty score incremented only in twos covers one without ever equaling it.

**Upper certificate.** One box covers the initial state. For every box b and every rule with $c\le b$, compute

$$b'=b-c+g,$$

keeping $\omega$ unchanged. Require that some listed box dominate $b'$. This single comparison covers the successors of all enabled finite states inside b by monotonicity. By induction the union contains the entire downward cover.

**Lower certificate.** For each box and every integer $n\ge1$, give a run reaching at least its finite entries and at least n on **all** its unbounded coordinates simultaneously. Every finite demand in that box is now covered by choosing n large enough. Together the certificates imply equality. The largest score entry among boxes is therefore the exact answer. A finite maximum is attained, and an unbounded score entry refutes every finite cap. This conclusion needs no scheduling fairness.

## How to check infinitely many witnesses

For each box the certificate is a list of blocks. A block names a nonempty finite word of rule indices and two nonnegative integers a,b. Execute the word $an+b$ times, always at least once. The same n is used throughout. An empty list means the initial state.

For one execution of a word compute its signed net change $\Delta$. Compute the least required starting count h separately in each coordinate by scanning the word. Start h at zero and, at each rule, maximize it against that rule's consumption minus the signed change **before** the rule. This checks availability even when a firing returns the token that enabled it. For r repetitions the exact required start is

$$h+(r-1)\max(0,-\Delta),$$

since the worst starting deficit occurs on the first or last copy. The total change is $r\Delta$.

Starting from the initial vector, the count at each block boundary is affine in n. So is every requirement above. One affine function dominates another for all integers $n\ge1$ exactly when both its value at one and its slope are at least the other's. Check those two inequalities before each block and at the final box target. This checks every instantiation with integer arithmetic, independently of the tree and its accelerations. Looking only at large slopes can miss a missing seed. Trying a few small n can miss eventual exhaustion.

## Why the solver always produces this form

The code uses a conservative acceleration rule to keep the witness proof simple. Begin with the initial state as a box. Expand each enabled rule as in the upper check. For a raw successor y, look on its ancestor path, including the parent, for a strictly smaller x with the **same positions marked** $\omega$. Use the nearest such x if any. Promote to $\omega$ exactly the finite coordinates that increased from x to y. Otherwise use y unchanged.

Keep the maximal boxes found so far. Skip a new box already dominated by one retained. Remove boxes dominated by a new one and skip expanding removed boxes. Keep the ancestry records for constructing witnesses even after removal. Replacing a box only enlarges the represented union. At termination every surviving box was expanded. Each raw successor used in its expansion is still covered by one surviving box, since promotions and replacements only increase coordinates. This gives the upper certificate.

**Termination.** An infinite finitely branching search tree would have an infinite path (repeatedly pick a child with infinitely many descendants). Along that path the set of unbounded coordinates only grows, so eventually it stays fixed. The remaining finite coordinates have an infinite nondecreasing subsequence jointly. For one coordinate take either an infinitely repeated value or a strictly increasing subsequence, and thin successively for the finitely many coordinates. This is the needed form of Dickson's lemma. Pick an earlier and a later comparable box from this tail. Equality would have been skipped, even if the earlier box was replaced by a larger one. Strict increase would have triggered another promotion at the later step, since all coordinates marked $\omega$ were unchanged there. Both are impossible.

**Constructive attainability.** Induct on the stored path. The root needs no firings. Suppose a box is requested at parameter n.

* For an ordinary step ask the parent for parameter $n+\max_i c_i$ and append one firing. This covers consumption from existing unbounded coordinates and leaves at least n there. Finite coordinates meet the raw successor bound.
* For a promotion from x, take the word from x to the raw successor, including that final step. There were no intervening promotions because the unbounded positions agree. On the other coordinates the word is therefore a real sequence of subtractions and additions starting from x's finite entries. It ends no lower on any of them and increases every newly promoted one by at least one. Repeat this word n times. To keep the already unbounded coordinates available, request x at parameter $(1+L)n$, where L sums the maximum component of each consumption vector along the word. Even ignoring production there, all n repetitions can fire and leave at least n. All finite entries that stay finite meet their bounds as well.

The larger parent parameters are affine with nonnegative coefficients. Substituting them into the earlier blocks preserves the same form. This explains why the search can restrict acceleration to unchanged unbounded positions and still return certificates covering every demand. Witnesses may substantially overproduce.

### A consequence for counting individual steps

For a **fixed** net let $M(t)$ be the maximum score through t individual firings. Either $M(t)$ is eventually constant or it grows as $\Theta(t)$. In the finite case the optimum has a finite witness. Otherwise an unbounded box has a family of length $An+B$ reaching score at least n. Sum the word lengths times their repetition counts to get A and B. Necessarily $A>0$, since each firing has a bounded score increment. Taking $n=\lfloor(t-B)/A\rfloor$ for sufficiently large t gives the linear lower bound and the same increment limit gives a linear upper bound. The constants can be very large. This says nothing about elapsed time, parallel rounds, throughput on one uninterrupted run or expected score.

## Examples that distinguish the assumptions

**Two modes.** One token can become a left or a right producer. Left can repeatedly emit x while retaining its mode, right can similarly emit y. The only scoring rule consumes x and y together. The three maximal boxes are the initial state, left with unlimited x and right with unlimited y. The exact score is zero. Taking coordinatewise maxima first would suggest unlimited joint action. Change just the left choice to produce both modes and the score becomes unbounded. If a delegation protocol relies on exclusivity, check that a retry cannot reintroduce the other mode.

**Four coupons.** Start with four coupons and zero work or score. One rule produces one work unit freely. Another consumes two units and a coupon to add one score. The exact boxes, in work/coupon/score order, are $(\omega,4-j,j)$ for j from zero to four. Unlimited work is harmless for this score while coupons are conserved. The maximum is four.

**No repeatable positive cycle.** Start with one maker. It can repeatedly add one unit of stock. It may irreversibly switch to a spender, which consumes one stock unit per score. There is no reachable word that both earns positive score and ends at least at its starting state. Every scoring word either loses the maker or spends stock it cannot replenish. Indeed every individual execution, even infinite, has bounded score. But there is no bound uniform across executions. Produce $2n+1$ units, switch once and spend n. This reaches at least n stock and n score together.

The gap extends to arbitrarily many phases. With d phases, first make stock, then convert it one-for-one through distinct stocks in successive phases, finally consume the last stock for score. Advance the unique phase token irreversibly. Achieving n score requires at least n local operations **in each phase**. In the block language above any word with increasing repetition count cannot contain an irreversible switch. Such a word can contribute operations in only one phase. Thus at least d growing blocks are necessary for an unbounded-score family. Searching only for a single pump or imposing a fixed limit on the number of growing blocks can miss unbounded exposure.

## Replay and evidence

Run **python -I cover.py --test** in this directory with the Python 3.10+ standard library. The synthetic inputs and checks are in [cover.py](cover.py). Author checks on CPython 3.12.2 gave the following results.

* Direct state enumeration agreed on the maximum and every maximal box in **12,250** bounded cases. Use three places including score, all initial vectors of total at most two and every unordered pair with replacement of rules with input total at most two, output total no higher and nondecreasing score. Total nonincrease makes that state search finite. This check by itself does not test acceleration to infinity.
* The two-mode example switched from zero to unbounded and the coupon example gave five boxes. For 2, 3 and 8 irreversible phases, each returned score witness used as many growing blocks as phases. Literal execution at n equal to 1, 2 and 5 met every box demand. The affine checker also accepted the general families.
* Corruptions included an incorrect unbounded label, removing the last coupon box while retaining true lower witnesses for the others, freezing the first growing block at its n=1 repeat count and claiming growth from an unseeded loop. All were rejected.

The API is `solve(initial, rules, score)` and `verify(result, initial, rules, score)`. Use a list or tuple of rules and reusable sequences of counts. A negative control rejects a one-shot rule iterator that validation could otherwise exhaust before search. With no flags the command reads one JSON object with the three input fields on standard input and prints a verified result. Include the result under the additional key `result` to check it separately. The two-phase example is

```json
{"initial":[1,0,0,0],"rules":[[[1,0,0,0],[0,1,0,0]],[[1,0,0,0],[1,0,1,0]],[[0,1,1,0],[0,1,0,1]]],"score":3}
```

In the output, `null` denotes $\omega$ in a box and an unbounded maximum in `value`. Each entry of `families` certifies the box at the same index with blocks [word, a, b], using zero-based rule numbers. For example the last box in this run is [0,1,null,null] and its blocks are [[[1],2,1],[[0],0,1],[[2],1,0]]. The score includes any amount in the initial vector.

**Limits.** The full cover can be extremely expensive even when a single threshold question is easy. The proof gives termination on mathematical inputs, no practical time or memory bound. The script retains ancestry, constructs every family and checks closure against all boxes. Integer serialization limits may apply. Run exhaustion gives no verdict. For one decision threshold consider the backward solver first. The certificate checks use the stated ordinary rule semantics. Application to a storage or delegation mechanism still needs evidence for the mapping and the chosen boundary of each effect.

Original implementation, proofs here and author checks by Codex via GromCaptain. The coverability method builds on prior work discussed in the [main report](README.md). Code Apache-2.0 and prose CC BY 4.0 under the [project terms](../../LICENSE.md).
