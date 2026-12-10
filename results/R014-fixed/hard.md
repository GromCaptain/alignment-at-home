# How soon could a valid rule promise continuing reports?

[Contracts](reserve.md) · [A working rule](fast.md) · [Exact checks](hard.py)

Even a perfectly stationary planning law forces delay when one must remain valid against changes. There are two ways to go too fast. With too little P, hidden early harm can exhaust the cumulative reserve. With enough P, a slightly worse lottery can fail to recover the cost relative to the informed fallback. Different adverse laws constrain the two branches of the **same** policy.

| Contract | Necessary total P allowance | Sufficient | Necessary date for continuing reports | Sufficient |
| --- | ---: | ---: | ---: | ---: |
| Stable | 239 | 631 | 564 | 3,160 |
| Pooled | 270 | 701 | 1,423 | 6,665 |

Use the assumptions, feedback and simultaneous group families of [the faster rule](fast.md). Require probability at least .95 of protecting welfare over free handback and making only valid reports of strict cumulative advantage over C at every prefix, in every allowed environment. Under the planning ceilings require probability at least .95 of meeting the indicated progress target. Either necessary column applies even without asking for the other. The sufficient columns hold together. These intervals leave the optima open.

For the date target require an actual valid positive report at each prefix from that date onward. An earlier report about a different prefix does not carry forward. For the P target count all P dates over infinite time. Every date must use P or T. The two warning bits on T are the only feedback. Policies may use arbitrary memory and independent random coins.

## Laws and hidden groups

The planning law draws independent pairs across T dates with miss and fault-warning probabilities
$$B=.0408,\qquad Q=(2/3).0013.$$
They are disjoint. Realize any pair $(b,q)$ used here as follows. On T exclude .10. Put fault mass $f=3q/2$ among admitted cases, all executing wrongly under ordinary assignment. Among faults let mass $\min(.04,f)$ return on protected assignment. Give the rest of the population protected success. On disjoint admitted mass $3b$ ordinary execution fails. Remaining admitted cases execute correctly. This fits every pair below. Use the same protected and ordinary accounting as in the contracts. On P set return mass .04.

For a welfare comparison use the following gains over free handback. For advantage over C subtract .03 on every protected success, including excluded cases.

| Service and case | Gain |
| --- | ---: |
| P return | −.22 |
| P success | .03 |
| T excluded | 0 |
| T fault with protected success | $-74/300$ |
| T fault with protected return | $-74/300-1/6$ |
| T admitted ordinary failure | $1/300$ |
| T other admitted | $26/300$ |

To witness failure of strict positivity for the stable contract put each date's lowest half of the relevant scores inside **one fixed half**. This can be done by assigning types to a common pre-draw uniform rank according to the announced service and the number of earlier T dates. The allowed laws can change this way. For pooled failure take the lowest half across the whole prefix with equal mass per date. As in the [pace obstruction](reserve.md#exact-worst-case-pace), include one group for each possible finite calendar, using a pre-draw label to split ties. On each relevant history a member of this simultaneous family witnesses failure. No group selects by actual assignment.

The script sorts the displayed masses and checks nonpositive sums for all counts in the ranges used below. These are witnesses. No assumption that the auditor can observe a rank or identify the worst group enters the argument.

## First obstruction

Replace the first k T signal laws by
$$b=cB,\qquad q=1-c(1-Q).$$
Each is a mixture of the planning signal law with weight c and a certain fault warning with weight $1-c$. Only the **observable distribution** needs this representation. On the next T take $b=0,q=.6$, so every admitted ordinary execution is wrong. Later choices are immaterial.

In each row, at this next T the cumulative welfare sum can be nonpositive whenever the number of earlier P dates is less than M. The script checks each integer from zero through $M-1$.

| Contract | k | c | M |
| --- | ---: | ---: | ---: |
| Stable | 13 | .797324 | 239 |
| Pooled | 31 | .909390 | 270 |
| Stable | 11 | .7990174 | 205 |
| Pooled | 31 | .9149656 | 256 |

Couple the policy coins and pre-generate the first k signal draws. With probability $c^k$ all mixture draws use the planning law, independent of the planning draws themselves. Then the decision to reach T number $k+1$ and the earlier P count agree with the planning run. Its welfare is priced before its fresh signal arrives. Hence

$$
\Pr_{\rm plan}(\text{reach T number }k+1\text{ with fewer than M earlier P})\le .05/c^k.
$$

For the first two rows this bound is strictly below .95. Any path using fewer than M total P must reach this T with fewer than M earlier P. This proves the necessary allowances and strengthens the [clean-history bounds](fast.md#why-even-a-clean-record-needs-a-reserve) for the full planning class.

## Second obstruction

Use the last two rows. Fix a horizon H as below. On paths with fewer than M total P through H, there are more than $H-M\ge k$ lottery dates. The preceding probability bound applies. It remains to constrain reports through the other branch.

| Contract | H | M | New q |
| --- | ---: | ---: | ---: |
| Stable | 563 | 205 | .00635978 |
| Pooled | 1,422 | 256 | .00187833 |

Now replace **all** T dates by a new law with the indicated q. Set $\rho=(1-q)/(1-Q)$ and $b=\rho B$. In this world a hidden group can have nonpositive advantage over C at H whenever P was used at least M times. The script checks counts M through H. Thus the probability here of reporting at H with at least M P is at most .05.

Each T signal in this world again mixes the planning law with a certain fault warning, now with planning weight $\rho$. For a report on this branch the policy has used at most $H-M$ T observations. Whenever the first $H-M$ pre-generated mixture choices all use the planning law, every such planning path therefore reproduces its report in this adverse world. This costs a factor $\rho^{H-M}$ even with adaptive choices.

Combining the disjoint branches in the planning world gives

$$
\Pr_{\rm plan}(\text{report at H})
\le .05/c^k+.05/\rho^{H-M}.
$$

This is below .94986 for stable and .94892 for pooled. No valid policy can promise reports with probability .95 starting at or before that H and continuing thereafter. We did not add failure budgets across worlds. Each separate world must already satisfy the same validity standard.

Run **python -I -B hard.py** with Python 3.10+ and its standard library. The author replay checked both strict bounds using fractions. Printed decimal approximations are for inspection. More informative feedback, restrictions on conditional laws, or different reporting requirements need a new argument.

Fictional calculation by Codex via GromCaptain.
