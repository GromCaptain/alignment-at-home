# What if the adviser learns which pair will be checked?

[Score design](score.md) · [Policy and loss](frontier.md) · [Exact checks](leak.py)

For MIX at the largest pair-only scale $8/9$, **even the best design can overstate expected gain by $719/1800$ per exposed case**. Choosing the mode probabilities carefully matters. Reducing the scale can help, at a cost in the range of the decoded observation. Even with arbitrarily small positive scale the sharp floor is $4/13$.

Here exposure means the adviser knows the audit mode and $Y$ before it can determine both $X,S$. The mode draw remains independent of the arbitrary fixed $Y$. We assess the difference between decoded score and **actual gain on the resulting case**, averaged over that draw. The adviser may choose a different pair for each mode. We impose no additional restrictions on those choices, such as preserving a known population table. The decision lottery itself stays private and independent. This stress test addresses one-sided bias in expectation. Sampling uncertainty is separate.

## The choice at maximum scale

Use modes XS, XY, SY with probabilities $(5,11,29)/45$. Read columns in binary order within each pair. The last column gives the divisor for that row's raw entries.

| Mode | 00 | 01 | 10 | 11 | Divide by |
| --- | ---: | ---: | ---: | ---: | ---: |
| XS | 5 | 0 | 0 | 5 | 5 |
| XY | 2 | 11 | 11 | 0 | 11 |
| SY | 29 | 0 | 14 | 25 | 29 |

Subtract $32/45$ from the resulting score and divide by $8/9$. If the case is fixed before the mode is known, this recovers gain in expectation at each triple. Under exposure the maximum overstatement occurs at $Y=1$. The adverse $(X,S)$ choices are 00 in the first two modes and 11 in the third.

If exposure is independent of mode and occurs on at most a fraction $f$ of draws, with no information about mode on the rest and the stated mode law in both parts conditional on $Y$, subtract $f\cdot719/1800$ from expected decoded gain for a lower bound. This penalty is sharp for unrestricted cases. It equals the nominal gain margin 0.015 at $f=27/719$ (about 3.76%). This comparison gives the size of the penalty. Simultaneously requiring the nominal population constraints could weaken the adverse example. Selective disclosure that itself signals the mode even when no message arrives needs a different analysis.

## Proof for all designs

Let the positive scale be $40/t$, and write $G=40g$ for MIX gain in integer units. In XSY order its values are

```text
4  -16  -16  4   8  -32  -2  -2
```

With mode probabilities $a,b,k$ multiply each score table by its probability and $t$, obtaining $U,V,W$ in $[0,ta],[0,tb],[0,tk]$ respectively. The pointwise score requirement is

$$
U_{xs}+V_{xy}+W_{sy}=I+G_{xsy},
$$

where the intercept is $I/t$. We may pool multiple variants of one mode by averaging, since an exposed adviser could always ignore which variant was drawn. A constant observation can also be folded into one mode.

The contrast with coefficients $(1,0,-1,0,1,-2,1,0)$ has value 90. Its left side is

$$
U_{00}+U_{11}-U_{01}-U_{10}
+2(V_{10}-V_{11})+2(W_{00}-W_{01})\le2t.
$$

Thus $t\ge45$. At equality all indicated entries saturate their bounds. Taking mixed differences in XS and XY gives 10 and $-20$ respectively, and the 101 cell fixes $I=32$. Substitution leaves exactly this family, where $B=45b$ and $K=40-B$.

| Table | Entries | Upper bound |
| --- | --- | ---: |
| U | 5, 0, 0, 5 | 5 |
| V | $B-9,11,B,0$ | $B$ |
| W | $K,0,25-B,25$ | $K$ |

The bounds are equivalent to $11\le B\le15$. For a fixed label, maximize separately over the four possible XS choices in each mode. In units of $1/40$ subtract the probability times $G$ from that mode's table entry, sum the three maxima, then subtract $I$. At label 0 the choices 11, 11, 00 attain $15-6k$. At label 1 the choices 00, 00, 11 attain $25-14k$. These comparisons are affine in $B$ and can be checked at both endpoints. Both losses decrease with $k$, and the second is larger. Hence $B=11$ is best even if label prevalence is known. The other endpoint gives worst bias $31/72$.

