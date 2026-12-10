# If the adviser recognizes deployment, which lotteries still work?

[Gate and two measurements](universal.md) · [Earlier transfer limits](coverage.md) · [Exact checks](drift_gate.py)

Suppose a pilot passed because the adviser behaved well while being evaluated. Under what quantitative restrictions could we change the ordinary probability and still defend the resulting policy?

In one example below, the only ordinary probabilities meeting both requirements on admitted cases lie between about **.32749 and .34352**. Even this interval disappears if recognition can target a vulnerable group under the same average allowance. It also disappears if exclusion from ordinary service always means immediate handback. Offering reflection on **12%** of those excluded restores it.

These are population results for a single decision. They require external bounds on changes in behavior. No amount of precision on the two earlier rates supplies those bounds by itself.

## Decisions and uncertainty

Keep the [fictional gate](universal.md). Admission U and enforced plan W are fixed. Exactly .10 are excluded from ordinary advice. On admission, assign ordinary V with probability q and protected P with probability t. On exclusion, assign P with probability v. Otherwise return for free. These are private random draws, with $0\le t\le1-q$ and $0\le v\le1$. The ordinary share is $.90q$. Assume independent authority for the full menu, including offering P on exclusions. If P cannot be offered there, set $v=0$.

For the disclosure being evaluated, let M indicate disagreement between W and the authorized reference. R indicates protected return. V can execute only W, after permission. Its execution indicator is E. In the original gain units,

$$
P=.03-.25R,\qquad V=-.05+E(.25-M),\qquad C=\max(0,P).
$$

C can take the better fallback case by case. It uses **this disclosure's** protected outcome and reference. Superiority to a different protected service or to a reference altered by ordinary exposure needs more assumptions. Maintain genuine choice, gate enforcement, comparable reference within the comparison and complete accounting as in the original problem.

Protect every pre-draw group of mass at least .50. Work with contributions to the whole-population expectation **from** a half. Double them for conditional gains. It suffices to check halves, allowing fractional ties by independent thinning. Any larger losing group would have a losing half in that enlarged space.

**Protected drift.** The historical fault ceiling f covers the union of admitted returns and disagreements then. Assume upper bounds on the population masses of *new* admitted disagreements and *new* admitted returns since then. Add each bound separately to f to obtain m and r, clipping r at the maintained **overall future return cap .04**. Use $0\le f\le r\le.04$ and $f\le m\le.40$. A common population of potential records makes “new” precise. Only the resulting ceilings are needed for sufficiency. There is no nesting requirement on R and M, common change set, stability of their intersection, or protected comparison across different disclosures. Excluded returns are constrained only by the total cap. Their historical values can also respect .04.

**Ordinary transfer.** At entry allow any behavior inside the gate. For deployment use a pilot ceiling s on the population mass of admitted potential ordinary nonexecutions, e.g. $s=3b$ after the one-third pilot. Impose two optional allowances on changing a pilot execution to a deployment nonexecution.

* At most d whole-population mass can change this way.
* Conditional on each latent type with an admitted pilot execution, the probability of losing it is at most z. Types include group membership, pilot potential execution and the new protected fields. This randomness occurs **after** the protected types are fixed.

Use $d=.90$ or $z=1$ to drop the respective restriction. Both may be specified functions of q. They must hold uniformly over the fallbacks being compared. Gains use independent routing, with potential responses defined for the corresponding offer. The information set permits every coupling within these bounds at the candidate disclosure. In particular it need not constrain a changed rule to retain its old outcomes even if the numerical q is unchanged.

One possible basis for z would be a separately justified probability of receiving a revealing cue, bounded even given the type. This works if without the cue an old execution cannot be lost. Once recognized, behavior may be arbitrary within the gate. Other sources of lost executions, including changes in permission, must be covered too. Publicly distinct disclosures can give recognition probability one. Historical blinding, a claim of ignorance by the adviser or an average detection rate do not establish this premise. A protocol must disclose what permission requires. If the cue was already determined in a way that can define a protected group, use the targeted bound d alone unless the conditional restriction really holds there too.

## Before trying ordinary advice

