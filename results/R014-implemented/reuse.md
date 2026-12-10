# Reuse evidence across announcements

[First design and notation](cost.md) · [Exact schedules](reuse.py) · [Which protected counts matter](release.md)

With the linked historical law, one sufficient cap falls from 3,196,853 to **2,131,663** pre-target assignments. We can also replace exact knowledge of the association between protected returns and references with a finite audit. Both designs protect the two report groups relative to immediate handback under the same assumptions as the first design. Neither tests superiority over direct reflection.

## Fixed schedules with overlapping tests

Predeclare all odds, batch sizes and tests. The script prints exact odds and counts in order. At each row collect the stated number of assignments with those odds. Before moving to the next row r (or the final .30), use **all** rows through the current one. Require a pass in both groups. Stop permanently on failure. Add one assignment to actually try the final target.

If r is unsafe for group x, its ordinary execution probability at an earlier q must be at most

$$
u=\max(.001,b(r)+6(r-q)+d\min(4,(1-r)/r)).
$$

Here b is from the [first design](cost.md). Use $d=0$ with the original joint table. More generally the [two counts](release.md) justify the added allowance whenever both $u_w\ge.04-d$. The .001 clamp only weakens the test.

For each proposed r and each group separately start a product at one. Ignore rows with planning probability $p=g(q)\le u$. Else for each ordinary assignment in that group multiply by $p/u$ on execution or $(1-p)/(1-u)$ on return. Other observations contribute one. Pass at product at least $1/\eta$.

* Under the unsafe null each factor has mean at most one by monotonicity in the actual probability. Imagine all fixed rows drawn even on paths that would stop early. Passing the test for the first unsafe move and a particular affected group has probability at most $\eta$ by Markov. Reaching it requires that pass. There is no conditioning on earlier passes.
* Under the planning law the inverse square root of the product has expectation at most $\exp(-C)$ where C sums the following credits over individual assignments in nonignored rows,

$$
(q/2)(1-\sqrt{pu}-\sqrt{(1-p)(1-u)}).
$$

This follows by independence, enrollment probability q/2 and $1-c\le e^{-c}$. Thus failure at that test has probability at most $\eta^{-1/2}\exp(-C)$. Sum over both groups and all steps. Reusing an outcome in several tests needs no independence between tests.

The script rounds square roots upward by integer arithmetic. For each step it adds enough assignments to meet a common credit budget, allowing credit from earlier rows. It searches a small family of grids using only the planning curve. With exact linked history use $\eta=.05$ and $2\sqrt{20}/.05<180$. The selected 111 steps give the cap above and at least .95 power. This is one feasible allocation. Optimizing on outcomes, changing the route, or retrying after failure can invalidate the argument.

## With a finite protected audit

Keep the exact WX, WY and total return margins. Drop all prior knowledge of the protected association. Assume fresh representative, independently authorized protected observations at the same law. Direct P itself has conditional gain at least .01 in each group by the known total. Take at most 1,600,000 such cases, requiring 60,000 returns. In the first 60,000 require **each** minority fraction from the [release criterion](release.md) to be at least .49375. This more demanding test targets a quantitative margin for finite planning. The [minimum audit](audit.md) answers only the sign question.

* If either fraction in the population is at most .4875, the chance of passing is at most $\exp(-2(60000)(.00625)^2)<.01$ by the one-sided Hoeffding inequality. Condition on enrollment. Passing licenses use of $d=.001$ with this error allowance.
* At the balanced planning law the probability of failing either count is at most twice that bound. Insufficient returns cost at most $\exp(-125)$ by multiplicative Chernoff with mean 64,000. Total audit failure is below .025.

Now use the second printed schedule with $\eta=.025$. The 104 steps cost at most **3,769,080** further assignments before the final draw. The script uses $e>2.718$ and $2\sqrt{40}/.025<560$ to keep planning failure below .025. Adding the two error budgets on each side gives uniform safety error below .05 and planning power above .95. The overall sufficient cap including the final draw is **5,369,081** if starting without the audit sample. Existing representative records could change acquisition costs. These deliberately conservative numbers are a reason to compare [changes to the service](prices.md) before considering more measurement.
