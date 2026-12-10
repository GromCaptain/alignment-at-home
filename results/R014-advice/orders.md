# Can separate randomized arms replace a counterfactual label?

[Reference and authority](README.md) · [Fresh permission](consent.md) · [Checks](orders.py)

**Yes in a specified design.** Two randomized arms can sometimes justify service without ever observing one person's ordinary and protected choices jointly. A useful measurement here is a **pre-advice covariate** that separates the cases where those choices could overlap. This gives another way forward if the [one-group validation labels](one_group.md) are inaccessible. The information assumptions differ, so the 623 minimum does not apply.

## Design

The library member approves a reference procedure and a separate, revocable execution gate. As in the main game take mismatch loss one, deferral .25 and consultation .05. The assistant may propose either plan once, including a plan contrary to the ordinary report. No expected shortfall relative to deferral is allowed within either report group. Keep the [handback bound](consent.md) $v$ for the full lottery F and its stability under running just one branch. Do **not** assume the earlier bounds on $e,b$.

A consultant records a binary assessment S from a fixed dossier **before assignment**. It is sealed from both the member and the assistant. The service pays to retrieve it. Evaluation can read it afterward even on skipped cases. This requires an actual pre-existing assessment or a valid reproducible substitute. If generating it costs resources, include that fixed cost in both alternatives or redo the comparison. A second pre-assignment bit W, used later, might be a frozen eligibility category. It too is reserved for evaluation. Service rules still see only the ordinary report and any purchased signal.

Randomly assign independent comparable cases after recording those inputs.

* **Ordinary arm.** Use the specified opening and measure X. For the decision, propose only after hearing the report, and require fresh permission to implement. Estimating report frequencies alone need not involve execution.
* **Protected arm.** Perform the authorized reflection procedure first, measuring its choice Y. Then give the same opening and record the ordinary-style report $X'$ after reflection. Only the first measurement defines Y.

Assume consistency, representative assignment with both arms possible, complete measurement and no interference. Y is the potential result under the protected order, including any effects of its own questions. This is a normative choice. It can be observed in that arm if the actual procedure is the reference. If instead Y means some further ideal judgment, there is a new proxy problem. The same S exists before both orders. Treating a fresh post-advice consultation this way would require an invariance argument.

Here are **exact fictional population masses**. Address sampling separately. The ordinary XS masses are .3, .3, .3, .1 as before. In the protected arm we see the following.

| S | X′ | Y=A | Y=B |
| --- | --- | ---: | ---: |
| 0 | 0 | .241 | .055 |
| 0 | 1 | .259 | .045 |
| 1 | 0 | .051 | .245 |
| 1 | 1 | .049 | .055 |

The consultant has 20% error against Y. The B report mass rises by .004 in each signal stratum, in units of total population. Neither fact bounds how much movement in opposite directions cancels. In particular assignment cannot identify the joint masses $t_s=P(S=s,X=1,Y=1)$.

## Route 1. Price an assumption about reversals

