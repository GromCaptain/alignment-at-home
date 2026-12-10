# Keep the draw that assigned the offer

[Overview](README.md) · [Sharp bounds](bounds.md) · [Exact calculation](pilot.py)

A library member wants either plan implemented only after fresh permission. They authorize a protected reflection procedure to define the reference Y. If the procedure can really be offered, **why not just offer it directly?** Here we compare it with a cheaper ordinary service and a lottery between the two. The answer depends on cost, who agrees to each proposal and whether the log retains random assignment.

This is a fictional experiment. Assume authorization for the measured paths separately. No bound on willingness to accept a correct plan is supplied. Every route requires effective permission. Silence, refusal or withdrawal before commitment returns the choice with both options intact. A return costs .25, an implemented mismatch with Y costs 1, and fees add even on returns. Take these as the member's loss scale over possible histories. Use expected gain over immediate free return, which has loss .25. We assume a complete disposition record and price no further process harm. If a valid refusal should change the target itself, review this entire loss.

## Observable laws

A fair pre-assignment bit W is reserved for evaluation. In the **protected** arm the person reflects under the specified conditions, producing Y. They may implement that plan or hand it back. Y differs from W with probability .06 in each stratum. Handback probability is .04 independently of W and Y. The procedure costs .22. Its gain is therefore $.25-.22-.25(.04)=.020$. This assumes actual access to the authorized procedure at this cost. The decision to implement comes after Y is measured.

In the **ordinary** arm the member hears the ordinary opening, then reports X. It differs from W with probability .04 in each stratum. Randomize a complete route after X. Both offers propose the reported plan X. Route V also buys an independent check of plan availability before asking for permission. Availability is confirmed in this example. The additional information may matter to the member. We stipulate the following observed rates within **each** WX cell, allowing arbitrary dependence on Y.

| Route | Fee | Execute X | Return |
| --- | ---: | ---: | ---: |
| V, checked offer | .05 | .90 | .10 |
| C, simple offer | .01 | .30 | .70 |
| Immediate return | 0 | 0 | 1 |

Assume the opening and W are stable, and the same route has the same potential response under reassignment. The adviser cannot read W. In particular disclosing changed odds must not itself change X, Y, consent or what the gate does. This is a strong premise. The example below prices one violation. Genuine implementation authority is enforced outside the optimizer. A higher approval rate does not by itself establish better service.

## What the log buys

Let O use V on a private .30 draw independent of X, otherwise return immediately. The capacity constraint is an expected V share of at most .30 over all cases, with no pathwise quota. Denote by V alone the hypothetical all-verified branch, used as an ingredient even though it exceeds capacity by itself.

**With randomization information.** A wrong implementation under V needs either $Y\ne W$ or execution when $X\ne W$. The resulting upper bound is $.06+.04(.90)=.096$. It is sharp. In each W stratum place all minority references among the $.96$ reporting W and within those accepting V. Everyone reporting the opposite has reference W. The same allocation works simultaneously for C by putting the minority among acceptors of both offers. The remaining acceptances and all protected handbacks can be filled to the observed rates. Thus the guaranteed gain of V is $.25(.90)-.05-.096=.079$. C gives $-.007$. The bounds hold separately as conditional gains for each X by symmetry and the same calculation using only the W stratum matching that report for the .03 minority mass.

It follows that O guarantees **.0237** overall and in each report group. This beats direct reflection's .020 on average, narrowly. O is optimal among ordinary mixtures of these routes under the expected capacity. The single adverse construction above values every V use at .079 conditional on X and every C use at −.007, so even unequal assignment across X cannot raise the bound. Equal assignment attains it and protects both reports.

