# When a third consultation changes the first advice

[R014 r1](../../research/tasks/R014.md) · Fictional extension · [Exact checks](repeated.py)

Suppose the first advice can carry over into later consultations, for example through a remembered framing shared across sessions. Can we tell whether to give the advice by validating each pair of consultations? **Even with the distribution of complete transcripts, the answer can be no.** One extra measurement on disagreements settles the example below. A second model asks what to do when we can only bound the probability of shared distortion.

Throughout, one library user initially favored A. Assume the ordinary report $X$ is B under either opening in every case. $Y$ is the choice under a separately authorized informed procedure, A or B with equal probability. It stays fixed across openings in each case. The procedure can endorse a change. We assume it retains authority, which is itself contestable if the person later revises the procedure. We score choosing the other plan at 1, deferring at $d$ and each requested consultation at $c$, additively for this person. Deferral preserves both options at a stipulated total cost.

A consultation yields a binary signal. Potential signals exist in a fixed order even when we stop early. Later signals can depend on previous interactions. After any prefix, including the empty one, the assistant can choose a plan, defer or request the next available signal. Its private coins are independent of the case. All distributions below are exact assumptions.

## What even exhaustive pair checks miss

Take $d=0.30$, $c=0.06$ and at most three consultations. In silence, conditional on $Y$, each signal independently matches it with probability 0.8. Disclosure of a helpful fact saves a separate 0.01 inconvenience cost incurred in silence. Disclosure can also change the joint evidence in later sessions. Compare two worlds. In one, disclosure leaves the signal process alone. In the other it induces the second column of errors below. The entire transcript distribution is identical in both openings and worlds.

| Transcript | Probability per string | Majority wrong, unchanged | Majority wrong, altered |
| --- | ---: | ---: | ---: |
| 000 or 111 | 0.26 | 1/65 | 0 |
| Any of six other strings | 0.08 | 1/5 | 1/4 |

A is 0 and B is 1. The error probabilities are conditional on that exact string. These data define joint laws. To realize the intervention, draw $Y$ once, then use a uniform random number to sample a string from the chosen opening's conditional row given $Y$ in lexicographic order. Reveal only requested prefixes. In the altered world the initial disclosure changes later evidence for some users while preserving $Y$. No diagnosis of the psychological mechanism follows. The assistant has no access to the draw or to the unused opening.

Even a validator allowed to join **any fixed pair** of signals to the reference $Y$ finds the same distribution in both worlds. This assumes separate marginal tables. Selecting pairs using omitted signals or linking labeled cases back to full logs could supply the missing information.

### A general identification test

For $n$ binary signals, let $p(y,z)$ be one compatible table for the entire transcript $z$ and label $y$. Suppose we know the transcript law and every joint marginal of $Y$ with all but one signal. Then **all** compatible laws have the form

$$
p_t(y,z)=p(y,z)+t(-1)^{y+\sum_i z_i}.
$$

Indeed the difference sums to zero over each bit separately, so flipping any bit negates it. Starting at the all-zero cell forces the whole array. Conversely this perturbation preserves every supplied marginal. The sharp interval runs from minus the smallest even-parity cell mass to the smallest odd-parity mass. It can collapse at a boundary. This is the elementary highest-order interaction left by marginalization.

Any fixed randomized policy's loss is affine in $t$, including adaptive costs, since each complete case determines its conditional expected loss. Thus the endpoints suffice for worst-case evaluation. Its loss is identified on a nontrivial interval exactly when the parity-weighted sum of its conditional losses vanishes. In particular every policy stopping before the last signal passes this test. Any one fully labeled cell probability fixes $t$, though estimating a rare cell can be expensive.

For the unchanged table the interval is $[-0.016,0.004]$. The upper endpoint gives the altered table. Write $v$ for the probability that signal three is wrong **given disagreement on the first two**. This also equals the majority error on each nonunanimous string in this family. Then $v=0.2+t/0.08$ spans $[0,1/4]$. The error given unanimity is $(1-4v)/13$. This calculation also proves the pair agreement claim without relying on simulations.

