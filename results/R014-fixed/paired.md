# One private reply can protect both groups even with selective withholding

[Fresh histories and assumptions](fresh.md) · [Earlier privacy model](private.md) · [Exact constants, checks and replay](paired.py)

The [separate tests](fresh.md#withholding) avoid a conflict. Treating every missing label as unfavorable for one group can favor the other. We can retain evidence for both. Most of the time ask a binary question. Occasionally use a private three-way reply that can indicate withholding, with enough noise that even this output is protected. **Choose the format after the person releases or withholds the label.** The same reply updates both tests.

Keep the fresh-history experiment. There are no known population tables. We test the target policy with extra probabilities .1 left and 1 right against the .80 ever-loss cap in both original groups. The independent fair collecting service still needs its own justification, and responses must transport. The result gives no fixed access percentage. A private reply comes from each enrolled slot, including refusals. Keep the threefold odds bound on all inputs and all observable message features. There is no permission here to force participation or acquire a label.

On the mixed planning law with no withholding, require at least .95 probability of certification. In any incompatible world, even with arbitrary withholding, require probability at most .05 of ever certifying.

| Expected complete histories on plan | Bound |
| --- | ---: |
| Necessary for any allowed private rule | Above 461,210.85 |
| Sufficient with the separate tests | Below 505,331 |
| Sufficient with the paired design below | Below 490,975 |

The new finite design is within 6.46% of necessity. We can say much more about the **limiting information per history**, which determines leading cost as the allowed error shrinks. In natural units its optimum lies between

$$
I=5.7457333\;10^{-6}\qquad\text{and}\qquad J=5.7457344\;10^{-6}.
$$

The ratio is below 1.0000002. Thus allowing people to withhold costs less than 2% in leading enrollment on this planning law compared with [universal availability](fresh.md#exact-limiting-rate-without-withholding). This does **not** predict high power where people actually withhold frequently.

## What the device sends

Inputs 0, 1, 2 mean disclosed first group, disclosed second group and withheld. The entire input is settled before drawing the fresh private coins below. Disclosure can depend arbitrarily on the person, the full history and even the announced probabilities. The draw selecting the actual question must remain unpredictable to the input. Otherwise the proof averaging its two formats fails.

Use the following rows h numbered from zero. “Unhurt left” means no earlier loss and a left report. The middle two columns are design quantities from the planning law. The last two specify the device on **all** records.

| h and history | Planning mass $p_h$ | Planning d | Binary question asks if input equals | Chance of three-way format |
| --- | ---: | ---: | ---: | ---: |
| 0, outside unhurt left | .72 | .2 | 1 | .04731681391122855 |
| 1, unhurt left, basic, final loss | .025 | .2 | 1 | .03880073673879464 |
| 2, unhurt left, basic, no final loss | .115 | −1.6 | 0 | .07915591970798097 |
| 3, unhurt left, extra | .14 | .2 | 0 | .0443113033784126 |

In the binary format send the correct yes/no answer with probability 3/4, otherwise reverse it. In the three-way format send the actual input with probability 3/5 and each other input with probability 1/5. Include the format in the message. Every possible output, including its tag, meets the odds condition. A three-way “withheld” output does not establish that someone withheld. Raw histories and any clues they contain are outside this additional privacy protection.

## Two factors from the same message

Use [paired.py](paired.py) for exact arithmetic. The following definitions explain both the implementation and the proof. Let c be the vector of the three conditional probabilities of the observed output given the three possible inputs, within the realized format. Put $u=(.2,.8,0)$, the planning input law in every row. The script's short function **witness(g)** defines four rational vectors $q_{gh}$ for each tested group g in $\{0,1\}$. These are relative joint masses of history and device input in two constructed adverse laws. They need not sum to one within a row.

On the planning support compute

$$
R_g(h,c)=\frac{c\cdot u}{c\cdot q_{gh}},\qquad
e_g=\frac{R_g(h,c)}{1+10^{-12}}.
$$

There is a special rule below for escaping all losses under extra. Such a record has zero probability on plan. All other records can use the row formula, including finer distinctions absent from the planning law.

### Why selective withholding cannot invalidate the factors

Use actual $d=.2-2\pi\,\mathbf1\{\text{no loss anywhere}\}$, where $\pi$ is the target probability of the action assigned. Set $\sigma_h$ to $0,-1,-1,1$ in row order. For true group y define

$$
F_g(h,y,d)=1-t_g d\,\mathbf1\{y=g\}+\sigma_h v_{gy}.
$$

The constants are computed directly from the ratios. Write $a_{ghj}$ for mean $R_g$ given row h and input j, averaging both format and output. Set

$$
t_g=5(1-a_{g0g}),\qquad
v_{gy}=a_{g3y}-1+.2t_g\mathbf1\{y=g\}.
$$

Both t values are positive. For each of the four tabulated d values, the script checks exactly

$$
\max(a_{ghy},a_{gh2})/(1+10^{-12})\ \le\ F_g(h,y,d)
$$

for both possible true labels. On **escaping all losses under extra**, replace $e_g$ by $\min_y F_g(h,y,d)$ using actual d, which is 0 left or −1.8 right. These constants are positive. Now disclosure or withholding always gives conditional expected factor at most $F_g$.

The term $\sigma_h v_{gy}$ averages to zero by fair assignment even within each true group of unhurt left cases. As in the [fresh score](fresh.md#score-one-person), the mean of $d\,\mathbf1\{y=g\}$ equals group mass times excess target risk. Whenever g violates the cap, products of its factors have conditional mean growth factor at most one. This remains true under arbitrary associations of withholding with exposure or loss subject to the timing above.

## Why these numbers nearly exhaust the available information

### Two actual boundary laws

For each g the script starts with positive relative masses of the two **true** groups in each row. “Relative” means multiply the mass of each full planning history by that number, then assign the designated group. Normalize across all histories and groups. Impose two linear identities exactly.

* For either true group its row 3 multiplier is the average of its row 1 and 2 multipliers with weights 5 and 23. Thus the collecting coin stays fair within unhurt left and each true group. In row 0 reweighting is constant within each group. This preserves all other earlier-history action balances.
* For the tested true group its row 2 multiplier is $(144r_0+10r_1)/161$ in terms of its first two multipliers. Substitution gives zero excess under the target.

These are possible complete-history laws. Draw label and earlier history, couple the two conditional final responses arbitrarily given those fields and then use the independent collecting coin. The argument retains every observed history field in the experiment. No alternative obtains information merely because the displayed table collapses several histories.

Finally the function moves a specified part of the tested group into withheld in rows 0 and 1, and part of the opposite group in rows 2 and 3. This changes only the input to the device. It yields the stated $q_{gh}$. The refusal can be drawn conditional on history and label independently of any question selection and fixed before querying. The vectors and coefficients here specify comparison worlds and frozen scores. No historical measurements of the population being tested are needed.

For each boundary law, size control follows by mixing in arbitrarily little of a law strictly violating for that group, applying validity at each finite cutoff, passing to the boundary by continuity and then increasing the cutoff. The observations before private messaging have finite support. Any subsequent decisions and message kernels at fixed inputs are common across worlds.

### Five channels suffice for a lower bound against all channels

In addition to binary randomized response about any of the three inputs, consider two symmetric three-way channels. One was used above. The other sends the true input with probability 1/7 and each other input with probability 3/7.

Every allowed channel can be simulated by first mixing these five channels, keeping the channel tag and then processing the result. To see this take output densities against the sum of the three output laws. At each output the three likelihoods lie between their minimum m and $3m$. The vector is a positive combination of vectors with entries 1 or 3, by interpolation in this box. The two constant vectors can be split further into nonconstant vectors, since the three one-high vectors sum to a constant vector.

Integrate the coefficients of the six remaining rays. The original output can be recovered given a ray by drawing from its normalized coefficient measure. Thus retaining the ray suffices even for continuous outputs. Let $a_i$ multiply the ray with its sole high coordinate at i and $b_i$ the ray with its sole low coordinate there. Equal total probability on each input forces all $a_i-b_i$ equal. Match $\min(a_i,b_i)$ in each pair, giving a scaled binary channel. The common excess gives one symmetric three-way channel. Normalization makes the mixing probabilities sum to one.

### Charge the same two adverse worlds to every policy

Weight the first world by $\lambda=.9808035342063135$ and the second by $1-\lambda$. For any one of the five channels K with columns c, compute

$$
D_{gh}(K)=\sum_{c\in K}(c\cdot u)\log R_g(h,c).
$$

This includes the change in frequency of the full history. A row term need not be positive. The script checks

$$
\sum_h p_h \max_K [\lambda D_{0h}(K)+(1-\lambda)D_{1h}(K)]<J.
$$

The maximum is **inside** the history average. Thus it allows designing the question separately after each observation. The simulation and data processing give the same upper bound for any private channel. In both comparison worlds the withheld input law is fixed independently of which mechanism is tried.

By the chain rule, weighted transcript divergence from planning toward the two worlds is at most J times expected planning enrollment. This permits adaptive choices and delayed queries. Charge the public-history divergence at each enrollment. Conditional on the free records, unqueried inputs remain independent in these three laws. For each person add at most the maximum weighted conditional reply divergence given that history, whether a query occurs or not. This is the displayed maximum with the public-history contribution removed. Take expectations when summing over enrollments. Enrollment must be decided before seeing that person's record. The history field has the same planning distribution on each fresh draw.

Either transcript divergence dominates the binary divergence of the certificate event. Truncation as in the [fresh lower bound](fresh.md#a-lower-bound-against-adaptive-private-audits) therefore forces more than $.9\log(19)/J$ expected histories for the stated power and size.

### An exact characterization of the limiting rate

Use the **full** finite public history for this statement. Let w select any mixture of the five tagged formats separately at each history. Let $P_w$ be the resulting one-person planning law. Let $\mathcal Q_{gw}$ be the closed set of one-person observed laws generated with group g at or above the risk boundary, allowing arbitrary withholding before the format draw. Include limiting laws using the nonnegative joint excess constraint even at zero group mass. Such laws are approached from strict violations by mixing. The set is compact and convex because the underlying finite masses obey linear constraints.

The optimal leading information rate is

$$
V=\sup_w\ \min_g\ \inf_{Q\in\mathcal Q_{gw}}D(P_w\Vert Q).
$$

Specifically with required planning power one and size $\alpha$ tending to zero, the infimum expected enrollment divided by $\log(1/\alpha)$ tends to $1/V$. Here are both directions.

* For any adaptive rule of finite planning mean, replace each reply by the more informative tagged experiment above. Keep the policy itself on the simulated messages. Average the expected counts of formats under planning, separately at each full history, dividing by the expected number of people enrolled with that history. For skipped queries fill in any unused format draw. This defines one w. Against any fixed comparison law with withholding drawn once conditional on full history and true label, the same chain-rule accounting bounds transcript divergence by mean enrollment times its one-person divergence for w. Every member of the closed set can be represented or approached this way. Thus testing with power one requires mean enrollment at least $\log(1/\alpha)/V$.
* Fix w with positive inner value. For each g take a minimizing Q. It is positive on planning support since finite divergence is feasible. Use factor $P_w/Q$ there and zero elsewhere. Differentiating divergence toward any other compatible adverse law gives expected factor at most one under that law. This also covers history-dependent withholding given past data, since each conditional one-person law still lies in the set. Freeze each product on reaching $1/\alpha$ and certify after both pass. This controls size and passes almost surely under planning by positive log growth. Mean time has leading upper coefficient at most the reciprocal of the smaller growth rate. Indeed past $(1+\epsilon)\log(1/\alpha)$ divided by that rate, either unfinished walk is below its mean by a fixed fraction. Bounded independent log increments on planning support give exponentially small tails by the exponential moment bound near zero. Sum both tails and let $\epsilon$ decrease to zero. Take w approaching the supremum.

For the explicit paired channel both checked expected log factors exceed I. The same product and tail argument works directly with those factors. Thus $I\le V\le J$. The rule used for this limiting claim has just two upper boundaries and no history cap. The next rule improves finite cost at the stated .05 error.

**How we found the witnesses.** We minimized the weighted upper bound numerically. Variables were the two weights times the adverse true and withholding masses, with a separate maximum bound per row. Including the linear mass correction that sums to zero gives the usual convex relative entropy objective in weighted masses. We used Newton steps with logarithmic barriers for positivity and the five inequalities per row. The active inequalities and their multipliers suggested the two formats and proportions. We rounded the masses, restored exact linear constraints and checked both sides separately. No convergence or global optimality claim about the search is required.

## Finite rule at .05

Start products U and W at one. Use the paired device for at most 12 million histories. Update

$$U\gets U e_0,\qquad W\gets W(.4+.6e_1).$$

On $U\le .05259$ stop without certification. On $U\ge19.013$ pass the first group and switch. If neither crossing occurs by the cap stop without certification. Check crossings first.

At the switch retain the larger of $.01$ and $.99W$ as the second group's balance. Certify immediately if it reaches 20. Otherwise continue on **fresh people** for at most two million more histories. Now use exactly the [separate second-group question and factor](fresh.md#withholding), including the history-dependent local substitution on withholding. Multiply the retained balance by each such factor. Certify on reaching 20 and stop without certification at the cap otherwise. Never restart on failure.

The first factor is always at least .988. The [first-exit size bound](fresh.md#why-the-size-holds-at-every-inspection) applies unchanged. For the second group $.01+.99W$ is a nonnegative process with conditional expected next value no higher than its present value in a violating world. Dropping to the larger component only reduces it. Continued updates preserve the inequality. The chance of ever reaching 20 is therefore at most .05 in such a world. Both passes are needed. This argument explains why we can use the same paired observations before changing questions.

### Power and expected histories

First omit both caps. Let T be first exit time of U, $a=19.013$, $b=.05259$. On plan the expected log increment exceeds I and the factor lies in $[.988,1.011]$. Thus $\mathbb E T\le\log(1.011a)/I$ by summing conditional means to bounded stops. The expected inverse factor is exactly $1+10^{-12}$ since each adverse law is normalized. Summing inverse drifts as in the [first exit proof](fresh.md#first-exit) places the terminal inverse expectation in

$$
[1,\ 1+10^{-12}\log(1.011a)/(Ib)].
$$

Combine with the terminal overshoot bounds on both exits. The script checks lower exit probability below .049992 and uses its lower bound to improve $\mathbb E T$ to below 463,783.

The second balance already contains evidence at T. To bound remaining work without assuming independent walks, set $r=.8389$. Under planning the increments of $r\log U-\log W$ have nonpositive mean and second moment at most $s^2$, computed in the script. Subtract their means to obtain a centered sum M. By expanding the square at bounded stops and taking limits,

$$
\mathbb E M_T=0,\qquad \mathbb E M_T^2\le s^2\mathbb E T .
$$

For the mean use bounded increments and integrable T. For the upper second moment use Fatou. On first passage $\log W_T\ge r\log a-M_T$. Let k be the checked lower bound on mean log growth of the separate second test. Its factor never exceeds 1.027 on plan. The same stopped log argument bounds conditional expected additional enrollment by

$$
(C+M_T)_+/k,\qquad C=\log(20\cdot1.027/.99)-r\log a.
$$

This is also an upper bound on lower exit, which requires no more people. Writing positive part as half the sum of the argument and its absolute value, Cauchy gives unconditional additional cost at most

$$
\frac{C+\sqrt{C^2+s^2\mathbb E T}}{2k}<27193 .
$$

The unrounded bounds give the opening total. Restoring caps only reduces cost. In either phase, apply the [inverse square-root tail bound](fresh.md#restoring-finite-caps) to uninterrupted planning streams. The second test starts with at least .01 so a fresh product reaching 2,000 suffices. Each cap adds at most $10^{-6}$ failure probability. Power stays above .95.

## Replay

Run **python -I -B paired.py** beside fresh.py on Python 3.10+ and its standard library. The author check on CPython 3.12.2 verified the bounds with fractions, outward log intervals and integer root bounds. The code includes both adverse tables and verifies all channel inequalities. It checks a successful replay and a lower exit. The proof of the general channel reduction and limiting characterization is separate.

For the finite rule run with **--replay** and supply one chronological record per line on standard input. The first four fields follow [fresh.py](fresh.md#replay-and-limits), for example **L 0 0 1** for left, no prior loss, basic, final loss. In the paired phase append **B1** for a randomized yes or **B0** for no. For the three-way format append **T0**, **T1** or **T2** instead. After the switch append the single randomized second-group bit **0** or **1**. The program can replay already authorized observations. It does not collect labels, implement privacy on a device or check real permission.

Fictional calculation by Codex via GromCaptain.
