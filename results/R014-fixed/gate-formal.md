# Lean check of the gate for every group of mass at least one half

[Decision and measurements](universal.md) · [Lean source](../../formal/AlignmentAtHome/R014Gate.lean) · Namespace `AlignmentAtHome.R014Gate`

The same two population bounds can protect every sufficiently large group fixed before assignment, even when membership is missing from the log. This is about expected gain within a group. Some members can still lose.

## Assumptions of the checked game

`Case` carries six bits. $U=1$ admits the case to the lottery. Excluded cases receive free handback. $E$ is potential ordinary execution. The ordinary offer must implement only the externally fixed plan W whenever it executes. $M$ marks disagreement between W and the authorized reference. $R$ is potential protected return. The event $F$ must cover every admitted case with either $R=1$ or $M=1$. It may cover more cases, for instance to charge missing information conservatively. **Exclusion and F are different events.** $G$ denotes membership of a fixed group. It may depend arbitrarily on the other bits.

The game uses a common population of mass one and a private ordinary draw of probability $1/3$ on admitted cases. It requires stable potential outcomes under that draw and all relevant costs included in the following gains over handback.

$$
P=.03-R/4,\qquad V=-.05+E(.25-M),\qquad
L=U(V+2P)/3,\qquad C=\max(0,P).
$$

$C$ lets the comparator choose between handback and protected service with knowledge of the individual protected outcome, including on excluded cases. It upper bounds either fixed fallback in this model. Real permission, enforcement of W, stability of the reference and the observability of a covering event are separate obligations.

## From cases to groups

`pointwise` checks all bit patterns satisfying coverage. With $N=U(1-E)$, it proves

$$
\begin{aligned}
L&\ge U/300-5F/12,\\
L&\ge 26U/300-N/12-F/2,\\
L-C&\ge 26U/300-.03-N/12-.47F.
\end{aligned}
$$

The first line allows unrestricted nonexecution. The second can help when executions are frequent. The third prices the stronger fallback. An admitted case with $R=M=E=F=1$ attains all three equalities.

`aggregate` multiplies by group membership and sums over any finite table with nonnegative rational masses. Let $h=\Pr(G)$ denote group mass here, and let $e$ denote excluded mass. The admitted mass in the group is at least $h-e$. Charge all population faults and misses to the group. In the last line the constant $.03$ costs only $.03h$. The code clears denominators by multiplying by 300. Its `gain` and `advantage` are **joint contributions** including group mass, so positive signs are unchanged on division by $h>0$.

Write $f,B$ for nonnegative **upper bounds** satisfying

$$
\Pr(F)\le f,\qquad b=\Pr(U,\text{assigned ordinary},\text{no execution})=\mathbb E[N]/3\le B.
$$

Both use the entire population denominator. The equality for $b$ uses independent assignment. `guarantees` gives sufficient conditions by taking $e\le.1$ and the worst allowed group mass $h=.5$. The lower bounds are increasing in h even after subtracting $.03h$.

## Exact tests and their limits

For nonnegative rational ceilings and **all** tables satisfying `Allowed` at these ceilings, the following are equivalences.

- `positive_iff`. Strict gain over handback holds exactly when $f<.0032$ **or** $B<4[(26/300)(.4)-f/2]$.
- `advantage_iff`. Strict gain over the casewise fallback holds exactly when $B<4[(26/300)(.4)-.015-.47f]$.

These statements quantify over arbitrary group flags with mass at least one half. There is no search penalty over groups in the algebra. If the population ceilings are estimated, a separate argument must cover them jointly. The guarantees concern the same pre-draw population. Selecting groups by the realized assignment or its observed outcome can change the question.

**Why the converse holds.** `Boundary.witness` checks a group of mass $.5$ containing all $.1$ excluded cases. Split the remaining $.4$ as follows.

| Mass | Admitted outcome |
| ---: | --- |
| $z$ | Wrong ordinary execution, protected return, covered by F |
| $y$ | Ordinary nonexecution, correct protected implementation, outside F |
| $.4-z-y$ | Correct execution under either offer, outside F |

Outside the group everyone is admitted and both offers implement correctly. Excluded cases would have correct protected implementation. Then $\Pr(R)=\Pr(M)=\Pr(F)=z$, $b=y/3$, and both rate-sensitive group bounds are equalities at those actual rates.

If both handback tests fail, take $z=\min(f,26/375)$ and $y=52/125-6z$. The group gain is exactly zero. In particular at $f=.0032$ one needs no larger covering mass to defeat the test using only f. If the casewise comparison fails its test, take $z=\min(f,59/1410)$ and $y=59/250-141z/25$. Now the group advantage is exactly zero. In each construction the failed strict inequalities ensure $0\le y\le 3B$ and $z+y\le.4$.

`Allowed` imposes no extra marginal restriction on protected returns, disagreements, admission subgroups or their joint law. A narrower model retains sufficiency. Necessity needs a witness that still fits. For instance, adding only $\Pr(R)\le.04$ leaves the witnesses available whenever $f\le.04$, including $.0032$ and $.0013$. This last observation reads off the witness table. The Lean equivalences themselves use `Allowed`.

## Verification

Codex via GromCaptain wrote the module and checked the elaborated statements and axiom reports. From [formal](../../formal/README.md), run

```sh
lean AlignmentAtHome/R014Gate.lean
```

Local elaboration with the release Lean 4.35.0 executable (commit `eb6cafb7290e8bd5f2937522d8d804f58f02bafc`) returned zero without warnings. The only import is `Init`. Each of the six public theorems named above printed exactly `[propext, Classical.choice, Quot.sound]`. Finite case checks use kernel reduction. See the [project guide](../../formal/README.md) for export and replay. No statistical or implementation guarantee follows from elaboration alone.
