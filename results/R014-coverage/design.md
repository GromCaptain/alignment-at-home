# Who should be asked to verify spare capacity?

[Assumptions](identification.md) · [Calculations](design.py) · [Finite inspection game](finite.md)

## A population bound and a matching alternative

There are $N_j$ control blocks of public type $j$ and at most $c_j>0$ omitted people per block of that type. All counts concern the same sealed population, with no off-frame allowance in this section. A fraction $p_j>0$ of each type is invited to provide a capacity certificate. In the exact-frequency experiment the drawn blocks represent their pre-draw states in each type. Custodians can decline after selection. The register has $n$ cases and the expected or exact control budget is $B=\sum_jN_jp_j$. Keep separate denominators for group-question refusals $\delta$ and control refusals $a$.

Give each invited type-$j$ block weight $w_j=c_j/p_j$ for its maximum potential omissions. A received, valid bound $b$ contributes $b/p_j$. A refusal contributes $w_j$. The sum of these contributions upper bounds true missing cases at exact frequencies. Let

$$
F_p(z)=\max\left\{\sum_j w_j r_j:\ 0\le r_j\le N_jp_j,\ \sum_jr_j\le z\right\}.
$$

This is the sum of the $z$ largest weights in the invitation population, allowing fractional mass. Sort types by decreasing $c_j/p_j$. Fill each up to its invited mass until $z$ is exhausted.

