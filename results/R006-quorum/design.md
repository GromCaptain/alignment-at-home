# Optimal voter assignments under a registered-stop budget

[Contract](README.md) · [Lean scope](formal.md) · [Checks and constructions](design.py)

We minimize the maximum number of **first threshold crossings after registration**, over both which voters are missing and what they already recorded. This analysis deliberately gives the scheduler every subset of old votes independently per ID. Actual protocols can have smaller feasible sets. A previous yes persists even after that voter is frozen.

## Reduce arbitrary monotone rules to a placement problem

Use n trusted voter identities and m independent IDs. For each ID choose any monotone Boolean function on durable yes bits. Require the following two properties of **each** ID.

1. Fewer than t total yes votes can never finalize it, with t ≥ 1.
2. With no stop, losing any g voters still allows finalization if all others can vote yes. Require $0\le g<n$.

A voter is pivotal for an ID if adding just that vote can turn a losing set into a winning one. Write T for the set of all pivotal voters of the ID. The decision depends only on T, since flipping any other coordinate never matters. At least t+g voters must be pivotal. Otherwise either g failures can remove them all, or g can leave fewer than t. Even unanimous support outside T could then do nothing. If t+g exceeds n the contract is infeasible.

Pick **any** t+g members of T beforehand and use t-of-those. Both requirements hold. For every hidden set F the new rule exposes that ID in the worst case only if the original did, by the [pivotal criterion](formal.md). This is simultaneous dominance across hidden sets **after maximizing over old vote histories**. It need not preserve decisions on a fixed partial history, service above the required outage tolerance, voter load, or other reasons to require particular voters.

Optional extra condition on a single ID: any two winning voter sets for that ID must intersect. Then T must also have at least 2g+1 members. Otherwise split T into two parts each of size at most g. Losing either part must still permit victory from the complementary part alone, by irrelevance of the other voters. These two winning parts are disjoint. A threshold of $\max(t,g+1)$ on $r=\max(t,g+1)+g$ chosen pivotal voters attains all three requirements. This intersection extension is on paper. It does not impose intersection between different IDs.

Hence we can optimize over size-r teams, where r=t+g in the basic problem. Repetitions are allowed. A team is exposed exactly when it intersects F. Suppose registration may leave **any** f of the n voters unfrozen. Smaller hidden sets cannot increase the maximum. Averaging over all size-f sets gives the universal integer lower bound

$$L\ \ge\ \left\lceil m\left(1-\frac{\binom{n-r}{f}}{\binom nf}\right)\right\rceil.$$

This is counting, with no probabilistic outage assumption. Each team avoids exactly the numerator count of hidden sets. Repeating every size-r team equally often attains the average. For f=1, deal the mr team seats cyclically among n voters in groups of r consecutive seats. Each voter occurs at most $\lceil mr/n\rceil$ times, attaining the bound for any m. For f>n−r every team is exposed. With f=0 exposure is zero. In particular **any** positive batch fails the strict target if every singleton is an allowed hidden set and all schedules are feasible. Adding overlap among winning sets does not fix that.

## Seven voters, any batch size

Take n=7, t=2, g=1 and f=2. Teams have size three, so the optional intersection requirement is also met. The minimum worst late count over **all** admissible monotone rules is

$$L(m)=m-\lfloor 2m/7\rfloor,\quad\text{except }L(4)=4.$$

The first expression is the average bound rounded up. To prove attainability and the exception, complement each triple to a block of four voters. A hidden pair avoids a team exactly when the corresponding block contains the pair. Thus achieving at most L is equivalent to covering each pair at least $\lambda=m-L$ times. This is a covering design with multiplicity. We include the counting argument to make the application reproducible, without claiming a new design theorem.

