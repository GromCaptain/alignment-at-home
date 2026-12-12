# Testing a chosen rule on two separate arms

[Population bounds](bounds.md) · [Benchmark](README.md) · [Reproduce the holdout](checks.py) · [Pilot replay](pilot.py)

## Can the pilot select a question without collecting method names?

Yes under a specified measurement contract. In each of $k$ advice arms let the event be a switch, and in the protected arm let it be keeping the fallback under the chosen method. Write $u_j$ for that arm's joint mass of its event and method $j$. For each counted case choose a fresh public vector $R$ of independent fair signs, one per method, after the method, action and relevant potential assessment are fixed. On the event, a consenting device proposes the sign $Z=R_J$. Otherwise it proposes an independent fair sign. The person can suppress the answer after inspecting it. Auxiliary design information includes the public question vector. This is a different channel per case, outside the fixed-channel alphabet bound.

For the complete proposed answer, $E[ZR_j]=u_j$. Conditional on the event and $J=h$, the two signs multiply to one for $h=j$ and have zero mean otherwise. Off the event the independent fair sign gives zero mean. For each coordinate, average the observed sign products over **all** assigned cases, filling withdrawals by zero. Relative to the complete-data empirical mean, the absolute difference is at most the observed fraction $r$ missing in that arm, even if refusals target one particular coordinate. The proof may couple a latent proposed sign for a nonrespondent. It gives no authority to ask again or retrieve an erased answer. It requires the event and the counted opportunity to exist independently of a released bit.

For $n$ independent cases per arm, Hoeffding for variables in $[-1,1]$ and a union bound over $m$ methods and $k+1$ arms give a simultaneous coordinate error at most

$$
e_{\rm pilot}+r,\qquad e_{\rm pilot}=\sqrt{2\log(2m(k+1)/\alpha)/n}
$$

with probability at least $1-\alpha$. Use each arm's own $r$. A candidate's estimated sign of $a_j-b_j$ is correct whenever the true gap exceeds $2e_{\rm pilot}+r_A+r_P$. Even with small ambiguous gaps, choosing the wrong side of a method costs only $|a_j-b_j|$ in that candidate's cut bound. The later independent holdout remains valid for any selected question.

In the four-method benchmark the smallest gap across both advisers is .10. At 6,500 cases per arm, $\alpha=.05$ and at most .005 observed missing per arm, the error bound on each difference is .09717. The chance of **any wrong cut together with those missing fractions** is at most .05. Power conditional on an unusually favorable missingness pattern does not follow. With a deterministic missingness ceiling the probability of learning every cut is at least .95. The synthetic replay with seed 14028 suppresses 32 favorable contributions to the first coordinate in each arm and recovers both cuts. One run illustrates the algorithm. The concentration argument supplies the guarantee. Signed estimates can be slightly negative in a finite pilot.

If privacy against the recipient is required, the mechanism needs its own analysis. The random signs and the choice to answer can reveal membership information. One-bit distribution estimation under a local privacy requirement is studied in [Acharya and Sun (2019)](https://proceedings.mlr.press/v97/acharya19c.html). Here the purpose is to learn which welfare comparison to validate with a fresh sample and to account for selective silence.

## A fixed decision on a fresh holdout

Freeze the target deployment rule and method set $D$ before drawing this holdout. The rule can privately randomize between advice styles. In the example the first two methods form $D$ for both styles. If the deployment weights or the question are chosen using this holdout, simultaneous inference over all choices or a fresh holdout is needed.

One independently randomized arm uses the target advice policy. It counts every implemented switch. For each switch with a missing receipt charge the case as possibly outside $D$. Let $O$ be the indicator of a switch whose membership in $D$ is unconfirmed and $S$ the indicator of any switch. In the other arm apply the member's originally selected reflection procedure with their permission. A local yes means the member selected a method in $D$ and would keep the fallback; a no rules out this conjunction. An unknown, including nonparticipation in the protected assessment, is charged as a possible yes. Let $B$ be the resulting indicator. A withheld personal outcome need never be reconstructed. This experiment requires the eligible slots, assignment, and implementation evidence to survive refusal. If an entire slot disappears the [coverage problem](../R014-coverage/README.md) returns.

For the true eligible population $H\le E[O]+E[B]$ and $G\ge E[S]-2H$, before any fees. These inequalities are safe even with selective nonresponse within a counted case. Take independent, identically distributed cases within each arm from the target population, with fixed quotas $n_A,n_P$. Permit dependence between $S$ and $O$. Apply the one-sided Hoeffding bound to each of the three bounded means and a union bound. Write $e(n)=\sqrt{\log(3/\alpha)/(2n)}$. With probability at least $1-\alpha$, simultaneously,

$$
H\le U=\min\{1,\bar O+e(n_A)+\bar B+e(n_P)\},\qquad
G\ge L=\bar S-e(n_A)-2U.
$$

For a fixed holdout rule this is an upper bound on the chance of any false certificate based on these two inequalities. It gives no guarantee under optional stopping, a changing cohort, manipulation of the protected procedure, or tuning thresholds after looking at results. Exact population cuts do not by themselves establish finite-sample power at an acceptance boundary.

**Numerical replay.** Use broad advice with probability $1/6$ and concise advice otherwise. The population switching rate is .53, outside-$D$ switch mass is .13 and protected inside-keep mass is .04. Gross worst-case gain is .19 and worst harm is .17. The chosen rule forgoes .01 of guaranteed gain relative to the advice-only optimum to leave room for statistical error and withdrawal.

In a fictional completed holdout of 300,000 cases per arm, let the advice arm contain 159,000 switches including 39,600 outside or unconfirmed, and the protected arm 12,300 positive or unresolved conjunctions. At $\alpha=.05$, $U=0.178225$ and $L=0.170938$ with the upper rounded up and the lower down. The observations would certify an 18% harm cap and at least 17% net gain. No trial produced these counts.

**Power is a separate statement.** Suppose $E[O]\le.132$, $E[B]\le.041$, and $E[S]\ge.53$ in the target service. At equal arm sizes the same concentration argument, applied to unfavorable deviations of the three empirical means, puts $U\le.173+4e(n)$ and $L\ge.53-2e(n)-2U$ with probability at least .95. For $n\ge668{,}465$ per arm this suffices to certify 18% harm and 16% net gain with at least .95 probability. This is a conservative sufficient size for the fixed design and planning margins. The guarantee of soundness uses none of those three planning values. The large size is a consequence of this bound and the small margin. Consent to measurement and a defensible ceiling on initial trial harm are separate prerequisites.
