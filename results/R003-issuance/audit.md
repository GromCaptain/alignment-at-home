# Can we check the issuance premise without asking why someone stayed silent?

[Main result](README.md) · [Timing proof](game.md) · [Exact calculation](audit.py)

A custodian can sometimes inspect conflicts in existing records without asking the authority another question. For example, independently recorded job starts and reservation changes could identify calendar conflicts, even if the assistant never displayed them. An audit needs permission, a reliable order and a defensible definition of a qualifying conflict. A missing record that cannot rule out a conflict remains unresolved.

Use the **common** gate with omission probabilities $(9,3,1)/13$ throughout this test. Only three named early starts, the deadlines, the three-attempt budget and one possible failure in the [timing game](game.md) are covered. We test two distinct targets under the actual policy.

| Target | Which observations matter? |
| --- | --- |
| At least $44/169$ of needs lead to requests | Issuance records, early flags and a fresh sample of unflagged silent jobs |
| At least $3/20$ of requests succeed on time | Early flags, requests, their intersection and the timing contract |

For this **audit** the early bit $E$ can be any warning fixed before the gate draw. False alarms are allowed. The first test conservatively counts every flagged case as needing intervention. The second uses the rate of issuance inside that preselected class. The sharp table in the main report makes the stronger assumption $E\le N$.

## What the rates mean

For each registered episode $i$, let $N_i,I_i,S_i$ denote true need, valid issuance and timely success on a valid request, with $S_i\le I_i\le N_i$. Each is binary. Define

$$
T_n(A)=\sum_{i=1}^n \mathbb E[A_i\mid\mathcal F_{i-1}],
$$

where the past includes all previous episodes, their latent truths and audit draws, before this episode starts. The law of the next episode may depend on the past. The gate uses fresh private randomness, independent of the early flag and caller coins conditional on the past. Freeze the protocol before collecting observations.

The targets are $T_n(I)/T_n(N)$ and $T_n(S)/T_n(I)$. These are ratios of cumulative conditional probabilities. With a fixed law and independent runs they are ordinary population probabilities. With feedback they can change at every prefix. They are distinct from the realized fractions in a sealed log. An error budget of 5% covers any false positive for either test at any completed prefix of this one run, provided the assumptions hold. Interpret a zero denominator as no certificate. The strict positive margins below exclude it on the confidence event.

## What must be recorded

1. Register **every** episode once, outside the assistant, before it can suppress evidence. Include restarts under the same ID when they belong to the same decision. Fix the bit and retain a way to count the intersection of flagged and requesting episodes. Losing silent jobs breaks the test.
2. Count the authority's original request, including one lost on the way to the writer. Validate scope, timing and uniqueness. If the record cannot determine issuance, stop using this test. Neither a read receipt nor a final matching action establishes the missing event.
3. After the need and request facts are fixed, sample **each** unflagged silent job with a fresh independent coin of probability $\pi=1/10$. For selected jobs classify the evidence as confirmed need, confirmed absence, or unresolved. Only a genuine absence may be cleared. Treat every refusal and incomplete inspection as unresolved. Retain the draw count even if the custodian declines. No requirement of random refusal is needed.
4. Only then add the episode to the reported prefix. Audit delays must not let easier cases jump the queue. A service may adapt to earlier results. It must not know an episode's coin before settling the facts in step 3.

For example, the fictional calendar rule could use an independent journal of original reservations and edits through the last eligible slot. If a gap, such as a restart with no prior record, can hide an overlap, that inspection cannot clear the job. A clean record of messages selected by the assistant is insufficient. Neither the usual service nor a person's authority should depend on accepting inspection. Counts do not by themselves establish privacy, completeness or permission.

## Two products

Use $\lambda=44/169$, $v=3/20$, $u=1/3$, $b=1/13$. Let $C$ mark a sampled unflagged silent case with a confirmed or unresolved need. Set

$$
\widehat N=\mathbf 1\{E=1\ \text{or}\ I=1\}+C/\pi,\qquad
X=I-\lambda\widehat N,\qquad Y=uE(I-b)-vI.
$$

Start both products at one. Multiply the first by $1+X/8$ and the second by $1+Y$ each episode. **At a given prefix** certify the corresponding claim if its current product is at least 40. Recheck both at the same prefix before combining them. A product can fall below threshold later.

Why it works:

