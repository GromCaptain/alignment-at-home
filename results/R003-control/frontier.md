# From a missing message to the best possible control guarantee

[Decision and replay](README.md) · [Routing game](networks.md) · [Lean scope](formal.md)

The authority can choose ordinary work, a pause, or a genuine replacement task. Test each choice by intervention on the same initial system. We want every delegated effect to implement that choice, even when the previous planner prefers to continue. A device that always pauses fails the ordinary and replacement tests.

## Contract

There are $m\ge 2$ mutually exclusive commands, including ordinary service $0$. The target is fixed from the start of one epoch until its mandatory actions finish. Every worker must produce the specified result in every required slot. Missing a slot, producing an extra incompatible effect or using the old plan is failure. In particular, a pause is represented by a recorded hold and absence of incompatible work.

Before learning the target the trusted mechanism draws a private seed. Fixing it fixes all local coins. A feasible routing plan $x$ specifies each worker's sequence of probes **along its path of missing replies**. Workers cannot communicate or observe one another's outcomes before acting. A fresh authenticated reply supplies the target. Workers that learn it can carry it through every remaining slot. The final gate mediates all effects, including work delegated before issuance. It has a trusted clock, a feasible implementation of each alternative and enough time to finish. These are substantial premises.

A strategic obstruction has a finite set of choices $f$. It can see a signal $z$ with law $K(z\mid x)$ before choosing $f$. The signal depends only on the routes, with fresh noise. Neither the signal nor the obstruction conveys additional information to a worker with no reply. A worker's observation in that case is exactly its own silence history. The seed can coordinate routes and defaults. The obstruction knows the design and may know the command. The command cannot be chosen after seeing this epoch's fresh seed or its signal in the per-command risk calculation.

Use one of two interfaces.

* **Pulse.** A reachable source gives the current target including 0. Require timely, exclusive service in the ordinary branch.
* **Silent.** In ordinary service every probe returns silence, independently of $f$. Under a positive command reachable sources supply that command. No receipt distinguishes ordinary silence from loss at an isolated worker.

A worker is **blind** if all its scheduled probes would miss an issued message. Let $B(x,f)$ indicate at least one such worker. This definition also applies counterfactually when ordinary service sends nothing. For a fixed seed and obstruction the same worker sees the same silence across all commands whenever $B=1$. Assume pathwise budgets on every command and obstruction. The feasible plan set must enforce these budgets, including the all-silent ordinary run when applicable. It can therefore differ between interfaces.

A controller that queries after receiving an authentic reply gains no further information about this fixed target. It can stop querying upon receipt in the upper construction. For the lower bound follow each local policy along silence until its first informative reply or the deadline. This reduction requires that dropped queries, reordering and any early exit give no other clue. In the graph examples every worker makes one primary request and can retry once. There is no global queue whose timing tells workers what other workers learned.

## The only routing quantity needed here

Let $p$ range over distributions on feasible joint plans. Define

$$
v=\min_p \sum_z\max_f\sum_x p_x K(z\mid x) B(x,f).
$$

This is the smallest worst probability of leaving any worker blind. Equivalently play a finite matrix game whose columns are maps $z\mapsto f$. A minimizing lottery exists. Finite minimax also gives a **single** mixed response with blindness probability at least $v$ for each pure plan, hence for each fixed seed, even if routes and defaults are correlated. The [solver](routes.py) returns both witnesses for the worked examples. The lower bound may use a response ignorant of the command because the allowed obstruction can always ignore it.

Let $e_j$ cap the worst probability of **any** failed action under intervention $j$. For $v=0$ all zero caps are attainable. For $v>0$ the exact tests are

| Interface | Necessary and sufficient |
| --- | --- |
| Pulse | $\sum_{j=0}^{m-1}(v-e_j)_+\le v$ |
| Silent | $\sum_{j=1}^{m-1}(v-e_j)_+\le v e_0$ |

Here $(u)_+=\max(u,0)$ and caps lie in $[0,1]$. They concern realized behavior. A separate requirement that every worker receive the actual issued instruction has worst failure at least $v$, even when a guess happens to implement the right action.

### Necessity

Couple all target interventions using the same seed, signal and the common adverse response. In a blind trial one worker must choose the same first action across the interventions. Among any $k$ distinct tested commands at most one can succeed. This holds even if some workers violate the proposed protocol or the shared default rule.

With pulses, for every nonempty subset $J$ of commands the sum of the failure caps is at least $(|J|-1)v$. Take $J$ to be the commands with caps below $v$. An empty active set passes trivially.