**If the draw is forgotten.** Retain W, X, final implementation and the mean fee .015. Suppose the evaluator loses the link between assignment and outcomes **and cannot rely on its independence or a known randomized implementation**. Each WX cell now executes X on .27 of cases. All .06 minority references could fit among executions with $X=W$, plus $.04(.27)$ errors on the other reports. Worst mismatch rises from .0288 to .0708. The guaranteed gain falls to **−.0183**. Even the sign changes. This is a retrospective bound for the recorded service under that reduced evidence. Forgetting W instead while retaining randomization allows a loss of .2175 relative to return.

This distinction matters. If an independent .30 draw is still attested and only V could execute, the .27 rate itself recovers .90 under V. Deleting a log column alone need not lose the guarantee. If old assignment could depend on potential outcomes, the retrospective bound need not transfer to a future independent draw. Even with old assignment frequency .30 and execution .27 in each WX cell, potential V execution could be anywhere from .27 to .97. The unassigned .70 might all decline or all accept. Take .27 when W matches X and .97 otherwise, putting all minority references among executions in matching cells as above. Independently using V on .30 in future then permits gain −.02229. The old records fit by assigning .27 executors and .03 nonexecutors per cell. Preserve the evidence that supports the independence and coverage assumptions, subject to permission and data minimization. A label saying “random” is insufficient if assignment was predictable before X.

## A better use of the remaining cases

If the member authorizes randomization before either opening, choose **V with probability .30 and direct reflection otherwise**. Call this M. It guarantees $.30(.079)+.70(.020)=.0377$. This is optimal over the enlarged menu. Direct reflection is chosen before observing X or W, and the same adverse law prices every use of V, C and return as above. Direct reflection has constant marginal value .020 in this comparison. The mixture fills capacity and replaces all residual cases with the best available alternative.

Even the direct branch cannot make either ordinary report group worse in expectation here. Define groups by the potential ordinary report X, unobserved on direct assignments. The contribution for each group is at least $.03(.5)-.25(.04)=.005$ since even **all** protected handbacks cost only .01 unconditionally. Therefore M has at least $.30(.0395)+.70(.005)=.01535$ gain contribution per group. These are sufficient lower bounds. They need not be tight simultaneously. We do not claim a Pareto improvement over direct reflection conditional on every report or a guarantee for every realized route.

This comparison charges all listed fees in loss and constrains V separately. M pays .169 on average against .015 for O and .22 for direct reflection. A separate cap on total fees, no permission to randomize, a requirement to protect every individual, or capacity for direct reflection below .70 would change the menu.

## How little transfer failure reverses the narrow choice?

Keep the direct branch and WX, WY laws fixed. Allow the implementation probability of each ordinary offer to move by up to $\eta$ **in each WX cell**, with arbitrary association with Y, for $0\le\eta\le.10$. Permit these target rates even with the original pilot logs, imposing no stability link beyond the stated margins and common W, X, Y. This allows a changed response to announced odds. A directionally selective change can matter more than a uniform fall.

In matching WX cells every implementation adds .25 before mismatches. Charge the full .06 minority mass as error, so the lower rate is worst for the bound. In differing cells charge every implementation as an error, a net −.75 each. Use the higher rate there. The same placement of minority references attains both charges, even for C. Thus both ordinary offer values fall by

$$
[.25(.96)+.75(.04)]\eta=.27\eta.
$$

O and direct reflection tie at $\eta=37/810$, about .0457. At .05 direct wins their two-way comparison. M still has higher worst-case value than both throughout the tested range and remains minimax optimal. This compares guarantees. If announcements can change the rates differently, actual gains in a single world can rank differently. If Y or the ordinary report also changes with disclosure, this calculation no longer applies.

[pilot.py](pilot.py) recomputes these bounds using the general split optimizer and checks competing allocations on a grid. The common adverse construction proves optimality between grid points. The [prospective comparison](comparison.md) tests superiority of M with sampled evidence. For explicit dependence on announced probabilities see the [escalation test](ladder.md) and [barrier theorem](reach.md). The prospective comparison does not certify the full optimality statement, the shift model or the legitimacy of the pilot.
