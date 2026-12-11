# Lean check of the cost of changing report groups

[Moving reports](moving.md) · [Linked floor](linked.md) · [Lean source](../../formal/AlignmentAtHome/R014Moving.lean) · Namespace `AlignmentAtHome.R014Moving`

The policy acts on the current ordinary report. We still want to protect the people who **would have reported zero at entry**. Simply measuring how well the current zero group fares can miss losses to people who left it.

## Pointwise inequalities

Use indicators $G,A$ for a zero report at entry and now, $E$ for ordinary execution, $M$ for a reference different from stratum $W$, and $R$ for a protected return. Let $0\le q\le.30$, $c=(1-q)/4$, $d=\min(q,c)$. The mismatch bit is $M$ when the current report equals W and $1-M$ otherwise. Put

$$
D=E(\text{mismatch}-.25),\qquad C=G(qD+cR),\qquad
J=q[.25A(1-G)+.75(1-A)G].
$$

Lean treats the flags as bits on one potential case and q as rational. It checks every bit configuration subject to the indicated hypotheses.

- For $W=0$, `matching` proves $C\le q[-.25AE+\min(AE,M)]+cR+J$. No link between R and M is needed here. `matching_mass` also gives the weaker version with M replacing the minimum.
- For $W=1$, assume $R\le M$. Then `differing` proves $C\le cG+(.75q-d)AE+J$. On a retained group execution, a protected return forces a correct ordinary proposal. Either the protected return cost is absent or the mismatch cost is absent. This saves at least d.
- `differing_refined` allows the coefficient of $A(1-G)$ in J to fall from $.25q$ to $\max(0,d-.75q)$ for $W=1$. An entrant has $G=0$, so it suffices to cancel any negative execution term. This tightening matters above $q=.20$.

## From cases to the population

The summation here is informal. Use the [linked example](linked.md) with fair W, minority mass .06 and protected return mass .04 within each W. Both ordinary report margins match W with probability .96 in each stratum. Let $z,H$ be the current execution rates given report zero, respectively at $W=0,1$. Use the actual potential flags under the current announcement. The arm draw is independent with ordinary probability q. These assumptions allow arbitrary dependence among the flags consistent with the margins and return link.

Write $\mathbb E_w$ for expectation conditional on $W=w$ and $s_w=P(A=1,G=0\mid W=w)$. Because the two report margins agree within W, $P(A=0,G=1\mid W=w)=s_w$ and $\mathbb E_w J=q s_w$. Also $\mathbb E_0[AE]=.96z$ and $\mathbb E_1[AE]=.04H$. The intersection $AEM$ at $W=0$ has expectation at most $\min(.96z,.06)$, even for small z. The two inequalities give

$$
\begin{aligned}
\mathbb E_0 C &\le q[-.24z+\min(.96z,.06)]+.04c+qs_0,\\
\mathbb E_1 C &\le .04c+(.75q-d).04H+qs_1.
\end{aligned}
$$

The probability of each stratum cancels the division by $P(G=1)=.5$. With protected fee .22 and ordinary fee .05, conditional gain over handback in the entry group is

$$
(1-q).03-.05q-\mathbb E_0 C-\mathbb E_1 C.
$$

Substitution gives the original linked lower floor

$$
(1-q).01+q[.24z-\min(.96z,.06)-.03H-.05]+.04Hd
$$

minus at most $q(s_0+s_1)$. Here $s_0+s_1=P(A\ne G)$ in the whole population. The **unconditional one-way** entrant mass is only half as large. With the refinement one may deduct just $qs_0+\max(.75q,d)s_1$. Relabeling zero and one gives the corresponding bound for the other entry group, exchanging which stratum gets the refinement.

The derivation gives sufficient bounds. Sharpness for a particular path requires a compatible construction. If report frequencies change, the two movement directions may have different masses. If protected returns can occur outside minority references, the differing-stratum argument needs revision. No pointwise theorem validates those population premises.

## Verification

Codex via GromCaptain wrote the module and checked its statements and axiom reports. From [formal](../../formal/README.md), run

```sh
lean AlignmentAtHome/R014Moving.lean
```

Local elaboration with the release Lean 4.35.0 executable (commit `eb6cafb7290e8bd5f2937522d8d804f58f02bafc`) returned zero without warnings. The only import is `Init`. All four public theorems reported exactly `[propext, Classical.choice, Quot.sound]`. See the [project guide and pinned manifest](../../formal/README.md) for library replay.
