# What if the audit protects the wrong people or counts the wrong losses?

[Fresh private audit](fresh.md) · [Calculations](mistakes.py) · [When asking changes behavior](asking.md)

Even a private, correctly randomized study can measure the wrong thing. A recorded initial answer may misstate who originally needed protection. Someone who later endorses advice may have lost an option they had wanted to preserve. Suppose an independently justified judgment would sometimes change which histories count as losses. How accurate must both proxies be?

In the fresh experiment, reliable certification on the mixed plan is possible **exactly when**

$$.7\eta+.9\delta<.0014.$$

Here $\eta$ limits the population fraction with the wrong group bit and $\delta$ limits the fraction whose ever-loss classification is wrong for at least one final action. At just .1% allowed membership error, even with no loss error, minimum expected enrollment rises above **1.81 million**. A study allowing selective refusal outside planning comes within 4% of that lower bound. Without either error the [earlier design](fresh.md) needs fewer than 506,000.

## Whose judgment?

Keep the [fresh experiment](fresh.md#what-must-still-be-justified), including its .5 collection coin, fixed target, authorized cover messages, threefold privacy limit, .05 error and .95 planning power. There are no known population tables. What the device can access is the **recorded** original group if voluntarily released. All published histories concern **recorded** losses. Planning records follow the same mixed law with full release to the device.

Require the .80 cap for each **intended** original group under an agreed evaluation of loss. Both intended groups have positive but possibly changed shares. The corrected label is still pre-assignment. The corrected potential loss flags can differ arbitrarily on the allowed fraction. They can depend on what the person learned. They cannot change which actions were taken or the public branch for this calculation. A different target routing on a corrected report is another problem. Both error budgets count people before private assignment. Neither assumes random mistakes, independence or disjointness. They need external support.

For instance an entry mandate might value a reversal after learning a fact and reject one produced by pressure. The best available later assessment of that distinction could itself be mistaken. The parameter $\delta$ prices disagreement with a specified legitimate alternative. It cannot determine which assessment deserves authority or infer motivation from agreement.

## The exact information limit

On a latent person let r be recorded ever-loss probability under the target before the final draw and $r'$ its corrected value. Let G and $G'$ be recorded and intended indicators for one group. Put J equal to one if the person **escapes** recorded loss under extra. Write M for a group error and D for any loss classification error. Then

$$G'(r'-.8)\le G(r-.8)+.7M+.9D+.1J.$$

Indeed $r\ge.1(1-J)$ because extra has target probability at least .1. Removing someone from the group can increase the signed contribution by at most $.7+.1J$. Adding someone contributes at most .2. Changing their losses while keeping membership can add at most $.9+.1J$. This bound counts errors even where their effects cancel.