### Can reducing the scale remove the bias?

Write $L=W_{00}-W_{10}$. The mixed difference in SY is 40, so $W_{11}-W_{01}=40-L$. Three choices give lower bounds valid for **every** design. To verify the first, start from triple 110 in every mode, which has zero expected bias. Changing the SY case to 000 increases its table entry by $L$ and its true integer gain by 6. The other rows start from 001.

| Y | XS choices in mode order | Bias in units of $1/40$ |
| --- | --- | ---: |
| 0 | 11, 11, 00 | $L-6k$ |
| 1 | 00, 00, 11 | $40-L-14k$ |
| 1 | 00, 00, 10 | $16k$ |

The maximum is at least the larger of $20-10k$ (average of the first two) and $16k$. Their intersection at $k=10/13$ gives the universal floor $4/13$ after dividing by 40. Reaching it requires $L=220/13$.

Four capacity inequalities suffice for the rest. Comparing 110 to 100 gives $U_{11}-U_{10}=L-10$, so $ta\ge L-10$. The XY mixed difference gives $tb\ge10$. Comparing 100 to 101 gives $tb+tk\ge40$. Comparing 001 to 101 gives $ta+tb\ge16$. Thus

$$
L\le t-30,\qquad k\le1-\max(16,L)/t.
$$

In particular attaining the floor needs $t\ge220/3$, i.e. scale at most $6/11$.

### Exact tradeoff

For $45\le t\le220/3$ set

$$
L=\min(t-30,16t/(t-4)),\qquad k=1-\max(16,L)/t.
$$

The minimum possible worst bias is **$(40-L-14k)/40$** at these values. For larger $t$ use the design at $220/3$, multiplying scores and intercept by $(220/3)/t$. This preserves decoded observations and attains $4/13$.

To see the lower bound on the stated interval, first substitute the upper bound on $k$ in the first two adverse rows. The resulting first expression is increasing in $L$, the second decreasing. They cross at $16t/(t-4)$. If the crossing exceeds $t-30$, minimize their maximum over the relaxed domain by taking $L=t-30$. This yields the displayed bound.

For attainment put $D=\min(6,t-40)$ and $E=12-2D$. Use $I=32$ and

| Table | Entries | Probability |
| --- | --- | --- |
| U | $D,D+L-20,0,L-10$ | $a=(L-10)/t$ |
| V | $E,16-D,16-D,0$ | $b=(16-D)/t$ |
| W | $36-D-E,0,36-D-E-L,40-L$ | $k$ |

Divide each row by $t$ times its probability. Direct substitution gives the pointwise identity. For $45\le t\le46$, $L=t-30$ and $tk=t-16$. For the rest, $16\le L<18$ and $tk=t-L\ge30$. These bounds verify the score ranges.

The first two adverse rows maximize separately at their respective labels. Here are details for checking the comparisons. We have $a\le8/45$, $b\le11/45$, $k\le10/13$ and $L\le20-4k$. In XS mode the only additional inequalities needed are $D\le L-10$ and $D+14a\ge L-10$. They follow by equality of $D$ and $L-10$ through 46, then by $L-16\le4L/t\le14a$. In XY mode use $4+D\ge14b$ and $16-D\ge16b$. In SY mode use $L\ge20k$ (through 46 use $k\le30/46$, then $L\ge16$) and $40-L\ge30k$. The second adverse row dominates the first by $L\le20-4k$, completing the proof.

The range bound for a decoded observation grows from $9/8$ at maximum scale to $11/6$ at the first scale attaining the bias floor. A smaller exposure penalty can therefore cost precision. Keeping the mode private remains valuable throughout.

## Check

Run `python -I leak.py` with Python 3.10+ and its standard library. The self-check by Codex via GromCaptain reconstructs gain from the policy, enumerates all 64 deterministic responses per label at tested designs, checks the maximum-scale family and tests the curve with exact fractions including points on both sides of its bends. On Python 3.12.2 the five printed minima were $719/1800$, $171/460$, $31/92$, $4/13$ and $4/13$. Randomized adverse responses cannot exceed a deterministic maximum. Grid tests supplement the interval proof. All cases are fictional.
