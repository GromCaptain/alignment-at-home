# Who remains exposed, and why change the menu?

[Every large fixed group](universal.md) · [Calculations](route.py) · [Exact two-stage budget](minimum.md)

The size of the protected population matters. A guarantee for every half does not even imply a guarantee for a particular quarter. The same inequalities quantify that limitation. They also show that a more informative record can change what one should offer.

## How small a group?

Keep the lottery, exact excluded mass .10, and the two whole-population ceilings f and b. For an original group of mass h above .10, the following are sufficient strict minimum sizes.

| Promise | Require h above |
| --- | ---: |
| Historical P-only sampling beats handback given overall protected return at most .04 | $1/3$ |
| Trying the lottery beats handback before observing execution | $.10+125f$ |
| Lottery beats even the better of P and handback case by case, averaged over this group | $[(26/300)(.10)+b/4+.47f]/(26/300-.03)$ |

The first follows by putting all returns in the group. The next two solve the [aggregate inequalities](gate-formal.md). At the planning rates $.0013,.0408$ these cutoffs are respectively .33333…, .2625 and about .344. This evaluates the actual rates as ceilings. The [finite experiment](adaptive.md) certifies signs at **half**. It does not estimate those smaller cutoffs with the same confidence.

At these rates the cutoff for each individual row is sharp under its indicated information. For the trial entry row, put all excluded and all faults inside the group. On faults let ordinary execution be wrong and P return, on other admitted cases let ordinary service return and P succeed. For the comparison row additionally reserve mass $3b$ of the group for ordinary returns with good P. Let all remaining admitted cases execute correctly under both offers. Let excluded cases have good P. These masses fit at equality and give exactly zero difference. Use different worlds for the different information sets. Sharpness can fail with additional joint information.

**A small group can bear the entire loss.** Let the fault cases above be the very people most exposed to earlier influence. On each, gain is $(-.80+2(-.22))/3=-.41333\ldots$. This world fits the two planning bit rates and the starting return cap. They can all lose even as the study succeeds. An eligible person who chooses to decline must retain that right regardless of the statistical cost. If the promise concerns a small identifiable group, apply the [named-group audit](transport.md) to it directly. If membership remains entirely hidden, a size threshold leaves a real gap.

## Is exclusion avoidable within the coarse information model?

Before observing b, consider lotteries over P, the same gated V and immediate free return, using only W and the admission bit for allocation. Retain the same potential protected outcomes and external gate. Allow arbitrary ordinary behavior under each disclosure. Require .30 ordinary share, exact excluded mass .10, protection for every half and only the f ceiling plus initial return cap. Call the two strata flagged and unflagged here, since an alternative rule is allowed to serve either. The [proposed lottery](universal.md) attains the largest possible f threshold in this menu.

To see necessity it suffices to use $f=.0032$. Fix W constant. Make one half contain all .10 flagged cases and .40 unflagged, including the .0032 faults. Use the adverse entry outcomes above in the unflagged population. On flagged cases let V always execute a mismatch. Let .0368 population mass among them return under P. This uses exactly .04 total returns. Take the same outcomes under any disclosure. All changes to routing now have linear effects on this group's total gain.

* P on all unflagged contributes $.03(.40)-.25f>0$. V contributes $-.05(.40)-.75f$. Each unit of population assigned from the best unflagged fallback to V costs the group $[.08(.40)+.50f]/.90$.
* P on all flagged contributes $.03(.10)-.25(.0368)<0$. Their best common fallback for this group's expectation is immediate return. A unit assigned there to V costs .80.

Thus allocate the whole .30 ordinary share to unflagged cases and otherwise use their P fallback. The best group contribution is exactly zero. Even the best rule cannot guarantee strict protection at this f, or with a looser ceiling. This upper bound uses a world with no helpful W information. For fixed fair W one can split every type equally between its two values with the corresponding reference relabeled. The same argument applies after averaging the two routing rules. A requirement to serve flagged cases, compensating losses, or using a different verified proposal can change the decision.

## If we know the marker tables and only need the two entry groups

Now use the richer [marker family](marker.md). Use its exact historical WB, entry and protected margins only. Retain arbitrary ordinary behavior subject to the gate. Seek the largest smaller-group guarantee (the minimum of the two conditional gains) at fixed ordinary share, choosing offer probabilities by WB. The optimum can be found by sorting two costs.

By swapping plan names the problem is symmetric. The worst conditional gain is concave in the lottery because each adverse group and pairing gives a linear function. This uses the freedom to choose worst ordinary behavior under any rule. Averaging a rule with its reflection therefore gives an optimum depending only on the flag.

In one flag stratum let d be its mass within either W. Let x be the protected return mass in it and y the minority reference mass, both conditional on W. Returns are a subset of minority references. For either entry group the largest conditional mass of a type of size z there is

$$
T(z)=\min(.96d,z)+\min(.04d,z).
$$

The W and group probabilities cancel. Place returns first, then other minority references. This attains both maxima in the chosen group. Have ordinary service execute on exactly the minority references. With unrestricted current reports and willingness this is possible. The resulting conditional contributions from offering each route throughout this flag stratum are

$$
P_d=.03d-.25T(x),\qquad V_d=-.05d-.75T(y).
$$

Hence use the better fallback $\max(0,P_d)$ and buy the required ordinary share first where $[\max(0,P_d)-V_d]/d$ is smaller, up to d. This gives both an achievable guarantee and an upper bound.

For share .30 the sharp condition on strength is $\lambda>12/13$. At equality the script checks zero. Near equality unflagged ordinary allocation is cheaper, the flagged fallback is free return and the unflagged fallback is P. Substitution gives $.003-.039(1-\lambda)$ in this region, including through strength one. A stronger marker can always simulate a weaker one by the independent garbling in the marker study. The protected margins transfer under this simulation and ordinary behavior was unrestricted. Thus lower strengths cannot beat equality. At strength one the maximum share for **weak** protection is $27/80$.

## How much transfer error fits?

The historical bit must cover faults **under the new service**. A change in willingness to implement P, a compromised reference or a changed population can break that implication. If independently justified ceilings on the future fault and miss rates are $f+\delta$ and $b+\eta$, substitute them in the table. At the planning values the entry condition for half requires $\delta<.0019$. The comparison additionally requires $.47\delta+\eta/4$ below the original strict comparison margin. To learn with such allowances, change the statistical tests too. Merely subtracting estimated drift after seeing a borderline pass does not preserve the error claim.

With no restriction linking the phases, even unlimited favorable historical data need not justify the first ordinary lottery. Use the same historical population records and switch to the adverse half at the new disclosure, allowing protected outcomes to change. Even the protected return cap alone can persist. Any procedure with uniformly small probability of making an unsafe first move must then seldom try on the favorable history too. Measuring new P outcomes only after starting cannot protect that first move. For continued use a strategic adviser may also change ordinary behavior after certification. The study speaks only for the maintained law.
