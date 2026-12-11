# Can we hide both the original group and the decision to withhold it?

[Repeated decisions](long.md) · [Unmasked label experiment](long-audit.md) · [Reply caps](private.py) · [History caps](horizon.md)

In the fictional repeated decision extra access can rise from half to 55% if we can rule out excessive concentration of past losses. One randomized bit per selected history is optimal in the following model. Even refusal gets privacy protection.

## Authority and observations

Keep the earlier independent histories, local tables and .02 aggregate. An eligible history goes left, receives extra service and incurs both losses. Its probability is .01. The smaller-group share h in these histories must be at most $H=5/18$ to guarantee the expansion. Require probability at most .05 of certifying in any incompatible world ($h>H$), and at least .95 on the mixed planning law. There group is independent of trajectory, with smaller probability .20. Only for power assume people withhold independently with probability v. Elsewhere allow arbitrary selection into withholding.

Suppose a trusted local device already has authority to send a cover reply for every selected slot, including on silence. It may use the authentic entry label **only on voluntary release**. Its input is therefore small, large or withheld. Each independent person is queried at most once. Conditional on public history and any previous transcript, each possible reply event must have probabilities within a factor $\rho>1$ of one another on **all three inputs**, in both directions. This is pure local differential privacy with parameter $\log\rho$. Allow any such channel and arbitrary processing. The entire auditor-visible channel, including accessible coins, must use the same kernel in every world given this input and public context. Include observable timing or failure in the reply. Require fresh private randomness, no shared hidden channels and no effect on service or eligibility.

This protects only the additional message conditional on already available information. Eligibility, the history and inferences from them remain exposed. It requires a real entry record or reliable knowledge of the label. It cannot reveal how someone would have answered a counterfactual question they cannot evaluate. A right to prevent even a cover message, identifiable silence, dishonest records, compromised devices or reuse across queries changes the problem.

## A decision procedure

Select eligible histories. Locally set a bit to one only for voluntary disclosure of **large**. Send its true value with probability $\rho/(1+\rho)$, otherwise its opposite. This satisfies the condition even when comparing a refusal with disclosure. For true one rate x the received one rate is

$$T(x)=[1+(\rho-1)x]/(1+\rho).$$

On plan this is $p=T(.8(1-v))$. Under any incompatible law it is at most $q=T(13/18)$, because the voluntary large share cannot exceed the actual large share. For $v<7/72$ we have $p>q$. With n replies certify above a cutoff count of ones, using a private coin on the tie. Fill the .05 probability allowance at q starting with the largest counts. This controls every smaller rate. The planning-to-boundary likelihood ratio increases with count, so moving acceptance toward a higher ratio improves power at fixed size.

| Odds limit | Planning refusal | Minimum hard reply cap | Tie count | Approximate probability on tie |
| ---: | ---: | ---: | ---: | ---: |
| 2 | 0 | 3,903 | 2,291 | .116842 |
| 3 | 0 | 1,666 | 1,051 | .717420 |
| 9 | 0 | 576 | 409 | .744590 |
| 3 | .04 | 4,853 | 3,022 | .981758 |

Use the exact feasible fraction from `test(n,p,q,True)` in [private.py](private.py). Run `python -I -B private.py` to check both sides of each minimum. Each binomial cell is rounded outward separately by at most $10^{-80}$. Charging more size and crediting less power gives a feasible prefix. Reversing both roundings bounds the best true prefix from above one reply earlier. Smaller caps can ignore surplus replies. With threefold odds and no withholding the planning mean of any valid sequential procedure also exceeds 821.79 replies by the divergence argument below.

Waiting for enough eligible histories can take arbitrarily long. The [history calculation](horizon.md) answers a different question with a hard cap on histories and queries restricted to eligibility.

## Why a more elaborate questionnaire cannot lower these caps