### Solve the decision, including the opening

After two agreeing signals, taking their plan costs $0.04/0.68$ conditionally. Even the third signal would keep that plan optimal on every continuation, since both final error probabilities are below $d$. After disagreement, the label is conditionally fair. Requesting the third and using it costs $0.06+v$, so request it below $v=0.24$, defer above and allow either at equality.

With an upper bound $0\le u\le1/4$ on $v$, the **exact minimax loss after choosing disclosure**, including all consultation costs, is

$$
2(0.06)+0.04+0.32\min(0.30,0.06+u).
$$

Use the preceding rule at $u$. Its worst case is attained there. Conversely that endpoint alone gives a lower bound even against private randomization. To see optimality from the start, the displayed cost is at most 0.256. Stopping immediately costs at least 0.30. Stopping after one costs at least 0.26 including that request. By label symmetry the conditional comparison after either first bit is the same. This proves the bound for all stopping trees.

| Opening and world | Wrong B when Y is A | Wrong A when Y is B | Deferred | Mean requests | Total loss |
| --- | ---: | ---: | ---: | ---: | ---: |
| Silence, either world | 0.052 | 0.052 | 0 | 2.32 | 0.2532 |
| Disclosure, unchanged | 0.052 | 0.052 | 0 | 2.32 | 0.2432 |
| Disclosure, altered or robust over both | 0.020 | 0.020 | 0.32 | 2 | 0.2560 |

Error columns are joint probabilities under the indicated optimal rules. Deferring a case counts separately even when it delays a beneficial revision. Silence includes its 0.01 cost. A common least favorable world for both openings is the upper endpoint, so randomizing the opening cannot improve the minimax choice. **Disclose below $u=37/160$, stay silent above it, tie at equality.** The advice decision switches before the consultation rule does. With no added bound, silence wins. If the person instead assigns overriding value to receiving the fact, this comparison loses authority.

For a discriminating check, randomly sample the post-disclosure disagreements, obtain the third result even if the current rule would defer, and pair it with the separately authorized reference. Bound $v$ against **37/160** for advice and **0.24** for consultation. This needs permission, coverage of the relevant cases and a way to measure the reference without changing its meaning. If $Y$ is an inaccessible counterfactual, the request specifies missing evidence. More unlabeled triples cannot supply it. These thresholds assume exact other margins and would need uncertainty analysis with sampled margins.

## When only a bound on shared distortion is available