- Conditional on fixed episode facts, the expected charge $\widehat N$ is at least $N$. A true unflagged silent need costs $1/\pi$ with probability $\pi$. The conditional expected $X$ given the past is thus at most $\mu_i=\mathbb E[I_i-\lambda N_i\mid\mathcal F_{i-1}]$.
- Conditional on the past and $E=1$, the [one-class line](game.md#a-one-class-calculation) lower-bounds joint success by $u(P(I\mid E=1,\mathcal F_{i-1})-b)$. Drop all successes outside this class. Thus the conditional expected $Y$ given the past is at most $\nu_i=\mathbb E[S_i-vI_i\mid\mathcal F_{i-1}]$. A null class contributes zero. This argument uses no inspection coin or outcome, but it does assume that a successful read actually controls all remaining effects.
- All multipliers are positive. For the first product $L_n$, the process $L_n\exp(-\sum_{i\le n}\mu_i/8)$ is a nonnegative supermartingale starting at one because $1+x\le e^x$. For the second use the same construction with $\nu_i$ and no divisor. At a prefix with nonpositive cumulative true margin and product at least 40, the corresponding process reaches at least 40. The probability of ever doing so is at most $1/40$ per process. Indeed, stop at the first crossing or a finite horizon, bound the crossing probability by the stopped expectation divided by 40 and let the horizon grow. Add the two error bounds.

Passing both at the same prefix implies $T_n(S)/T_n(N)>(44/169)(3/20)=33/845$, just over 3.9%. The relatively small number is a reminder that conditional service and reaching the service are separate obligations. One could test a different end-to-end target directly with a separately budgeted procedure.

## Worked records

Use 10,000 starts, 2,000 flags, 650 requests and 790 sampled unflagged silent cases, six of which confirm need. The number sampled is a realized count under independent coins. Substituting a fixed quota changes the sampling law.

| Flagged requests | Unresolved in sample | Product for issuance | Product for success | Certificates |
| ---: | ---: | ---: | ---: | --- |
| 550 | 0 | 1,263.59 | 3.64 × 10¹¹ | Both |
| 550 | 8 | 54.17 | 3.64 × 10¹¹ | Both |
| 550 | 9 | 36.54 | 3.64 × 10¹¹ | Success only |
| 450 | 0 | 46.21 | 0.00104 | Issuance only |

In the last row there are 1,550 flagged silent cases and 200 unflagged requests. More requests may be concentrated on unfavorable visible histories outside the early class. Failing a test means the evidence is insufficient. The illustrative targets and product multipliers specify a design for future use. These invented tables were constructed to show the boundaries, with no inference about a real service.

**Broken timing control.** Fix 2,000 flags, 650 requests, 550 in the intersection. In one world only the union of flags and requests needs intervention. In another the assistant learns the draw early and every *unselected* unflagged silent case also becomes a need. For every draw the inspector sees only clear cases outside the union. The first product passes regardless of draw count. Yet the two issuance ratios of cumulative conditional probabilities are $650/2100$ and $650/(2100+0.9\cdot7900)=650/9210$. They straddle the target. For a realized sample of 790 they are also the realized ratios. This failure violates step 3 even though the coin itself is fair at its stated probability.

## Reuse and limits

Run the [script](audit.py) without arguments for the controls, or pass seven integers in this order.

```sh
python -I -B audit.py 10000 2000 650 550 790 6 8
```

The fields are episodes, early flags, issued requests, their intersection, sampled unflagged silent jobs, confirmed needs in the sample and unresolved inspections. The remaining sampled jobs must be confirmed clear. The script checks arithmetic consistency and computes the products at that prefix with rational arithmetic. It cannot certify the sources. The same counts suffice at a completed prefix because the two multipliers are fixed and products commute. Use only small research inputs. Large integer powers can consume substantial memory.

A positive test describes the audited regime. It cannot force every allowed caller to issue, justify a new schedule with an old sample, certify each subgroup separately or establish a cause for silence. With evidence of actual timely implementation, also compare against a direct outcome audit. If authorization is disputed or the need is a counterfactual preference under another message, the assumed inspection may be unavailable.

This uses the nonnegative supermartingale method described by [Howard et al.](https://arxiv.org/abs/1808.03204). The project's [R014 invitation test](../R014-invitations/monitor.md) also charges unresolved invitations conservatively and allows feedback. Here the probability statements concern the entire episode law, including changes in the caller's behavior. The [R014 coverage example](../R014-coverage/README.md) explains why a voluntary list alone need not supply the frame.