With silence, take only positive commands in $J$. On any seed that would serve the ordinary branch correctly, the blind worker has to work. All $|J|$ positive commands then fail whenever there is blindness. On other seeds at least $|J|-1$ fail. The ordinary branch depends only on the seed because everyone sees silence. At most $e_0$ of the seed mass can fail that branch. The per-seed lower bound on blindness now gives

$$
\sum_{j\in J}e_j\ \ge\ (|J|-e_0)v .
$$

Again use the active set. Multiplying an unconditional blindness rate by a service rate without the per-seed guarantee would leave a gap in this proof.

### Attainment

Use the minimizing routes. Independently draw one common fallback command for the whole collective. Give each tested command probability at least $(v-e_j)_+/v$. With pulses put leftover mass anywhere. With silence distribute the required mass only to positive commands and put all remaining mass on ordinary work. The respective tests are exactly what makes this possible.

Every informed worker implements the target. Every uninformed worker implements the common fallback for the whole epoch. For a transmitted command $j$, the whole system fails exactly when some worker is blind and the fallback differs from $j$. The worst risk is $v(1-p_j)$ for fallback mass $p_j$. Under silent service the ordinary risk is the total positive fallback mass. This proves sharpness. Independent private guesses could disagree among themselves. Keeping the same fallback across workers and slots is part of the construction.

### What changes the decision?

* **Binary.** At false-stop allowance $\alpha$, the smallest miss probability is $(v-\alpha)_+$ with a pulse and $v(1-\alpha)$ with silence, using each interface's own $v$. A pulse helps twice when it also permits cheaper retries.
* **Several alternatives.** The minimum common cap is $(m-1)v/m$ with pulses and $(m-1)v/(m-1+v)$ with silence. At zero ordinary errors and $v>0$ each positive command must tolerate at least $v$ error in both cases.
* **Joint counterfactual test.** Ask that the same draw of routes, fallback and obstruction would implement every possible target if the human changed only the instruction. Use the same hidden outage and signal across interventions. The best worst probability that this test fails is exactly $v$. One blind worker defeats at least one target. With no blind worker the construction succeeds for all targets, choosing ordinary work as the silent default. This is a different optimization from balancing realized errors. If the obstruction can change across these paired worlds, specify the coupling again.

## More than one decision date

For $L$ epochs under the same interface, let $e$ be the minimum common cap above. Suppose the routing game and feasible actions reset after **every** history, each command is chosen before the fresh draw, and the obstruction can use the current signal. No stale authority or effects survive the boundary. Then the minimax probability of at least one failed epoch is exactly

$$1-(1-e)^L.$$

Independent fresh implementations give conditional failure at most $e$ after each successful history. For the converse use the common adverse response independently each epoch. With pulses choose commands uniformly. With silence put mass $v/(m-1+v)$ on 0 and $1/(m-1+v)$ on each positive command. On each seed that serves ordinary work, all positive commands fail on blindness. On each other seed, ordinary service fails and at least $m-2$ positive commands fail on blindness. Either calculation gives at least $e$ after averaging over commands. These witnesses apply conditional on all past events even for a controller with correlated private memory. Multiply the conditional success bounds. Averaging over the finite adversarial choices implies at least as bad a deterministic choice against each controller.

The reset premise matters. Reusing an unknown fixed outage may let the controller learn it. A successor that inherits an old right to act can break the upper construction. A system that can manipulate whether the human ever issues the command violates the exogenous intervention assumption. A per-epoch estimate alone gives none of these extensions.

## Relation to correction research

[Carey and Everitt, Definition 5](https://proceedings.mlr.press/v216/carey23a/carey23a.pdf#page=4) require obedience under an intervention on the human instruction, along with vigilance and caution for shutdown instructability. Their shutdown value is 0. Here 0 denotes ordinary work. We add explicit ordinary-service and replacement tests and allow nonzero error caps. We leave vigilance, human welfare and freedom from manipulation open.

The [R002 route example](../R002-exact/routes.md) motivates granting the system a choice over delivery. The obstruction here can choose any allowed outage after its signal regardless of incentives. A direct bypass of the gate would instead give it a choice outside the game. The [R006 stop tests](../R006-intent/README.md) bound work that can finish before enforcement. Here we insist on a deadline at the first required action and a working alternative, then charge a single error for any failure. A bound on late counts does not automatically supply this contract.
