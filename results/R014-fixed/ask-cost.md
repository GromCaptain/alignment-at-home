# Almost minimum enrollment when the question can change behavior

[Measurement and sharp boundary](asking.md) · [Exact checks](ask_cost.py) · [Exit method](fresh.md#first-exit)

Take the worked case with change allowance .002 and planning withholding .01. The elementary fixed design uses over 24 million asked histories. A sequential design can cost much less **on average**, at the price of a higher maximum. Here every authorized private study needs more than **2,866,444** asked histories on average on plan. A one-bit design uses fewer than **2,869,490**, a gap below **0.11%**. The odds limit is three, the size limit .05 and required power .95. The cost counts everyone asked, including those from whom no private reply is requested.

## Rule

For D cases observe only that fact. For the others use the same private randomized voluntary-small bit as in the measurement proof. In order D, one, zero let the scores be $(.5,1.5,-.5)$ and write d for score minus $c=.332-g+.002/2$. Here $g=7/2250$. If deployment is unsafe the mean of d is nonpositive.

Start a product at one and multiply by $1+td$ per observation, with $t=.00186579013426204534$. Stop on the first applicable condition.

* At or above $b=20-19a(.9984)$ certify, where $a=.05260$.
* At or below a, or after 80 million updates without certification, stop without certifying.

Run `python -I -B ask_cost.py replay` with one D or private bit per line on standard input. Omit replay to verify the bounds. Use only the first crossing.

The positive product is a supermartingale under failure. All multipliers lie between .9984 and 1.0022. At stopping the product is at least $.9984a$, so size is at most $(1-.9984a)/(b-.9984a)=.05$.

## An adverse law for every private study

The three planning probabilities P are $.44,.196-.056v,.364+.056v$ with $v=.01$. Let s be the root near t of $\sum P_i d_i/(1+s d_i)=0$. This expression decreases strictly. The script brackets s within $10^{-17}$ of t. Write $Q_i=P_i/(1+s d_i)$. These masses sum to one by the root equation, and have mean score c.

We must realize Q with actual people and also bound what could be learned by asking **other questions about the label**, including on D. Take the unasked ranked boundary deployment. Write $Q=(m,y,n)$ and use m for total asked D mass. Split each category equally between the two early loss statuses as in the measurement witness. This fixes branch as well.

* In the asked complement of D give small joint mass $(3y-n)/2$. All these small labels are released. For the others split large disclosure and withholding in the same proportions as on plan conditional on no small disclosure. This gives exactly y and n after privatization.
* The remaining small mass is $x=.20-(3y-n)/2$ on D. The script checks $.198<x/m<.208$. Thus we can exactly match all three planning input proportions on D, by assigning the remaining labels among those withholding. No D reply can give additional distinguishing information there.

To couple this with deployment, its small D mass $.088+g$ exceeds x, and its large D mass $.352-g$ is below $m-x$. The script checks both signs. The two distances sum to .002 by the mean score equation. Switch just these amounts within group and early status. This meets the change budget exactly. Earlier loss itself can stay fixed. For strict failure perturb the ranked split as in the measurement proof. Increase asked small D mass and decrease asked large D mass by the same respective changes as in deployment. Keep total m. Adjust disclosures continuously, preserving the conditional split on the complement of D among those without small disclosure. The strict slack on D allows its disclosure proportions to stay fixed. As before, validity at every finite cutoff implies boundary size control.

On the complement of D the only varying input probability is that of small disclosure. By the [two-input simulation](private.md#two-simulations) no allowed message can give more information than our bit for this pair of laws. Public early status has identical conditional law and unasked observations agree. Even delayed adaptive questions on stored histories can be simulated by giving the bit immediately. Thus the divergence available per asked history is at most

$$I=D(P\Vert Q)=\sum P_i\log(1+s d_i)\simeq9.2448857\,10^{-7}.$$

Truncate enrollment, apply the chain rule and binary decision bound, and increase the cutoff as in the [private lower bound](fresh.md#a-lower-bound-against-adaptive-private-audits). Expected enrollment is at least $.9\log19/I$. The script bounds I by the rounded calculation plus $2\cdot10^{-17}$ using the derivative of log.

## Power and mean

The script applies the [exit proof](fresh.md#first-exit) to the stated rational t. Before truncation, survival to N requires the inverse square root of the unstopped product to exceed $1/\sqrt b$. Taking expectations bounds this probability by $\sqrt b(\sum P_i/\sqrt{1+td_i})^N$, below $10^{-6}$ at the cap. This also proves finite mean exit time.

Let J be expected log growth at t. Expected exit time equals expected terminal log divided by J, by summing conditional means. A crude upper bound is $\log(1.0022b)/J$. Until exit the reciprocal is bounded above by $1/a$. Hence its terminal expectation differs from one by at most the crude time bound times $|\sum P_i/(1+td_i)-1|/a$. Bracketing the terminal reciprocal separately at lower and upper exit puts lower exit probability between .049889 and .049977. Adding cap failure leaves power above .95. Weighting $\log a$ and $\log(1.0022b)$ using the lower enclosure for lower exit gives the sharper mean upper bound above. Capping can only reduce the mean.

I is also the exact leading information rate for this example. With the exact s and only an upper boundary $1/\alpha$, planning passage occurs almost surely with mean at most $(\log(1/\alpha)+O(1))/I$. The corresponding lower bound at power one is $\log(1/\alpha)/I$. That limiting rule may run forever away from plan. The particular adverse construction needs the checked slack. It need not work at other change and withholding rates.
