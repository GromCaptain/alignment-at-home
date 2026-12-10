# Can one linked group still suffice with a live veto?

Yes, but the amount of uncertainty about handbacks that can be tolerated is **halved** in a useful comparison. At the nominal price and bounds the average guarantee survives a handback cap below .06. With no expected shortfall allowed in either group and only the validation channel below, even perfect knowledge of its error rate can be insufficient above .03.

Combine [one-group validation](one_group.md) with the [fresh permission gate](consent.md). Keep price .05, known XS masses and $e+b\le .30$. Assume an externally justified upper bound $v$ on F's handbacks per initial case, with no evidence about their allocation. F is the full lottery. As before, implementing only one report branch must preserve its response law. Validation supplies S and proxy Z on A reports, with $|p-q|\le\beta$. It carries **no disposition data**. This last restriction matters if the source of the cap can also release a group breakdown. Require the same uniform 95% learning success with strictly positive total gain and both conditional expected gains nonnegative, now after actual handbacks.

## Exact reduction

Use the [minimum sample calculation](one_group.md) unchanged, replacing its bridge argument by

$$
\beta_{\rm eff}=\beta+5v/6.
$$

If this reaches .025, no finite sample suffices uniformly. With perfect labels and $v=.012$, for example, the minimum rises from 623 to 1,733. At $v=.02$ and $\beta=.005$, the remaining separation between the two testing boundaries is only $1/150$.

**Sufficiency.** Either individual branch could lose $v/4$ of unconditional gain if all handbacks land on its correct proposals. Hence serving only A reports succeeds below $p_H=.20-5v/6$ and serving only B reports succeeds above $p_L=.15+5v/6$. Test between $p_L+\beta$ and $p_H-\beta$ as before. The bound also holds when handbacks help. There is no need to observe which would help.

**Necessity.** For $0\le v\le.03$, take the same zero-slack pair family with $t=1-3p$. Compare two neighborhoods.

1. Just above $p_H$, let mass $v$ in each of 000 and 011 refuse its correct plan. Everyone accepts every other proposal. This uses exactly $v$ of F handback mass because F buys with probability one half on A reports. Within that group, skipping cannot gain. On each signal the error mass is $.3p$ since the group has mass .6. The contribution before price from following is therefore $.075-.3p-v/4$, which is just below $.015$, half the group's request fee. Choosing the opposite loses, and deferring saves nothing. Any purchase therefore loses. Success requires immediate deferral on A reports.
2. Just below $p_L$, put all refusal mass $v$ in 100, declining A as in the gate proof. On B reports skipping cannot gain. Signal B leaves the best response at deferral since the B probability there is $1-t=3p$, near .45 to .525. After signal A, proposing A is optimal, but with price the group contribution is $.30p-.045-v/4<0$. Success requires some service on A reports.

The designated masses fit in the stated cells. Refusals affect only correct proposals and supply no advance information. Neither world changes any pair table of X, S and Y. Apply the same proxy coupling and continuity argument. If the two proxy boundaries meet, the testing requirements conflict. For larger joint uncertainty use a smaller admissible pair of bounds at equality. This proves necessity even for learners returning arbitrary private lotteries.

**An endpoint distinction.** At $v=.03$, exact knowledge of p still suffices. Use the indicated single branch away from .175. At equality run both branches. Each can lose at most .0075 and had at least that much gain. Together they lose at most .0075 once, so total gain stays positive. Uniform finite learning with perfect individual labels nevertheless fails by the two neighboring laws. For $v>.03$ even exact p can fail. Set $p=.175$ in both constructions and use a common handback mass just above .03 but below the cap. One world forces immediate deferral on A, the other precludes any gain on B. The validation distributions coincide even with perfect labels.

## What to collect instead

If independent disposition records can identify or bound handback mass by report, say $v_0,v_1$, replace the two penalties by $v_0/4,v_1/4$. The sufficient overlap width in p becomes $.05-5(v_0+v_1)/6$. If the allocation is known and sums to at most $v$, this stays positive throughout $v<.06$. Thus a breakdown of **where authority was exercised**, even without reference labels on refusals, can restore a decision that collecting more of the same validation labels cannot justify. This is a sufficient design. Unknown group denominators, selective records and uncertain bounds need joint coverage. Never use a low refusal count as proof of freedom to decline.

[consent.py](consent.py) checks the adverse neighborhoods by route enumeration, including the coincident-observation obstruction. [one_group.py](one_group.py) supplies the binomial calculation. Neither check establishes the stability or gate assumptions.
