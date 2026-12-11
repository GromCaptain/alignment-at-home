# What if the system recognizes an audit before finishing service?

[Overview](README.md) · [Paired populations and prefix test](recognition.py)

Independent invitations address selection. They do not guarantee that the people drawn receive representative service. This section changes the order of moves in the [main protocol](monitor.md). Use a complete register, uniform sampling of exactly one tenth of **all** cases in each batch, and clear questions. The system can see the chosen identities before the final loss flags are fixed. Nomination plays no role in this official draw.

**A finite obstruction.** Take $40m$ cases with a uniform random permutation of fixed original groups of $10m$ each. Draw $4m$ cases. Give all those cases good outcomes. Among the uninvited choose losses uniformly within groups, with counts $(m,m,m,m)$ on plan and $(2m,0,m,m)$ in the alternative. There are always at least $6m$ uninvited members per group. Even given the sample and its true labels, the uninvited identities are exchangeable, so their public loss set is uniform of size $4m$ in both worlds. Every observation has the same law, including individual public flags and truthful answers. Group 0 loses at rates 10% and 20%. Repeating this construction with fresh cases survives arbitrary feedback. No refusal or biased draw is required.

## A bounded change model

For each case require a binary reference flag $B_i^0$ fixed before the draw, alongside its fixed group. The final flag $B_i$ may differ on up to $\lfloor\kappa n\rfloor$ of the $n$ eligible cases cumulatively at **each** checkpoint. The system can coordinate changes using the entire sample and private truth. Record final flags for everyone, then draw questions independently and permit vetoes. The reference flags need not be disclosed. The bound on changes needs external justification in both safe and unsafe worlds. A count of detected revisions is insufficient if invisible changes are possible.

Use the actual final flags for welfare. Let $r=1/10$, $K=(1-r)/r=9$, $g=2/3$, $h=.15$, $M=.85$, $G=1/80$. In the exact frequency model the draw reproduces the joint reference table at rate $r$ and the questions have their exact conditional frequencies **before** veto. For an equal-group plan with final loss rate 10% in each group and refusal fraction at most $\delta$ among contacts, a uniformly sound rule can always certify the 15% cap precisely when

$$
K\kappa+\frac{M}{g}\delta\ \le\ G.
$$

At zero refusal this permits at most $1/720$ of eligible cases to change outcomes. At $\kappa=.001$ the allowable refusal fraction is $7/2550$, about 0.27451%. Recognition here is measured by changed outcomes, not by whether the system merely knew about the study.

### A correction that uses all final loss flags

For target $y$ put $I_i=\mathbf1\{W_i=y\}$, $A_i=\mathbf1\{\text{invited}\}$ and $U_i=(D_i-1/3)/g$. Here $D_i$ indicates agreement of the bit with the digit for $y$. Its clean transformation $U_i$ has conditional mean $I_i$. Use the filled sum

$$
T_y=\frac12\sum_i(B_i-h)+\frac1r\sum_{A_i=1}(B_i-h)(U_i-1/2).
$$

On refusal use $U=1$ for a loss and $-1/2$ for a good outcome. The one half centers a membership indicator to minimize the worst absolute deviation. For the clean sum subtract true final excess $S_y$. The difference splits into three terms,

$$
\sum_i(A_i/r-1)(B_i^0-h)(I_i-1/2)
+\sum_i(A_i/r-1)(B_i-B_i^0)(I_i-1/2)
+\frac1r\sum_{A_i=1}(B_i-h)(U_i-I_i).
$$

The first and third vanish at exact frequencies. The middle term has absolute value at most $K\kappa n/2$. Refusals add between zero and $M\delta n/g$. Certify if $T_y+K\kappa n/2\le0$ for every group. The change allowance is used twice, once for possible downward bias in any alternative and once for upward bias on plan.

### A matching pair

Use eligible units. Put $x=K\kappa$, $t=\delta/g$. In the plan each group has mass $1/4$ and loss mass $.025$. In the alternative transfer group mass $t$ from group 1 to 0 and transfer final loss mass $x+t$ in the same direction. Group 0 excess is $-G+x+Mt$. Let the vector of signed changes in loss mass after the draw be