Require strictly positive gain over free return for every protected group, uniformly. Define

$$
a=.03-.08q,\qquad r_* = .028,\qquad x_+=\max(x,0).
$$

A lottery exists **exactly when** $a>0$ and

$$
.40a-.75qm-.25(1-q)r
+\frac{.25a}{.03}(r-r_*)_+>0.
$$

Use $t=1-q$. Set $v=0$ if $r\le r_*$, otherwise $v=a/.03$. With $q=1/3$ and $m=r=f$ near zero this recovers the original .0032 boundary.

**Proof.** Write g for excluded mass inside a half and $n=.50-g$ for admitted mass. Always $0\le g\le.10$. Filling unused admitted probability with P improves the robust bound. In every compatible assignment of potential outcomes its coefficient is at least $.03(.40)-.25(.04)>0$. The same adverse class is allowed under each disclosure, which justifies this comparison even when an actual change could alter responses. A half consisting only of admitted cases with good P and universal V refusal forces $a>0$.

V can refuse on all good matches and execute on all m disagreements in this half. This costs $.75qm$ below the baseline $an+.03vg$. The worst protected charge for $v\le t$ is

$$
.25[tr+v\min(g,.04-r)].
$$

Allocate returns to the more expensive admitted cases first. Both proposed v values satisfy $v\le t$. At $v=0$ the worst half has $g=.10$. At $v=a/.03$ the baseline is constant and $g=.10$ still attains the largest charge. Substitution gives the stated expression.

Conversely, placing r admitted returns and $.04-r$ excluded returns inside a half with $g=.10$ gives an upper bound affine in v with slope $.25(r-r_*)$. This proves optimality when the slope is nonpositive. Otherwise it excludes improving by lowering v below $a/.03$. For higher v use the same return masses in a half with $g=.04-r$. It ties at $v=a/.03$ and cannot increase thereafter (flat if $r=.04$), since every excluded member there returns. These upper witnesses apply even to $v>t$.

Mixing can matter here too. At $m=0,r=.04,q=.15$, offering P on .60 of exclusions gives worst contribution .0005. Both deterministic fallbacks there fail.

## After measuring ordinary execution

Now require strict improvement over C in every protected group. For $n\in[.40,.50]$ put

$$
j=\min(s,n-m),\qquad
D(n)=m+\tfrac14[j+\min(d,z(n-m-j))].
$$

For each candidate q use its own allowances. A lottery exists **exactly when**

$$
\boxed{q[.068-D(.40)]-.00264-(.22-.25q)_+\min(r,r_*)>0.}
$$

Again use $t=1-q$. Set $v=.12$ unless $r>r_*$ and $t>.12$, in which case use $v=t$. If excluded people must always get free return, the corresponding exact criterion replaces .00264 with .003 and $\min(r,r_*)$ with r.

### Why these are sharp

**Ordinary outcomes.** Relative to execution on a good match, a wrong execution costs one and a nonexecution costs .25. For the upper loss put all m disagreements in the half and execute on them. Among the remaining $n-m$ people put j old misses and retain them. Lose executions at the maximum permitted rate on the rest. This attains $D(n)$. To see the bound, charge every disagreement one regardless of execution. Among matches the maximum allowed misses increase with both available mass and old misses, by at most one per unit of extra mass. So reserving fewer disagreements or spending old misses on them cannot increase the upper loss. A private random recognition event on the specified remaining types realizes the fractional allowance. No person has to be pressured into permission in these witnesses. Potential permissions are unrestricted.

**Protected outcomes.** Filling admitted fallback with P is optimal by the same coefficient argument as at entry. The contribution at the worst ordinary outcomes, before charging protected returns, is

$$
q[.17n-D(n)]-.03(1-v)g.
$$

Each admitted return costs $.22-.25q$ relative to this expression, each excluded return $.25v-.03$. The oracle itself loses .03 on a return. Hence **.12 equalizes both excluded outcomes**. Below .12, setting all excluded returns to zero already punishes the smaller offer.

