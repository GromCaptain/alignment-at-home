# One linked group suffices, and 623 labels are sometimes necessary

[Decision model](frontier.md) · [Other validation designs](audit.md) · [Exact calculation](one_group.py)

Suppose the member refuses **any expected shortfall relative to deferral in either report group**. The earlier theorem rules out guaranteed positive gain from the pair evidence alone. Which additional labels should we seek? With the aggregate bounds already established, it suffices to validate consultations on ordinary A reports. In this experiment we can calculate the minimum fixed sample size even against alternative decision rules.

The numbers below are conditional design calculations. They do not establish that the authorized counterfactual choice can be measured, that an actual person supplies repeatable cases or that any delegation is legitimate. In particular this experiment retains permission to act contrary to an ordinary report. [Fresh permission](consent.md) changes the game.

## Freeze the question

Keep the XS masses, price .05 and deferral loss .25 from the main example. Assume $e+b\le .30$ exactly, where $e=P(S\ne Y)$ and $b=P(X=1,Y=1)$. The nominal individual bounds suffice. The lower bound below works even if given the **exact three pair tables** of the witness family at zero slack. The link still missing is how errors are distributed between reports.

We can obtain $n$ independent validation cases conditional on $X=0$, with S elicited and a binary proxy Z for the authorized choice Y. We observe S and Z. These validation cases are separate from future decisions. They must represent the decision population in that stratum. Let

$$
p=P(S\ne Y\mid X=0),\qquad q=P(S\ne Z\mid X=0).
$$

Assume a justified bound $|q-p|\le\beta$. Conditional proxy disagreement with Y at most $\beta$ suffices. Other than the supplied evidence there are no restrictions. Allow private randomization in learning and in the returned policy. The latter can use the full main menu.

**Success** means the returned policy, evaluated under the actual law, earns strictly positive expected total gain and both conditional expected gains are nonnegative. Require at least 95% probability of success over validation samples and learning coins **for every compatible law**. Abstention from learning counts as failure. This is stronger than controlling false claims while allowing inconclusive results. It allows up to 5% chance of selecting a policy that fails a constraint. It does not impose a pathwise right or guarantee any fixed positive margin.

## A decision from a single error rate

For the full lottery, the gain contributions including report mass satisfy

$$
g_0=.06-.30p,\qquad g_1\ge .015-g_0=.30p-.045.
$$

Return one of two policies.

* **Serve A reports** using the lottery's A branch. For B reports immediately defer. This succeeds whenever $p<.20$.
* **Serve B reports** using its B branch. For A reports immediately defer. This succeeds whenever $p>.15$.

In the overlap either works. With exact p one can do better. Drop the A branch if $g_0<0$, drop the B branch if $g_0>.015$, otherwise keep both. This retains at least .015 total gain with neither group losing. A single valid interval for p can also guide a decision. If its upper end is below .20 or its lower end exceeds .15, the corresponding single branch is certified on the coverage event. The [two-stratum design](audit.md) instead tests the full rule without assuming the aggregate bound.

With sampled labels, choose A for sufficiently few proxy errors and B for many. To meet the success criterion it suffices that the probability of choosing A is

* at least .95 at $q_L=.15+\beta$, and
* at most .05 at $q_H=.20-\beta$.

For $\beta<.025$ these boundaries are ordered. The probability of choosing A under a decreasing count rule is nonincreasing in q, by coupling each observation to a uniform draw. This covers both dangerous regions including their endpoints.

## Why an arbitrary learner cannot need fewer labels

Use the [same pair family](frontier.md#why-no-policy-can-improve-it) with $\delta=0$, so $p=(1-t)/3$. Compare laws just **above** .20 and just **below** .15 in p.

* Just above .20, after an A report skipping and deferring is uniquely optimal. Even the best purchased decision strictly loses to it. Any successful returned policy must skip and defer there with probability one.
* Just below .15, after a B report no rule can gain. In the table $t$ is just above .55. Skipping and choosing A ties deferral, and buying then using A on signal A and deferring on B is the best purchased response, with contribution $.055-.1t<0$. A successful policy must therefore do something other than immediate deferral with positive probability on A reports.

Classify the fitted policy as serving A exactly when it sometimes does something else on A reports. Success forces opposite classifications in these two neighborhoods. This argument allows mixtures and does not assume the learner actually chooses either of the proposed policies.

Within A reports the family makes S fair and the true error independent of S. Construct proxy errors independent of S with probability q shifted toward the opposite boundary by $\beta$. Couple true and proxy error bits by a common uniform draw, giving actual proxy disagreement $|p-q|$. Thus the full observation carries no more information than the error count in these laws. The three pair tables of X, S and Y stay fixed. For any fixed sample size the classification probability is continuous in q (a finite sum over samples). Taking limits forces exactly the two testing inequalities above. At $\beta=.025$ they conflict at one q. Larger bounds include this case. No finite sample can then give the stated uniform guarantee.

## Exact minimum and replay

For the two boundary binomials the likelihood ratio favoring low q strictly decreases with the error count. To maximize probability of choosing A under low q with size .05 under high q, spend the size budget on small counts first. Exchanging any allocation in the opposite order improves power. Randomize at the last count to exhaust .05 exactly. This also proves optimality among tests using raw observations in the constructed laws.

| Conditional bridge | Minimum n | Boundary count | Probability of A at boundary | Best power with one fewer | Power at n |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 0 | 623 | 108 | .845447 | .949909 | .950372 |
| .005 | 973 | 170 | .081358 | .949831 | .950031 |
| .010 | 1,733 | 303 | .084567 | .949955 | .950062 |
| .015 | 3,903 | 682 | .830886 | .949935 | .950005 |

Choose A below the boundary count and B above. Use the exact coin from [one_group.py](one_group.py), since rounding can exceed the allowed error. For count k the probability is $(.05-P_H(N<k))/P_H(N=k)$, with N the error count at the high boundary. The program uses integer binomial masses and checks both neighboring powers exactly. Optimal power cannot decrease with n since one can ignore the extra sample. Run `python -I -B one_group.py` to reproduce the table.

These are **eligible labels**. With report A frequency .6, reaching 623 takes about 1,038 screened cases in expectation under independent sampling and full availability. The calculation excludes the cost of obtaining the earlier bounds. Uncertain calibration needs joint error budgeting. Correlated cases, unresolved missing labels, adaptive stopping, a positive gain floor, knowledge of other linked observations or allowing more than one validation stratum change the problem. A useful challenge is to beat the screening cost with a different measurement while retaining a credible bridge to the chosen reference.