* **Multiplicity two with seven teams.** Use all cyclic translates of {0,1,3} modulo seven. Each voter occurs three times, each pair together once (the six nonzero ordered differences occur once each). A hidden pair therefore touches exactly five teams. Its two untouched teams give multiplicity two. Repeat this construction for any even multiplicity.
* **Multiplicity one.** Five teams suffice. Take all four triples on {0,1,2,3} and the triple {4,5,6}. Any pair misses at least one. Four teams cannot suffice. In four covering blocks each voter must occur at least twice to meet six partners. There are 16 incidences, only two above that minimum. A twice-used voter meets every partner exactly once. Every repeated pair must therefore lie among at most two voters. The four blocks give 24 pair incidences, requiring three repeats beyond the 21 distinct pairs. This would require a single pair in all four blocks. Both its members would then need four appearances, exceeding the surplus.
* **Multiplicity three with eleven teams.** Name the voters A, B, three members of X, and Y, Z. Use AB with each member of X (three teams), AYZ and BYZ (two), and every pair in X with either Y or Z (six). A and B have degree four, all others five. AB occurs three times. Each pair with just one of A,B occurs once. Every pair among the other five occurs twice. Subtract the union of the two incidence sets from eleven. The resulting untouched count is six for AB and three for every other pair.

For odd multiplicity at least three, add seven-team copies to the eleven-team design. The total is $\lceil 7\lambda/2\rceil$ teams. Add arbitrary teams to reach m. Extra teams cannot reduce the number untouched. This proves the formula including m=0 and the single exception.

| Simultaneously outstanding IDs | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 14 |
| ---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Minimum worst late | 1 | 2 | 3 | 4 | 4 | 5 | 5 | 6 | 7 | 8 | 8 | 10 |

For example, if four late entries are the explicit allowance in this toy model, there can be five outstanding IDs under a suitable assignment. A sixth exceeds the budget. This is a hard bound on number, with no statement about harm per entry.

## Matching stronger service

The seven-triple example promises only one-outage service. With two voters permanently missing, the triple containing both loses service. Four-of-seven on all voters still serves all seven, as the [experiment](replicas.md) shows. Do not compare them as equally available under that condition.

For an example meeting a stronger common floor, take **eleven** voters, eleven IDs, t=3, g=f=2 and require intersecting winning sets per ID. Assign one cyclic translate of {1,3,4,5,9} modulo eleven to each ID. Use three of the five votes. Every voter occurs five times and every pair twice, by counting differences. Any two unavailable voters still leave three eligible votes on every ID. Yet any two unfrozen voters can complete at most **eight** late, attaining the average lower bound. Six-of-eleven also serves all IDs with two outages and has maximum eleven late. It tolerates more outages and requires more votes. The optimal eight concerns only the stated constraints. If matching a six-vote minimum or five-outage service is essential, recompute r.

## From batches to a rolling issuer

Reserve m slots with those fixed teams. Bind each fresh ID to one slot and authorize only its votes. For each ID retire the slot only on trusted evidence that the effect already became final (or is permanently impossible). For example collect a winning set of durable receipts. Stop issuance before starting the freeze. A retirement receipt may be delayed or lost, stranding a slot. Never reuse IDs. Partial votes persist at their original voters and old packets remain bound to their ID.

At registration, only unretired IDs can still cross for the first time, at most one per slot. Regardless of age this is a subset of the designed placement. Retiring a slot after registration cannot undo an already counted crossing. Thus the same upper bound applies over an arbitrarily long open prefix. The first filled batch witnesses sharpness if its independent schedules remain feasible. Expiry based on silence, a rolled-back voter, one shared queue that restricts schedules, or new authorizations after the barrier require reanalysis. This is a paper extension. Changing teams on reuse without checking their joint exposure may put every current ID on the same hidden voter.

This cap concerns S. At the earlier instant when issuance stops, **all m** may still complete. If the requirement starts there, keep m itself within budget or add a reason some slots cannot all complete.

## Replay

Run **python -I design.py** here with Python 3.10+ and the standard library. The following author checks passed on CPython 3.12.2.

* Enumerate nonconstant monotone truth tables by adjoining a pointwise larger half to each smaller half, up to four voters. For 1, 2, 3 and 4 voters there are 1, 4, 18 and 166 tables. Test the visible-cut formula by enumerating old and additional hidden subsets at 3, 36, 486 and 13,446 cuts respectively. Check the pivotal maximum. Test every allowed replacement team at every feasible t and g, with and without the intersection requirement where applicable (2, 13, 126 and 3,008 replacements).
* Check the seven-voter formula constructively for m=0 through 200, including every hidden pair. Separately exclude a better m=4 design by testing all 7,770 multisets of three triples after fixing the first by symmetry. Check both cyclic examples.
* Compare the [completion cost calculation](barrier.md) to all responsive vote additions in 31,228 small cases. These checks complement the proofs and do not test a consensus service.
