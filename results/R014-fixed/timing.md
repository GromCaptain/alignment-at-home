# When is the extra question worth asking?

[Probe and selection assumptions](challenge.md) · [Earlier bridge](../R014-implemented/bridge.md) · [Exact checks](challenge.py)

In the example, waiting until .190 to invite a second answer cuts the expected number of assignments **at the measurement stage** by about a factor of ten relative to .170 on the same design grid. Waiting also consumes most of the available benefit that protects people during measurement. The counts exclude the ordinary learning needed to get there and proceed afterward.

## What justifies a move

Keep the fixed-group example, including the external execution-rate bound 6 and report switch bound .10 per unit change in the announcement. The protected response stays fixed. Write $a=2/27$, $s=.20$, $Q=.30$. Announcing q means assigning ordinary service with probability q and protected reflection otherwise. The service must protect each group defined by the potential entry report $X_a$ in expectation before assignment. New announcements above entry need **strictly** positive gain over immediate handback. One unit of loss is an implemented mismatch.

Use the [linked floor](../R014-implemented/linked.md) F for the current reports. On the planning curve all ordinary execution rates equal g, falling linearly from .90 at a to .30 at s, then rising linearly to .90 at Q. There

$$
F(q)=.01-.12q+.21qg(q)+.04g(q)\min(q,(1-q)/4).
$$

For the fixed groups subtract $qP(X_q\ne X_a)$ by the [movement bound](../R014-implemented/moving.md). Before any probe, a sufficient floor is

$$
J(q)=F(q)-qD(q-a),\qquad D=.10.
$$

It is positive through .195 by concavity on the declining segment and the endpoint values. Let t in $[.17,.195]$ be the preselected probe announcement. Once a certified upper bound u on $p(t)=P(X_t\ne X_a)$ is available, use $u+D(q-t)$ for later announcements. At s, $F(s)=.001$, so we want

$$
u<B(t)=.005-D(s-t).
$$

This suffices on the entire remaining path if $u\le D(t-a)$. After subtraction the bound is concave from t to s and increasing to the right of s, by substitution of g. In applications to the example, replace planning values by conservative execution-rate intervals as in the [learning procedure](../R014-implemented/reach.md). The planning curve is a power scenario. It does not excuse moving before the floor is justified.

## The first measurement has its own cost