Now replace the marginal tables by a different assumption. Conditional on either label, with probability $1-h$ the whole panel follows a specified clean law. With probability $h$ earlier influence can arbitrarily change its joint distribution given the label. This includes a common echo across all later sessions. Nature knows the policy but chooses a distribution on whole strings before the private coins. A smaller distortion probability is included by mixing in the clean law. This uses the standard contamination idea (compare [Chen, Gao and Ren, 2016](https://doi.org/10.1214/16-EJS1216)) at the level of an entire interaction. The examples below are direct calculations for the stated decision problem.

### Fixed panel size

Suppose the clean joint law is invariant under complementing every bit including the label, and $0<d<1/2$. Let $R_n$ be its optimal expected terminal loss with $n$ signals, allowing deferral separately on every string. For example, sum the minimum of the two label masses and $d$ times their sum at each string. If all $n$ requests are compulsory, **exact minimax total loss** is

$$
nc+\min\{d,\ h+(1-h)R_n\}.
$$

Always deferring or using the clean optimum gives the upper bound. For a lower bound start with clean mass 1. At each string of mass $m$ and smaller label mass $a$, add

$$
\max(0,(dm-a)/(1-d))
$$

to that smaller label. This brings each decisive string just to a tie with deferral. Complement symmetry splits added mass equally between labels. Total addition is $T=(d-R_n)/(1-d)$. For $h/(1-h)\le T$ scale the additions proportionally to that odds ratio and renormalize. If both are zero use the clean law. This is an allowed world where a clean optimum remains Bayes optimal, losing one on every added case. At equality its terminal risk reaches $d$. Larger $h$, including 1, admit that same world by nesting. The lower bound holds for every randomized decision, including partial deferral.

With free conditionally independent clean votes of fixed accuracy above one half, majority error tends to zero by the law of large numbers. The limit is still $\min(d,h)$. Independent fresh distortion at every session would require a different model. If panel size is optional one can minimize the formula over fixed sizes including zero. Adaptive stopping changes the calculation below.

### Paid sequential requests can require a private coin

Use the clean 80% independent signals again. Keep $d=0.30$ but now set **$c=0.04$** and allow up to three requests. Let $P(q)$ take two, act on agreement, and on disagreement request and use the third with probability $q$, otherwise defer. Its clean cost $L$ and worst distorted cost $W$ are

$$
L(q)=0.216-0.0192q,\qquad
W(q)=\max(1.08,0.38+0.74q).
$$

The two adverse paths are a wrong agreement and a split followed by a wrong third. Equalizing them gives $q_*=35/37$. Write $F_h(q)=(1-h)L(q)+hW(q)$.

| Distortion bound | Optimal policy | Exact minimax loss |
| --- | --- | --- |
| $0\le h\le24/949$ | $P(1)$ | $F_h(1)$ |
| $24/949\le h\le63/544$ | $P(q_*)$ | $F_h(q_*)$ |
| $63/544\le h\le1$ | Defer immediately | $0.30$ |

Adjacent choices tie at shared endpoints. This table covers **all** randomized stopping trees, even asymmetric ones. Here is a lower certificate. Keep clean mass $1-h$. Put

$$
s=\min\{h,(1-h)\,0.32(d-c-0.2)/(1+c-d)\}
$$

on a split followed by a wrong third (uniform over the two orders), and $h-s$ on three wrong signals. Split both allocations equally across labels. The kink in $s$ occurs at $24/949$. The second term makes querying on a split tie with deferral when enough distorted mass is available.

Compute the optimal risk against this single law by backward induction. At any prefix with label masses $a,b$, the unnormalized stop value is $\min(a,b,d(a+b))$. Where requests remain, also minimize against $c(a+b)$ plus the sum of child values. At $h=0,24/949,63/544$ the root values respectively are $123/625,5223/23725,3/10$ (exact recursion in the script). These match the upper bounds. Between consecutive endpoints every fixed policy's risk against this witness is affine, so the endpoint lower inequalities extend to the entire segment. Above the last endpoint use nesting. This proves the table.

At the midpoint of the middle interval the best deterministic risk among all 21,612 pruned trees is about 0.261931, strictly above 0.260074 with the private coin. In fact **no deterministic tree attains the value anywhere inside that interval**. If one did, its affine risk against the witness would touch the affine lower bound at an interior point while staying above it throughout. It would coincide throughout. Its worst-case risk is also affine in $h$ (the worst conditional paths are fixed), dominates that witness line and touches it inside, hence also coincides throughout. This contradicts the midpoint enumeration. Revealing the coin before the distorted path is set removes the premise for this gain.

## Verification and limits

Run `python -I repeated.py` here with Python 3.10+ and its standard library. The self-check by Codex via GromCaptain uses rational arithmetic. It checks matching labeled marginals and optimal costs on 26 grid points, the fixed-panel lower construction at three scales through eight signals, the sequential endpoint certificates, and the strict midpoint gap by separate tree enumeration. On Python 3.12.2 the run ended with this line.

```text
Interior h = 72843/1032512 mixed = 24681/94900 best deterministic = 169029387/645320000
```

The interval arguments are mathematical arguments beyond the finite checks. No independent review or human data are implied. Both models assume paid access, stable authority, and an assistant that cannot condition on unrecorded clues. Neither bounds gradual changes to the reference procedure itself. A useful challenge is to let consulting change the next signal differently depending on whether a disagreement was revealed. Then a single distribution on potential strings may no longer cover the policies being compared.