**Sharp joint boundary on the empty-reserve plan.** Assume all eligible cases are registered on plan, group proportions and losses follow the [benchmark](identification.md#the-protected-decision), and every cooperating control can certify zero residual occupancy. Then an exact-frequency certificate can always establish the group cap if and only if

$$
F_p(aB)/n+\delta/g\le G/M=1/68 .
$$

Safety is unconditional on willingness or the planning shares. For sufficiency, add $M$ times the completed omission bound to each registered excess bound. On plan only refusals inflate these two bounds.

For necessity start with the same register. Choose $r_j/p_j$ worth of blocks per type and withhold their certificates when invited in **both** worlds. Leave these blocks empty on plan. Fill them to capacity with losses of group 0 in the alternative. Everyone in the omitted population declines all individual checks. Move up to $\delta/g$ loss mass per registered case from group 1 to 0 in the register and retain only the common part of their proposal distributions. Public loss totals agree, and the same questions are refused in both worlds. The alternative excess is $-Gn+M(F_p(aB)+n\delta/g)$ near the boundary. The donor has $.025n$ registered losses, exceeding $Gn/M$. Beyond the boundary one can use only the transfers necessary to cross it. This construction allows arbitrarily fine population masses. Finite block counts and finite audit samples are treated [separately](finite.md).

If at most a fraction $b$ of **all control draws** can also return an invalid, downward certificate, use $F_p(\min(1,a+b)B)$ on the empty-reserve plan. For soundness allow any permitted set of returned bounds to be replaced by capacity, in addition to recorded refusals. The largest extra mass is attained by choosing distinct blocks in the combined allowance. In the construction designate some of the hidden blocks as refusals and let the rest falsely certify zero in the alternative. No inference from the observed refusal rate alone establishes $b$.

**Some omissions already exist on plan.** Suppose their actual number is at most $en$ and the intrinsic slack of the honest upper bounds, summed over all blocks before invitation, is at most $sn$ above actual omissions. True planning slack is $G$ per **eligible** person. Put $C=\sum N_jc_j/n$. A sharp bound in the fractional block model, with $0\le e\le C$ and enough good target cases to omit, is

$$
\delta\le\frac gM\left[G-(h-G)e-
M\min\left(C,e+s+\frac{F_p(aB)}n\right)\right].
$$

A negative right side precludes a uniform guarantee even with full group answers. The registered excess can rise to $[-G+(h-G)e]n$ by omitting good outcomes of the target on plan. In any alternative the inferred missing count is at most the minimum displayed above times $n$. For attainment place honest occupancy and authorized slack on cooperating blocks first, up to their capacity, then place any remaining planning occupancy on the withheld blocks. In the alternative fill cooperating blocks up to the **same reported upper bounds**, and fill withheld blocks to capacity, with losses of the target. For a planning population of $(1+e)n$ cases the construction needs $en\le .225(1+e)n$, and the required registered donor transfer must fit in $.025(1+e)n$. These conditions hold for the examples. Slack refers to unused room in a valid upper bound. An empty block is not assumed to be provably empty in every application.

## Best use of a fixed control budget

The minimizing rule, simultaneously for **every** $z$, is

$$
p_j^*=\min(1,c_j/t),\qquad \sum_j N_jp_j^*=B .
$$

When every block is checked take all probabilities one. The result is within designs that use a common probability in each public type and do not know hidden occupancy. It has a short proof. For any cutoff $v\ge0$ the sum of excess weight above it equals

$$
H_p(v)=\sum_jN_j(c_j-vp_j)_+.
$$

Two lower bounds are $\sum N_jc_j-vB$ and $\sum N_j(c_j-v)_+$. For $v\le t$ the proposed allocation meets the first bound, since $c_j\ge vp_j^*$ everywhere. For $v\ge t$ it meets the second one, since unsaturated types have $c_j/p_j^*=t$ and saturated types have $p_j^*=1$. Now $F_p(z)=\min_{v\ge0}(zv+H_p(v))$, as seen by choosing a cutoff at the last weight used. Pointwise minimization proves optimality. This also handles rare high-capacity types that should be invited with certainty.

## Numerical decision

Per 100,000 registered cases suppose 9,000 blocks can hide one extra person each and 1,000 blocks can hide 11 each. Total residual capacity is 20,000, so capacity alone is too loose. With $\delta=.005$ only $100000(1/68-.005/g)\approx720.59$ units of control uncertainty remain. No participant is required to present an individual receipt.

| Control invitations | Probabilities for capacities 1 and 11 | Critical control refusal share | Alternative group rate at 2% control refusal |
| ---: | --- | ---: | ---: |
| 1,000 | 10%, 10% | 0.65508% | 19.499% |
| 1,000 | 5%, 55% | 3.60294% | 13.958% |
| 4,000 | 40%, 40% | 0.65508% | 19.499% |
| 4,000 | 1/3, 100% | 1.63770% | 15.509% |

The last column is the actual rate in a specified compatible construction, rather than a bound on every rate. At 1,000 proportional invitations and 2% control refusal, up to 400 hidden losses are compatible. With 1,000 equal-probability invitations the same percentage permits 2,200. The registered loss transfer is 750 in each construction. Both the positive certificate and the negative example matter.

Increasing a **compulsory** invitation count can reduce the critical *fraction*. Once capacities 11 are all inspected, extra invitations enlarge the pool in which refusals are counted. The allowed refusals can still concentrate on the high-capacity blocks. If the budget is an upper bound one need not spend it all. A fixed absolute refusal allowance or separate type-specific limits pose different design questions. Below type saturation more invitations can buy precision while leaving the exact fraction unchanged.

With the 1,000 proportional design and 2% control refusal, the exact group-refusal boundary is 0.71373% for an empty, verifiable reserve. With $e=.002,s=0$ it falls to 0.55882%, and with $e=.002,s=.001$ to 0.49216%. Thus a 0.5% group refusal allowance is already too high in the last case. With an empty reserve and an additional allowance of 1% **incorrect control returns per invitation**, the allowable control refusal share falls from 3.60294% to 2.60294%. These are properties of the fictional capacities, information and denominator conventions.

## A measure that does not reward denominator dilution

An alternative is to report the fraction of total residual capacity represented by withdrawn inspections, weighting for the draw. With positive rates and fixed quotas define

$$
\omega=\frac{\sum_{\rm refused} c_i/p_i}{\sum_jN_jc_j}.
$$

The denominator also equals the sum of $c_i/p_i$ over all drawn blocks, exactly for these quotas. The numerator is directly observable even when no individual presents a receipt. It is an amount of **unresolved capacity**, not the fraction of people omitted. A whole-block refusal counts once, with its weight. Continue to report the raw contact and refusal counts as well.

If the planning allowance is on $\omega$ itself, the sharp empty-reserve condition becomes $C\omega+\delta/g\le G/M$ with $C=\sum N_jc_j/n$. A matching pair fills the withheld blocks. The threshold on $\omega$ in the example is 3.60294% for **any** strictly positive allocation in the exact-frequency experiment. Conditional on the weighted allowance, the dilution above vanishes. Large weights can still make finite inference expensive. Zero-quota blocks need their full capacity charged separately.

For 2% raw refusal concentrated at the high-capacity units, the 1,000-uniform, 1,000-proportional and 4,000-capped-proportional designs show $\omega=11\%,2\%,4.4\%$, respectively. Under a common **2% weighted allowance**, [power.py](power.py) gives sufficient counts of 9,238,396, 6,697,351 and 5,311,828 registered cases respectively for the same 0.5% group refusal. To obtain these bounds, maximize the control log cost in [the finite power calculation](monitor.md#finite-power-for-the-example) by sorting possible refusals by log cost divided by $c_j/p_j$ and filling the allowed weighted mass. Nothing is discarded after contact.

This distinction also matters if the adviser can propose splitting or combining control blocks. With unsaturated proportional sampling, every refused invitation carries the same weight. With a fixed offer count, a new unit with nearly the entire capacity can instead be selected with certainty and hide nearly everything in one refusal. The weighted denominator exposes this. No scoring convention repairs an unlisted block, a capacity increase after sealing or an understated ceiling.
