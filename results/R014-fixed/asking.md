# What if asking for the original group changes the person?

[Repeated decisions](long.md) · [Private reply model](private.md) · [Arithmetic](asking.py) · [Lean checks and cost lower bound](question-formal.md) · [Near-minimum enrollment](ask-cost.md)

Recording an initial preference can change which later report a person makes. Randomly ask some people and leave others alone. Even if every visible frequency agrees between arms, can the linked evidence justify changing service for people who **will not** be asked?

Here is a sharp limit. Unlike the full-history audit, the question arm can finish **before the final service decision**. We allow its response law to change. Its group tables need not match those of the unasked population.

## A different measurement

Use the [same target and deployment evidence](long-audit.md) for people left alone. Keep the two original group sizes .20 and .80, local margins by original group, assignment assumptions and .02 aggregate. Seek .95 probability of certifying the target on the mixed plan and at most .05 wherever the actual target breaches the .80 cap. Treat the prior releases as exact external information. They themselves need justification.

The original label is defined for everyone, for instance by the potential first answer under an agreed entry question. Randomly sampled people in the measurement arm get that question. Assume the answer exists, is recorded authentically when released, and still defines the same group for the unasked counterfactual. Explicitly allow the question to change subsequent behavior. Require separate authority to ask, to count outcomes and for the effects of measurement. A person can withhold the label locally. If even defining it on silence is untenable this experiment fails.

In the question arm observe only branch and earlier loss, plus optional [private replies](private.md) about the label with odds limit three. The cover and withholding requirements apply. No final outcomes there or individual links across arms are available. Allow independent fresh cases, even unlimited untagged histories from the unasked service. On plan both arms have the mixed law, asking changes nothing and withholding is independent with probability v. Outside planning, withholding can be selective.

In either procedure let D mark **left after an early loss or right after no early loss**. Require one external sensitivity bound. For the same latent person, asking can flip D on population mass at most $\delta$. Other changes are unrestricted. A bound on any change of the branch and early loss pair would suffice.

## Exact answer

Reliable finite-time certification is possible exactly when

$$\boxed{\delta/2+.112v<g,\qquad g=7/2250.}$$

With no withholding, even **.6223%** allowed to change can be too much. With no change the critical withholding rate is $1/36$. This differs from $7/72$ with access to later outcomes and stronger linkage. Weakening privacy alone cannot move the present boundary.

### Why one contrast suffices

Let S mark the smaller group. Form the signed contrast $K=\mathbb E[(S-.5)D]$. On plan the two joint D masses are .088 and .352, so $K_0=.088-.44/2$. In deployment a group with unhurt left mass t has conditional D probability $1-2t$ by its known margins.

If the target fails, the smaller group must have $t<49/180$ and the larger must have $t>(.28-.2(49/180))/.8$. For detail see the [risk directions](collect.md#why-a-likelihood-ratio-against-one-alternative-protects-against-all-failures). Briefly, the smaller group needs more than $1/36$ double losses on the left under extra and fewer than $.075-.1/36$ on the right. The latter limits how many unhurt people can be on the left. The fixed .02 aggregate forces fewer left double losses in the larger group, hence more unhurt people there on the left. Consequently smaller D mass exceeds $.088+g$ and larger D mass is below $.352-g$. Thus $K>K_0+g$.

Asking changes K by at most $\delta/2$ because S stays fixed. In the question arm take

$$T=\tfrac12\Pr(D)+\Pr(1-D,\ \text{voluntarily released small}),$$

where the second probability is joint with $D=0$. Since total smaller mass stays .20, $K\le.20-T$ there. Failure therefore requires $T<.20-K_0-g+\delta/2$. Planning T is $.332-.112v$, strictly higher precisely in the displayed region.

Score each D case .5. On the others query privately. Use input one only on voluntary small release, flip with probability .25 and score the resulting bit Z by $2Z-.5$. This has the required mean T. Certify above the midpoint of the two bounds. With gap e, $\lceil24/e^2\rceil$ asked histories suffice by Hoeffding's one-sided bound on a range of length two ($\log20<3$). The count includes every asked case regardless of disclosure. This conservative existence proof can be expensive. With $\delta=.002$ and $v=.01$ it uses 24,432,424 histories. Run `python -I -B asking.py` for checks.

### Why even richer replies cannot cross the line

Use the [ranked boundary law](private.md) in deployment at $h=5/18$. The whole untagged potential trajectory law agrees with plan. Small D mass increases by g, large decreases by g. For each group the movement divides equally between early loss statuses. Now put

$$r=\max(0,g-\delta/2).$$

In the question arm retain only movement r of each joint D mass, again splitting it equally. A coupling just switches branches within group and early status. It changes D on total mass $2(g-r)\le\delta$, preserves each person's early loss, and keeps the full public question-arm law unchanged. The question can act entirely through the later report.

When the strict criterion fails, $r\le.112v$. In each early status the plan has mass .22 with D and .28 without it. The smaller share of each cell on plan is .20. To reproduce **every disclosed label and withholding frequency**, the altered small mass must accommodate planned small disclosures and leave room for planned large disclosures. In D cells this permits an increase up to $.22(.8)v$. In the complementary cells it permits a decrease up to $.28(.2)v$. Both cover $r/2$. Assign the remainder to withholding. Even unmasked voluntary replies could not distinguish these worlds.

Equality of risk to .80 is allowed. To finish the lower bound approach this law from strictly unsafe ranked deployments. Increase h slightly above $5/18$. Replace g by $.04(h-.20)$ and repeat the partial reversal in the question arm. In each cell clip the boundary disclosure masses to available label masses and withhold the rest. The raw laws converge to the indistinguishable boundary while respecting the change cap. At each finite cutoff a fixed procedure's passage probability therefore has limit at most .05. Increase the cutoff to cover eventual passage. No adaptive question selection from these histories can attain .95 power.

## Can random timing justify the change cap?

Random assignment identifies a **net** shift. To convert it to a bound, suppose within each pre-question stratum a direction of change is independently justified in advance. Orient D accordingly within that stratum. Write d for the population average of the oriented increases in D probability, measured between arms, and k for an external upper bound on the population moving against their assigned direction. Then total flips are at most $d+2k$ by counting both directions. Use a valid upper confidence bound for d and budget its error separately if estimated. With actual one-way movement, equal frequencies imply no switches. Equality of frequencies alone supplies no such premise. The adverse coupling above has balanced movements even within early loss status.

The practical question is whether one can justify a direction or limit the effect of asking by design, for example by retrieving an already authorized record only after the relevant outcomes are fixed. An archived answer must still represent the intended original group. This argument cannot decide which change of mind deserves respect.