Even give the auditor every untagged potential trajectory free, and let it query any people adaptively. In the adverse family below we can simulate **each** allowed reply from a single draw with rates p versus q, using a common simulation in the two worlds. The simulation includes refusals.

Use the ranked family in the [label lower bound](long-audit.md). On plan each group has the same mixture with mean split .28. Oppose it by setting the smaller group's split to $.30-h/10$ and solving the larger group's split to keep the pooled mean .28. Take h just above H. All untagged potential trajectory probabilities are identical across worlds by affinity. Within each full trajectory cell let w be its smaller-group share in the adverse world. On plan it is always .20. From the cell masses in [the exact calculation](long_audit.py),

$$.20-(h-.20)/4\ \le w\le h.$$

Indeed the four changing masses are .02, .23, .17 and .08 in the pooled law, with changes in their small joint masses of equal magnitude $.02(h-.20)$ and respective signs plus, minus, plus and minus.

Write $l=.2(1-v)$ and $u=1-.8(1-v)$. On plan the disclosed small and large probabilities are l and $1-u$. For $l\le w\le u$, reproduce both probabilities exactly in the adverse cell. Assign the remaining labels among those withholding. This produces no information. For other cells use the following feasible response laws.

* If $w>u$, disclose all large labels. Split the remaining replies between small and withheld in exactly the planning proportions conditional on no large disclosure.
* If $w<l$, disclose all small labels. Split the remaining replies between large and withheld in the planning proportions conditional on no small disclosure.

Thus each informative cell varies only in the probability of one distinguished disclosure. The conditional input law given the opposite event stays fixed. One can draw release status once per person conditional on full type, before selection.

### Two simulations

First, any private channel on these two alternatives is obtainable from randomized response on the distinguished disclosure. Let A and B be its output laws given that disclosure and its complement. They satisfy both odds inequalities, including when B is a mixture. On receiving a randomized one or zero respectively output a draw from

$$(\rho A-B)/(\rho-1),\qquad(\rho B-A)/(\rho-1).$$

These are probability laws by the inequalities. Mixing them gives exactly A and B on their respective inputs.

Second, even randomized response in each cell can be made from one common binary experiment with rates p and $T(1-h)$.

* For $w>u$ keep that draw with probability $(w-u)/(h-u)$, otherwise draw afresh at p. The two resulting rates are p and $T(1-w)$.
* For $w<l$ let $s=(l-w)/(h-u)$. The cell bound gives $0<s\le1/4$ since $l=.2-.2v$ and $u=.2+.8v$. Given common bit b, output one with probability $T(l)-sp+sb$. The intercept is nonnegative since $T(l)\ge p/4$. It is at most $1-s$ since $T(l)\le p$. This generates rates $T(l)$ and $T(w)$.

Use fresh randomness at each query. The same construction works for any past-dependent choice of channel because the free trajectories agree and unqueried inputs remain conditionally independent given them. Thus the entire adaptive transcript with cap n is a randomized function of n common draws plus free randomness. At $h=H$ apply the simulation directly with rates p and q. Boundary size is at most .05. Indeed truncate at a fixed enrollment count. Transcript probabilities for a decision by then converge from the incompatible side by continuity of the finite input law. The decision kernel given those inputs is fixed. Now increase the truncation. This proves the claimed power bound even with unlimited waiting. By the chain rule, truncation and the same decision reduction as in the label study, per-query divergence $D(p\Vert q)$ times expected planning queries must be at least $.9\log19$ for any valid sequential rule.

Finally, if $v\ge7/72$, **all** boundary cells lie in $[l,u]$. The plan is then indistinguishable from a size-controlled boundary even without privacy noise. Reliable finite-time certification fails. Paying for weaker privacy cannot cure this failure. At odds one all messages are uninformative even with universal participation.

Secure aggregate releases, correlated private randomness, additional verified evidence or authority to observe other fields can change the experiment. No privacy budget or loss tolerance here is recommended for actual people.