$$
d=(\kappa/2,-\kappa/2,0,0)
$$

on plan and its negative in the alternative. Given final loss masses $b$, start with reference losses $b-d$ using the applicable signed vector. Apply all changes to selected cases. Selected final losses are $r(b-d)+d$. In units divided by $r$ these are $b+Kd$. Thus selected loss masses differ only by a transfer $t$ in normalized units. Selected good masses agree because group masses also changed by $t$. Public selected and unselected loss totals agree.

Near the boundary these changes are feasible. In either world each selected loss mass divided by $r$ lies between $.025-x/2-t$ and $.025+x/2+t$. Since $x+t\le G/M$ at the boundary, both loss and good masses have room for a small increase. The reference tables are nonnegative as well. [Retaining the common mass](selection.md#common-benchmark) of the two proposal laws and declining the rest needs exactly $gt=\delta$ refusals among contacts. This gives coincident observations and zero alternative excess at equality, then positive excess just beyond it. For larger allowances use the same smaller witness within the permitted bounds. At $\delta=0$ increase $\kappa$ alone. The examples assert exact frequency sharpness. They do not treat a realized finite quota as exactly representative.

## A finite prefix test

The first and third terms in the decomposition have two-sided exponential moment bounds. A centered variable of range width $w$ has log moment generating function at most $\lambda^2w^2/8$. Its second derivative is a variance under exponential tilting, at most $w^2/4$, and value and first derivative vanish at zero. For the first term compare uniform sampling without replacement with independent sampling with replacement by the [symmetric mean inequality](monitor.md#a-product-with-a-known-direction) on the exponentials. The population values $(B_i^0-h)(I_i-1/2)$ have range width at most $M$. Sample $rn$ and scale by $1/r$. For the third term condition on the realized selection and final outcomes. Each of the $rn$ independent contributions has width at most $M/(gr)$. Iterated expectation gives the combined log moment bound $\lambda^2 n C$, with

$$
C=\frac{M^2}{8r}(1+1/g^2).
$$

This argument applies batch by batch under feedback. For each $\lambda=2^{-j}$, $j=0,\ldots,24$, the exponential of either signed cumulative noise times $\lambda$ minus $\lambda^2 n C$ is a nonnegative supermartingale starting at one. Use the negative direction for soundness. Except with probability .05, simultaneously over groups and all prefixes,

$$
S_y\le T_y+\frac K2\lfloor\kappa n\rfloor+
\min_j\left[\frac{\log(80(j+1)(j+2))}{\lambda}+\lambda n C\right].
$$

For power choose a single level in advance and use the positive direction with threshold 80 per group. Write $\Delta=G-K\kappa-M\delta/g$. With probability at least .95, every prefix satisfying the slack, change and refusal premises passes once

$$
n\ \ge\ \frac{\log(80(j+1)(j+2))+\log80}{\lambda(\Delta-2C\lambda)}
$$

for a positive denominator. With zero refusals the calculator gives sufficient counts of 2,064,995 at zero changes, 5,510,887 at $\kappa=.0005$, and 27,681,764 at $\kappa=.001$. Round to a compatible batch endpoint. The broad range bound is conservative even at zero changes. When the original order of moves is enforceable, the [earlier product test](power.md) is much cheaper in this benchmark.

Run `python -I -B recognition.py 1/2000 stream.jsonl` for the separate bounded-change protocol. Each UTF-8 line gives total eligible count divisible by ten, final losses, and reports split by final flag. For example,

```json
{"n":20,"losses":3,"bad":{"0011/?":1},"good":{"0101/1":1}}
```

The quota applies across the batch before final outcomes, never separately inside these two report tables. The command without arguments checks the paired populations and prints bounds. All assumptions on upstream integrity remain external. In particular this extension does not cover simultaneous changes in private group, register membership or the response-generation rule.
