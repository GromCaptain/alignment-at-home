# Can a sequence of justified trials reach the target?

[Announcement model and numerical path](ladder.md) · [Numerical checks](ladder.py) · [Lean proof for finite adaptive crossings](barrier-formal.md)

There is an exact obstruction even to **adaptive** escalation in the coarse announcement model. A target can be good in isolation, and all four implementation rates there can equal the entry rates, yet no uniformly safe learning procedure can reliably reach it.

## Scope of the result

Keep the known historical WX, WY margins and aggregate protected handback rate of the [announcement model](ladder.md). The four ordinary implementation rates as functions of the announced probability q have a **known finite** Lipschitz constant L. They are otherwise unrestricted. A fresh assignment reveals the arm, and in the ordinary arm W, X and whether the plan executed. No new information couples the protected returns to ordinary cases. For the lower bound define the protected observation to be only the return bit, with the historical tables supplied as external constants. No further information about future announcements or the pairing is given. Even separate totals computed repeatedly from the same cases could leak an association through their joint fluctuations. The lower bound needs equality of the entire observable history law. The learner sees no latent identifiers or clues about future responses. Cases are independent and stable at each announcement. Arbitrary adaptive choices of the next announcement may use this history and private coins.

Given the actual four rate functions, write $F_x(q)$ for the sharp lower conditional gain in report group x at q, calculated as if the rates **at q** were known exactly. This still minimizes over compatible hidden pairings. For the matching and differing cell rates z and H,

$$
F_x(q)=.01(1-q)+q[.24z-\min(.96z,.06)-.03H-.05].
$$

Start at the independently justified $q_0=2/27$. Target $Q$ is strictly higher and at most .30. Require a strict positive floor at new announcements. Call a procedure uniformly valid at error $\alpha$ if in every compatible world the probability it ever tries a new announcement above entry with nonpositive actual conditional gain in either group is at most $\alpha$. Entry itself requires weak nonnegativity and is justified without rate observations. Count the target as tried only upon actual assignment under that announcement. This is a risk bound over study histories on a criterion about conditional expectations. It does not ensure every assignment helps.

## Barrier theorem

* If both $F_x$ are strictly positive throughout $[q_0,Q]$, one uniformly valid procedure reaches Q in finite time with probability at least $1-\alpha$ for $0<\alpha<1$. It need not know the positive margin.
* If either $F_x(s)\le0$ at any $s\in[q_0,Q]$, every uniformly valid procedure reaches Q with probability at most $\alpha$ on these same observable rate functions, even when actual hidden pairings are favorable.

For $0<\alpha<1/2$ these alternatives separate reliable reach from impossibility. Assume measurable policies and observation laws throughout. The [formal argument](barrier-formal.md) checks the finite rational crossing step and explains the extensions.

The statement concerns reaching the target with the stated floor. Proving it beats direct reflection needs a separate comparison. A different information release, an independent reason to exclude some responses, or permission to try a path outside the floor can change reachability.

### Why positive error matters

The sufficient result need not hold at zero error. Even give the learner the balanced [linked table](linked.md) and keep reports and protected responses fixed. Compare the planning curve below with a world having ordinary execution .10 in every cell at every announcement. At .20 the linked minimum in one group is $.01-.12(.20)+.25(.20)(.10)=-.009$. Use an attaining pairing and freeze all responses. At and beyond .20 the group loses, since the protected component is positive. Both ordinary bit outcomes have positive probability in every observed cell of that world, and the protected record law is unchanged. With the ordinary study observations, every finite planning history law is absolutely continuous with respect to the corresponding adverse law, including adaptive decisions using the same kernels. Zero error forbids crossing by each finite time in the adverse world, hence also in the planning world. A countable union forbids ever crossing there. The planning curve nevertheless has strictly positive linked floors throughout. This argument concerns ordinary arm and protected arm records on separate cases, without extra paired observations.

### Why jumping cannot evade a barrier

Construct one alternative world. Keep **all** rate functions through s. Beyond s keep each rate constant at its value at s. This extension is still L-Lipschitz. Use the adverse pairing from the [exact transfer proof](ladder.md#exact-transfer-from-known-rates) in the obstructed group. A single rank within each cell puts minority references first and implements up to each announced rate. It realizes all earlier rates as well as the plateau, with Y and X fixed per case. Concentrate protected returns in the obstructed group. The records allowed above are indistinguishable until the first assignment beyond s.

At s the bracket in the display must be negative since $s<1$. With the bracket fixed, increasing q makes gain strictly negative. Hence even a single jump beyond s violates the floor in this alternative. Uniform validity bounds the chance of such a first jump, and that probability is identical under the original observable history. For $s=Q$, use the first assignment **at or beyond** s. For $s=q_0$ it suffices to consider the first assignment strictly above entry. This argument needs one joint adverse continuation, since choosing a new one after seeing each random jump would change the quantifiers.

### A procedure that crosses every strictly positive path

Here is a constructive existence proof. Use fresh batches at the current q. Number batches globally by $j=1,2,\ldots$. In each collect j eligible implementations or returns **per WX cell** assigned to the ordinary arm. Count every return. All cells have positive enrollment probability bounded away from zero on this interval. Use empirical rates with simultaneous radii

$$
r_j=\sqrt{\log(8j(j+1)/\alpha)/(2j)}.
$$

Conditional on prior batches, each cell has j independent Bernoulli observations. The two-sided Hoeffding inequality and a union bound give failure probability at most $\alpha/[j(j+1)]$ in batch j. The chance of **any** interval failure is at most $\alpha$. This allocation is conservative. Repeated fixed-size samples at one q are allowed.

For candidate $q'\ge q$ widen each interval by $L(q'-q)$ on either side and clip to $[0,1]$. Compute the two lower floors by minimizing over these intervals as in the transfer proof. Try the target if both are strictly positive there. Otherwise consider increments $1,1/2,1/4,\ldots,2^{-j}$ that fit below the target, and take the largest passing increment. Stay and sample again if none passes. Stop on reaching Q.

On the simultaneous event all new choices meet the strict floor, proving uniform validity. For progress, the two continuous functions have a common positive minimum on the compact interval. The bracket changes by at most $.72|\Delta z|+.03|\Delta H|$. On the simultaneous event every candidate rate in the widened interval differs from the true rate at the candidate by at most $2r_j+2L(q'-q)$. For all sufficiently late batches one fixed positive dyadic increment, and every smaller step, therefore passes wherever it fits. The procedure reaches Q in finitely many more steps. Batches finish almost surely. No useful uniform bound on time follows as the margin shrinks. On a blocked path a practical study needs a resource stopping rule.

## A good target behind a barrier

Take $L=6,Q=.30$. All four rates are .90 at entry, .30 at .20 and .90 at the target, with linear interpolation and constant continuation to the left. The slopes meet the bound. At .20 each sharp floor is −.0014. At the target each is .0307. An alternative that stays at .30 after .20 gives a negative floor throughout the rest of the path. Even knowing the entry rates exactly cannot justify the jump. Additional observations only on the entry side cannot distinguish the two continuations. [Keeping one joint protected table](linked.md) can remove this barrier under exactly the same rate functions.

As a development check, an earlier proposed example with middle rate .40 and bound 5 failed to exhibit a barrier. Substitution gives +.0028 there. Lowering the middle rate to .30 also requires allowing slope 6 on the right. The script checks the corrected example separately from the bound-3 ladder.

The example also explains why merely observing smooth responses so far is weak evidence. Without a trusted common modulus, a continuous alternative can fall arbitrarily quickly after the last tested point. The fixed-L theorem makes a more specific claim about one obstruction that persists even when that modulus is known.