On plan J is always zero. The two recorded signed means are $-.0014$ and $-.0056$. All terms required on the right after substituting budgets can be estimated without paired outcomes. Use the [fresh score](fresh.md#score-one-person) $Wd$ for the recorded signed mean. For $.1J$ use $.2$ on an assigned extra escape and zero otherwise. Call their sum V and write $C=.7\eta+.9\delta$.

On truthful full releases $\mathbb E[V+C]$ upper bounds the intended excess times intended group size. For selective withholding, locally substitute the input maximizing conditional expected V before privatizing. This preserves the upper bound. Use separate fresh records for the two groups. A test of negativity for both means thus suffices. For example when $a=.0014-C>0$, require both sample means of $V+C$ below $-a/2$ on each group with $\lceil 200/a^2\rceil$ independent records apiece. The range width is at most five. One-sided Hoeffding errors are below .025. Any violating group must pass for false certification, and the two planning errors sum to less than .05.

For necessity take the mixed plan records. Within the first recorded group, left histories with no loss under basic and a loss under extra have population mass $.2(.23)=.046$. Each has r=.1. Move some of these people out of the intended group and on a **disjoint** subset count both outcomes as losses. Each unit moved adds .7 to the first signed total. Each unit recoded adds .9. Exhausting the margin requires at most .002 people in population units, so these changes fit even when using only part of large budgets. Nothing observable changes. At equality approach from strict violations by shifting arbitrarily little additional recorded mass from these low-risk cases to certain loss within the first group. All finite decision probabilities converge. Applying the error bound first at each cutoff and then increasing the cutoff rules out reliable finite-time passage even there.

Keeping true and recorded group sizes equal would constrain these moves. Counting errors per observed record would also change the problem. In particular a historical rate of disagreement under one action need not bound errors on the union of potential paths.

## The cost halfway to the boundary

Take $C=.0007$. The following lower and upper bounds hold for **any division** of that budget. Run `python -I -B mistakes.py` alongside fresh.py. The checks use exact fractions and the same log enclosures as the earlier study.

For each group take t and the two offsets v returned by `tune(g)`. With the earlier J indicator for **left and previously unhurt** renamed L here, use the multiplier

$$e=\frac{1-tV+L\sigma v_z}{1+tC}.$$

Here z is randomized recorded membership and $\sigma$ is +1 on extra and −1 on basic. Use `factor(g,side,hurt,extra,loss,z)` for its exact value. On withholding first choose the local input giving smaller expected **multiplier**, including the adjustment, then privatize. This input is one exactly when the multiplier for noisy one is smaller than for noisy zero, breaking ties toward zero. It need not agree with the simple unadjusted substitution above. Under full releases the adjustment averages to zero by the fair coin. Thus the product in a violating group remains a nonnegative supermartingale even with arbitrary withholding.

Use the [separate stopping rule](fresh.md#the-stopping-rules) with first upper 19.02, first lower .0525, second upper 20 and **50 million updates per stage**. Start the second group on fresh people only after first passage. Caps end unresolved studies without a certificate.

### Lower bound

Use the [balanced construction](fresh.md#where-the-factors-come-from). On planning support the extra escape term vanishes. At trial t use exactly the same offset roots. Now solve $\sum P(V+C)/e=0$ on planning cells of masses P. The denominator $1+tC$ is common, so it drops out of the zero equation. The script brackets a root and checks the signs. At that root $Q=P/e$ sums to one. Indeed action balance makes the adjustment sum zero under Q even before normalization, and the moment equation then gives $\sum Qe=\sum Q$.

The same inversion of the noisy bit gives real recorded groups and a valid logging law, with freedom to couple final potential outcomes. To check there is room for the hidden corrections, consider left, previously unhurt, basic escape. Its planning mass is .115 with the logging coin included. All exact planning factors are between .95 and 1.05. Thus its Q mass exceeds .10 and the conditional probability of noisy first membership exceeds $.35(.95)/1.05>.31$. Inverting the channel gives first membership above .12. These cases escape under basic and must lose under extra because Q has no extra escapes. Their population mass in the first group exceeds .012 even before removing the coin factor. This suffices to attain the full correction C as above. The first intended risk therefore meets the boundary exactly. Strictly violating perturbations are available by mixing in universal loss with no proxy errors.

Every allowed private channel under full release is a postprocessing of the randomized bit. The same [transcript lower bound](fresh.md#a-lower-bound-against-adaptive-private-audits) applies even to rules valid with withholding. First-group divergence at the exact root is approximately $1.460774\,10^{-6}$. The script brackets t within $10^{-21}$. The [offset slope bound](fresh.md#existence-and-numerical-precision) and the displayed denominator keep log growth error below $10^{-17}$. For the two new brackets the balance equation still has opposite signs at offsets ±.1 by substitution. Dividing $.9\log19$ by the divergence upper bound requires **more than 1,814,103 expected histories**.

### Finite upper bound

The script repeats the [exit calculation](fresh.md#finite-power-and-expected-cost) with the actual rational multipliers. First multipliers are at least .99 even off planning support, so the first stopped floor is $.99(.0525)$ and first false passage is below .05. The second uses ordinary crossing at 20. On plan upper multipliers are bounded by 1.006 and 1.03 respectively. Half-power moments put unresolved survival at either cap below $10^{-6}$. The first reciprocal has mean increment factor within $10^{-18}$ of one. Up to exit its accumulated expectation error is bounded by that tolerance times the crude mean duration divided by .0525. Bracketing the terminal reciprocal gives both lower and upper bounds on first abandonment as in the original calculation. Including both cap errors still costs less than .05 planning power.

The upper bound on terminal first log, divided by first log growth, bounds first mean duration. Add the upper probability of first passage times $\log(20\cdot1.03)$ divided by second log growth. This yields **fewer than 1,886,326 expected histories**. These are author calculations for a fictional audit with genuinely independent ground for collection. They do not validate either proxy.
