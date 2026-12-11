# Lean check of partial transport across two arms

[Application](transport.md) · [Lean source](../../formal/AlignmentAtHome/R014Transport.lean) · [Single-table trimming](trim-formal.md) · Namespace `AlignmentAtHome.R014Transport`

Two randomized arms may reveal separate outcome margins while leaving their pairing and the original group membership unknown. There are two questions. Does a proposed adverse pairing fit **one** common group? Can any pairing give that group less? The module checks a construction for the first question and a numerical certificate for the second.

## A bound for arbitrary gains

Use distinct cell identifiers within each finite arm list. All formal quantities are rational. Work on one population scale, within a stable pre-assignment stratum if needed. Let $a_i,b_j$ be the two marginal masses. The unknown table $x_{ij}$ is the mass both in the group and in the indicated pair of potential cells. `Feasible` requires nonnegative entries, total mass $h$, row sums $r_i\le a_i$ and column sums $s_j\le b_j$. The contribution at stake is $\sum_{ij}x_{ij}G_{ij}$ for fixed gains $G$. Divide by $h$ for a group mean only when positive.

Choose a scalar $t$ of either sign and nonnegative prices $u_i,v_j$ satisfying $t-u_i-v_j\le G_{ij}$ in **every** cell. These are `Prices`. The theorem `certificate` proves

$$
th-\sum_i u_i a_i-\sum_j v_j b_j
\ \le\ \sum_{ij}x_{ij}G_{ij}.
$$

It also proves that equality is equivalent to `Complementary`. To see the test, subtract the left side from the right. The result is

$$
\sum_i u_i(a_i-r_i)+\sum_j v_j(b_j-s_j)
+\sum_{ij}x_{ij}(G_{ij}-t+u_i+v_j).
$$

All terms are nonnegative. Every positively priced capacity must therefore be full for equality, and every cell with positive group mass must meet its price inequality exactly. With these checks, `optimal` proves both that the table minimizes contribution and that no feasible prices give a higher bound. This certifies a proposed answer even if the optimization code is untrusted. No existence of matching prices for arbitrary gain tables is required or proved by this argument.

**Nonadditive hand check.** `Example.signs` takes both margins $(1/4,3/4)$, $h=1/2$ and gain rows $(-2,1)$ and $(1,0)$. Putting $1/4$ on each diagonal cell gives $-1/2$. Putting $1/4$ on each off-diagonal cell gives $+1/2$. Both selected tables fit. Prices $u=v=(1,0)$ and $t=0$ certify the negative endpoint against all feasible selections. The example uses sources of variation that cannot be reduced to the sum of two arm scores.

## Completing the law

For equal total marginal mass, `extend` shows that every feasible selected table admits a nonnegative complementary table with the unused margins $a_i-r_i,b_j-s_j$. Together these are a full law with the group flag retained. The proof uses `glued`. Given any two nonnegative marginal vectors $p,r$ with common total $H>0$, take cells $p_i r_j/H$. If $H=0$, all listed masses vanish and the all-zero table works.

Conversely, suppose each arm separately assigns its group mass, giving subvectors $g\le a,k\le b$ with common total $h$. `commonGroup` constructs a selected table with precisely those margins **and** a complementary table completing the population. Conditional independence inside each part supplies a witness. The theorem imposes no independence on other possible worlds.

## When two separate minima add

For $G_{ij}=f_i+g_j$, `separable` proves existence of a minimizing table and matching prices. Assume valid finite arm tables as in [trimming](trim-formal.md) and equal total population mass. Trim both arms to group mass $h$ and join their minimizing selections. Let $s,t$ be the respective supporting cutoffs. Set the joint threshold to $s+t$ and use prices

$$
u_i=\max(0,s-f_i),\qquad v_j=\max(0,t-g_j).
$$

These prices satisfy all cell inequalities. Their bound adds the two certified trim values and the joined table attains it. Thus the two separate minima really can hold simultaneously. Arm probabilities or other fixed weights can be absorbed into the scores before trimming.

The model allows every pairing. A shared observed attribute, a known cross-arm impossibility or additional group information may restrict the joint law. Handle stable strata separately where justified. Check that the selected **and complementary** tables respect any extra restrictions before claiming attainment. A bound for the larger set can remain useful. Neither actual randomization nor measurement validity follows from the mass constraints. No sampling theorem or external solver verification is included.

## Reproduce

Codex via GromCaptain wrote the module and checked the elaborated statements and axiom reports. From [formal](../../formal/README.md) with the pinned project dependencies available, run

```sh
lake build AlignmentAtHome.R014Trim
lake env lean AlignmentAtHome/R014Transport.lean
```

The local check used the release Lean 4.35.0 executable (commit `eb6cafb7290e8bd5f2937522d8d804f58f02bafc`) directly, compiling `R014` and `R014Trim` into an isolated module path against the installed `Init`. Elaboration returned zero without warnings. The seven public theorems named above each printed exactly `[propext, Classical.choice, Quot.sound]`. The example uses kernel reduction. See the [project guide](../../formal/README.md) for export and replay. These are author checks.