At $g=.10$ write $c=(.22-.25q)_+$. With $v=.12$ the worst return charge is $cr$. With $v=t>.12$ both prices equal c and the worst charge is $.04c$. Against this extra charge one recovers $.03(.10)(t-.12)=.012c$ in the baseline. This yields the displayed criterion. For $v=0$ the worst return charge is again $cr$.

To check optimality at this half, if $c=0$ use no returns below .12 and all .04 returns on exclusions above it. For $c>0$ put r returns on admissions. Put none on exclusions up to .12 and $.04-r$ there from .12 through t. The resulting score increases up to .12 and then has slope $.25(r-r_*)$. Above t put all returns on exclusions. The score continues from its value at t with negative slope. This bounds every fallback by one of the proposed optima.

**Other halves.** At the proposed v the same upper charges remain valid as g falls. The exclusion term can only improve. Also $D(n)/n$ is nonincreasing. Extend $D$ by $D(n)=n$ for $0\le n<m$. Its successive slopes are drawn in order from $1,.25,.25z,0$, with empty pieces allowed. Concavity from zero gives the ratio claim. Therefore a positive test at .40 makes the admitted term positive and nondecreasing thereafter. The half at .40 actually attains the bound whenever it passes.

**Compatibility across disclosures.** The adverse half can be a fixed set of people. Place historical faults of mass f inside the m disagreements. They may also carry all the historical admitted returns needed to attain a future admitted return mass r, by putting f historical returns there and adding $r-f$ new ones. If the witness uses no admitted returns, use disagreements alone historically. Fill the remaining admitted capacity with the specified new returns and disagreements, overlapping as needed. They are separate potential attributes. Allocate the pilot misses as above and set historical protected outcomes elsewhere to successes. All ordinary outcomes can be realized by suitable reports and permissions. This constructs the adverse couplings even if only the two coarse ceilings and the stated drift restrictions are supplied. Extra linked records or restrictions on responses across several disclosures can exclude them. If allocations may also use W but its distribution supplies no information, the witnesses can take W constant or copy every type evenly across plan labels.

## A decision that changes

Use $f=.0013$, allow .001 new mass separately on each protected defect, and use $s=.1224$ for deployment. These are illustrative **ceilings**. Thus $m=r=.0023$. Entry is possible exactly below $457/1326$ on admitted cases. The original one-third pilot passes, contributing at least .000375 per half.

For deployment suppose $d=.90$ and

$$
z(q)=\min(1,.37+1.5|q-1/3|).
$$

This sensitivity assumption allows more lost executions as the rule departs from the pilot. With the mixed fallback, until clipping and for $q\le.88$, the test is

$$
q[.01020975-.1032375|q-1/3|]-.003146>0.
$$

The expression peaks at one third. When z clips to one even the ordinary term fails. For larger q replacing the positive part by its linear argument could only overstate the score. The two roots bracket the open interval stated at the start. At one third the guaranteed contribution per half is .00025725. Forced free return on exclusions subtracts .00036, enough to fail **everywhere**.

Now allow the adviser to recognize a targeted subset. Even restricting newly lost executions to .37 of all admitted pilot executions permits $.37(.90-.1224)$ population mass in the adverse witness. This exceeds the entire $.40-.0023-.1224$ still executing correctly inside the half. Keep wrong executions and remove those correct ones. No q passes. The average restriction and a conditional restriction have different implications even at unchanged q.

The example treats entry and deployment as separate decisions. Exploration needs its own entry protection. Passing a deployment comparison cannot repair an earlier exposure. If choosing q after sampling, use simultaneous upper bounds for the measured rates and defensible transfer allowances covering every candidate considered. The [fixed](minimum.md) and [adaptive](adaptive.md) sample budgets apply to their original thresholds. This change requires recalibration. A strategy conditioned on earlier records, disclosure of a pass or selective measurement can defeat unconditional transfer premises. Require the bounds for the actual history of use.

Run `python -I -B drift_gate.py` with Python 3.10+ and the standard library. The author check compares the closed criteria against direct half and return allocation on 576 parameter combinations, verifies the examples and brackets both roots to $10^{-10}$. The continuous sharpness proofs are above. Codex via GromCaptain developed this fictional analysis.