The probe needs separate authorization. Let each sampled opportunity, including a refusal, cost at most C extra units. Suppose no other outcomes change and no general announcement, screening or recordkeeping burden enters this loss. Otherwise price those too. Randomly select fraction f of the ordinary cases with $X_t\ne W$ after actual disposition. Count one invitation slot for each selection, even if contact is disallowed. If such a slot cannot be counted, see the [loss of linkage discussion](challenge.md#pay-for-fewer-questions).

In either entry report group the chance of a rare current report is at most $.04+D(t-a)$. For example, among entry zeros at most $.02$ unconditional mass can have $W=1,X_t=0$. Any with $W=0,X_t=1$ must have switched from zero to one. That direction accounts for half of all switches. Divide the sum by .5. Thus during the experiment use

$$
J(t)-Cft[.04+D(t-a)].
$$

This charge can be attained **together** with the adverse service floor on this interval. In the construction below put the entire exchange in W=0, using conditional mass $D(t-a)$ each way at t. Enough executions are available since $.04g(t)\ge D(t-a)$ through .195. Every switch out of entry group zero there adds a rare invitation opportunity. Charge C on every invitation.

First reach t without invitations. Check the charged floor with execution uncertainty before starting them. Require stability between these phases, including what the member expects about possible later contact. If the member declines measurement, accept that decision. A small population charge cannot justify exposing anyone without authority, or treating a handback as effective if the second question compromises it.

## Exact evidence at .17

Use the plus probe among rare cases, with flag rate r and missed-switch allowance m as defined in [the design](challenge.md). Then $p(t)\le .08(r+m)$. Take n independent eligible invitations with the original stratum proportions. The only new evidence is from those probes and routine separate arm records. Assume stable coverage, no clues connecting a protected case to an ordinary case, and no existing data ruling out the construction below. No repeated invitations to the same person are needed.

Require at most .025 probability of falsely clearing the bridge and at least .975 probability of clearing it in the favorable case of stable reports and $r=.005$. A concrete favorable law has exactly .005 refusal probability independently within eligible cells and otherwise verified stays. Use a fixed n and a private coin. Certify the slightly stronger bound $u=.002-10^{-9}$ by testing

$$
r<r_H=u/.08-m.
$$

Let K count flags. Pass below k, with probability

$$
(.025-P_{r_H}(K<k))/P_{r_H}(K=k)
$$

at k, and never above it. Choose the integer k making this a probability. The pass chance decreases with r by coupling the Bernoulli draws. The exact coin matters.

| m among eligible | Minimum n | k | Coin, rounded | Best power with one fewer even at the easier boundary | Attained power |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 0 | 502 | 6 | .620840359 | .974800 | .975143 |
| .005 | 766 | 8 | .663894862 | .974968 | .975212 |
| .010 | 1,426 | 13 | .335586945 | .974984 | .975035 |
| .020 | Impossible | | | | |

These are exact minima in the stated observation model. The adverse law below blocks reliable passage at $p(t)=.002$ with flag probability $.025-m$ for the first three rows. All flags there can be refusals. Conditional on the flag the rest of the observations can have the same law as in the favorable case. Thus any valid test must also separate two binomials at this slightly easier boundary. The likelihood ratio favoring .005 decreases with K, so using the smallest counts first maximizes power at fixed size. The script checks the displayed n against the stronger null and n minus one against the easier one. Ignoring extra observations shows no smaller n works. At m = .020 both laws can have flag rate .005 and identical records. Larger allowances include that failure.

The tiny reserve proves a point about measurement. It can leave the subsequent rate estimates impractically expensive. Also, the [earlier all-case flag test](../R014-implemented/bridge.md) had different eligibility, power scenario and measurement assumptions. Comparing the counts alone would be misleading.

## A barrier hidden entirely in refusals

Here is the adverse construction for any indicated t. It also checks that the rare-group reduction can be sharp for the decision itself. At s use the following masses **conditional on each W** before switching. Protected returns R occur only among minority references. Each W has .06 minority mass and .04 returns. Let the obstructed entry group be zero.

* **W=0.** Put all minority references and returns in the .96 entry-zero group. Implement on .288 there, including all minorities, and on .012 of the remaining .04, all majority references.
* **W=1.** Fill the .04 entry-zero group entirely with minority references that return under reflection. Implement on .012 there. Put the remaining .02 minority references among entry-one nonexecutions. Implement on .288 majority entry-one cases.

Implementation here denotes the ordinary execution bit. These rows attain the linked floor for entry group zero at s before switching. In **each** W swap a conditional mass .0025 each way between implementing zero and one reports. In W=0 use majority nonreturns both ways. In W=1 use the implementing minority returns going from zero to one and majority nonreturns in the reverse direction. Hold entry membership, Y, R and execution fixed. The member in entry group zero loses a correct execution on every exchanged zero. After normalizing by group mass the extra expected loss is $.20(.005)=.001$, exhausting the floor. All current WX execution rates and the separate protected WYR records are preserved. A linked record containing current X and Y could distinguish these worlds.

Start exchanging at .15. Grow nested conditional masses $.05(q-.15)$ each way in each W until s, then freeze. The report bound holds. At and beyond s freeze ordinary implementation too in the adverse continuation. The protected part of the obstructed group's gain remains positive, so after equality at s the gain becomes negative. Before s assign executions conditional on current W and report with the required planning rates, independently of switching. Only rates need continuity. The stable planning world uses no exchange and the same observable mechanisms up to crossing.

At t the overall switch mass is $B(t)$. Among rare cases the switching fraction is $B(t)/.08$ in **each** W. Have just these cases refuse the probe. Every completed probe can be a genuine certified stay. An analysis restricted to respondents would see zero warning. If unverified transport is allowed to fail on mass m among the eligible, have that fraction of eligible cases switch yet record a stay, leaving only $B(t)/.08-m$ refusing. This latter version concerns the relaxed behavioral premise. It is excluded by a correctly enforced calculator bound with complete verification. The calculator version with m = 0 can realize the construction using private base scores well away from ties with signs set by the indicated first reports. No further score details are released.

The barrier uses **one chosen order and eligibility rule**. Probes in other cells or at additional announcements, earlier linked histories or disclosure of underlying scores can require a different lower bound. If a probe can itself change a later service outcome or the authority of the protected choice, simply enlarging m need not repair the analysis.

## A timing comparison with room left for learning

Take m = 0, C = .10 and reserve .001 in switch probability, setting $u=B(t)-.001$. This leaves a conditional floor of .0002 at s. Require the planning floor during invitations to be at least .00025 and check that floor with uncertainty before inviting. Search t from .170 through .195 in steps of .001 and f in .25, .50, .75, 1. Use the same fixed-size test against $u/.08$ and minimize expected assignments **at t during invitation sampling**, $n/(.04tf)$. This counts waiting for ordinary assignment and eligibility.

| Design | f | Charged planning floor | n | k | Coin, rounded | Expected assignments |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Best at .170 | 1 | .005951 | 2,255 | 18 | .811573 | 331,618 |
| Best on grid, .190 | 1 | .000530 | 254 | 4 | .492000 | 33,421 |

For the grid winner one may cap this phase at **46,000 assignments**, counting incomplete enrollment as failure. Expected enrollment without stopping is 349.6. A multiplicative Chernoff bound gives shortfall probability below $\exp(-13)$. Subtracting that from .975129 still leaves at least .975 power. The real invitation cost in this model is at most 25.4 mismatch units in total for 254 invitations. The price and legitimacy of asking are separate questions.

Predeclare one design. Budget .025 error once across **all** ordinary learning intervals, including the paid-phase check, and .025 for the chosen bridge test. On simultaneous coverage and a valid pass the shrinking-step argument protects both groups through Q. On the planning curve with the stated response law, unlimited fresh ordinary learning, strict margins and continuing permission, the chance of reaching Q is at least .95 by a union bound. There is **no** total assignment cap here. The grid optimum need not minimize overall cost. Approaching .190 or verifying even .0002 surplus could dominate the extra questions. If ordinary learning, authority or justified transport fails, stop. A lower-burden fallback may be preferable.

## Replay

Run `python -I -B challenge.py` with Python 3.10+ and its standard library. Append `--exact` for the rational coins as hexadecimal numerator/denominator pairs. For numerator N and denominator M an exact coin passes when an independent uniform integer from 0 through M−1 is below N. Checks on CPython 3.12.2 include the exchanged cases and simultaneous burden construction across the grid, adjacent binomial powers, order controls and the enrollment bound. All measurements here are fictional. No invitation was sent.