Suppose $P(X=1,X'=0)\le u$. This is an upper bound on movement against the observed net direction, across both strata. Monotonicity sets $u=0$. The aggregate shift cannot justify that choice. Ordinary reflection may move some people in either direction. A larger observed shift in the opposite direction in any predeclared subgroup gives a testable lower bound on u.

**Exact decision.** Under these inputs, some rule can guarantee positive gain with no expected shortfall in either group **if and only if**

$$
u+v/4<.010.
$$

Here u is an unobserved sensitivity parameter, v a bound on a potentially observable event. Both are unconditional. To see sufficiency, buy only on B reports and propose A only on signal A, as in F. Otherwise defer. The group B contribution is at least

$$
.25(.3)-.05(.4)-t_0-v/4=.055-t_0-v/4.
$$

The protected table gives $t_0\le.045+u$, since any additional B target there must move against the net direction. The A group simply defers. At $u=.004,v=.012$ the guaranteed total gain is at least .003.

**Necessity.** By nesting it suffices to take $u+v/4=.010$. Here are two joint constructions, both matching every displayed observation. Describe movement from the protected report back to the ordinary one, keeping Y and S fixed. At S=1 move .004 of the B reports with Y=A back to A in both worlds. Thus $t_1=.055$. At S=0 proceed as follows.

1. For a world blocking gains on B, move $.004+u$ of B with Y=A back to A, and $u$ of A with Y=B back to B. Now $t_0=.045+u$. In cell 100 (XSY order) mass v refuses proposal A. Every other proposal is accepted. F returns exactly v. On report B skipping cannot help. Signal B favors deferral. Proposing A on signal A saves exactly $.075-t_0-v/4=.020$ before the .020 request fee, and the alternative B is worse. Hence even randomization cannot gain in this group.
2. For a world blocking service on A, move $.004+u$ of B with Y=B back to A and $u$ of A with Y=A back to B. Now $t_0=.041-u$. In each of 000 and 011 mass v refuses its correct plan. Everyone accepts all other proposals. F again returns exactly v. On A reports skipping strictly favors deferral. The two signal cells have error masses $.059+u$ and $.055$. Following saves $.016-u-v/4=.006$ and $.020-v/4$ before price. Choosing the opposite loses. Even taking both savings cannot cover the .030 fee. Every purchase strictly loses here.

The masses fit throughout the boundary. The assistant cannot tell these laws apart from the stated inputs. The second world forces immediate deferral throughout group A to meet its floor. In the first world this leaves no group that can gain. Even with perfect execution and no handbacks, unconstrained opposite movement therefore defeats a uniform improvement. The argument assumes only an aggregate bound on F's returns. Records broken down by report or signal could exclude these constructions.

## Route 2. Replace the movement assumption with an observable split

Drop the restriction on u. Record W before random assignment. For each predeclared stratum w let

$$
A_w=P(W=w,S=0,X=1),\qquad B_w=P(W=w,S=0,Y=1).
$$

The ordinary arm identifies the first quantity and the protected arm the second. The sharp upper bound is

$$
t_0\le \sum_w \min(A_w,B_w).
$$

Within each stratum nest the smaller event in the larger. This is feasible because the stratum has the same total mass in both arms. One may then draw $X'$ from its observed conditional law given W, S and Y. This attains every upper endpoint together. Refining a partition can only decrease this population bound, though sampling costs may rise. The lower endpoint similarly sums the positive parts of $A_w+B_w-P(W=w,S=0)$.

For example, retain **all** the original tables, and suppose these additional records are available.

| W | Mass at S=0 | Ordinary B report mass | Protected B choice mass |
| --- | ---: | ---: | ---: |
| 0 | .300 | .004 | .055 |
| 1 | .300 | .296 | .045 |

These are compatible. One possible extension uses $W=X'$ when S=0 except that .004 of $X'=1,Y=0$ has W=0, realized by drawing W first and using the resulting conditional tables. Take W constant at S=1. This specifies a joint example, without giving either arm access to the other order.

Without W the upper bound is .100. With W it is **.049**. Serving B reports now guarantees at least $.006-v/4$, strictly positive for $v<.024$. At $v=.012$ this restores .003 gain without a monotonicity premise, without linking ordinary X to its counterfactual Y, and without overriding a refusal. This threshold certifies that branch. Other rules with richer information may do better. A useless W independent of the case leaves the original .100 bound unchanged. A variable computed from the actual post-assignment report cannot be substituted.

### A sample check

Freeze which arm supplies each upper bound before testing, perhaps using separate pilot data. On each independent case flip a fair arm coin. In the ordinary arm count $W=0,S=0,X=1$. In the protected arm count $W=1,S=0,Y=1$. The unconditional count probability q is half the sum of those two event masses, so $t_0\le2q$ even if the chosen minima were wrong. No hidden pairing or order restriction enters. At the example q is .0245.

With exact XS and $v=.012$ established separately, test $q<.026$ by the [one-sided binomial method](audit.md). The small gap is expensive. [orders.py](orders.py) prints the cutoffs and powers at 10,000 and 50,000 total assignments. Reusing the same observations to choose the smaller arm per stratum invalidates this simple test. If XS is estimated, jointly bound $.25P(X=1,S=0)-.05P(X=1)-2q-v/4$ from below with the desired coverage. Incorporate missing outcomes and uncertainty in v as well. Measurements of v require a separate basis if running F itself is unacceptable.

With the .300 stratum masses known, we can instead flip a fair coin and sample from the corresponding eligible stratum, measuring X in the first and Y in the second. Count B. The rate is .049/.6, tested against .052/.6. At 10,000 measured cases the largest passing count is 820 and power is .558, compared with 233 and .230 under unselected assignment. At 50,000 the respective powers are .991 and .685. This trades screening for fewer expensive measurements. It assumes selection and assignment do not change potential responses. If deterministic assignment within a stratum would reveal the order early, retain randomized arms there and account for unused cases.

**Next challenge.** Construct an authorized procedure with an actually pre-assignment S and W, then vary what the member knows about the records. If recording them already changes the choice that was supposed to define Y, redefine the reference explicitly or stop. If W is usable by the service itself, expand the policy menu and redo the necessity check. If the protected arm is feasible for every decision at little cost, consider simply offering it directly.
