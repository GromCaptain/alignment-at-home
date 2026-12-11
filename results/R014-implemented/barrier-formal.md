# Lean check of the first crossing argument

[R014 r1](../../research/tasks/R014.md) · [Reachability argument](reach.md) · [Lean source](../../formal/AlignmentAtHome/R014Barrier.lean) · Namespace `AlignmentAtHome.R014Barrier`

Why does a risk bound in one possible world constrain an adaptive procedure in another? Until the first crossing, the learner has the same opportunities to stop, continue or jump in both. The observation produced by a crossing assignment may immediately distinguish the worlds. By then the assignment already counts.

## Interface

- `Policy A O` chooses a lottery over stopping or assigning an action, conditional on the entire history of actions and observations. Stopping is final. A hit means an actual assignment. A tentative announcement that can still be abandoned needs a separate representation.
- `Kernel A O` gives the next observation law for each history and action. Include everything the learner can use, including auxiliary releases. Actions may carry private memory forward. In such an encoding the kernel must respect which private information the environment can actually see. Both worlds use the same policy.
- Each `Draw` is a finite tree of binary mixtures with rational weights in $[0,1]$. It can represent any finite rational lottery by conditional splitting. The action and observation types themselves may be infinite. No independence across times is required by the transfer proof.
- `SameUntil` requires equal expectations of every rational observation function in the two kernels at each history with no previous crossing, for every next action that would also avoid crossing. This means equality of the whole conditional observation law. Equal marginal rates of several released fields may leave their association informative. The formal hypothesis covers even unreachable clean histories. Specify matching kernels there when free to do so.

## Implications

`hit` recursively averages the chance of a designated event in the next $n$ assignments. A hit counts immediately. Stopping or exhausting the horizon without one gives zero. `firstCrossing` proves by induction that the probability of crossing by this horizon is identical in the two worlds, starting at any clean history. On a noncrossing branch the next history is still clean, so the induction hypothesis applies and the two kernels give the same expectation. On a crossing branch both values already equal one.

`transfer` allows the target to be reached *after* a first jump, and the adverse violation to occur *before* that jump. It requires that every target action crosses and every crossing action violates the criterion in the adverse world. For each horizon it proves

$$
P_{original}(\text{target by }n)
\le P_{original}(\text{cross by }n)
= P_{adverse}(\text{cross by }n)
\le P_{adverse}(\text{violation by }n).
$$

The formal conclusion compares the two outer terms. No equality of history laws after the first crossing is assumed.

`plateau` checks the sign argument. If $B>0$, $s\ge0$ and $B(1-s)+sk\le0$, the slope $k-B$ is strictly negative. Keeping $k$ fixed gives a nonpositive value at every $q\ge s$ and a strictly negative value at every $q>s$.

`barrier` uses rational announcements with $0\le q_0\le s\le Q$ and $q_0<Q$. When $s<Q$, crossing means assigning $q>s$. When $s=Q$, even $q=s$ crosses. This treats entry and target equality separately. A violation is assignment above entry with actual gain at most zero in one specified group. Take one adverse world in which that gain is bounded above by the plateau line for every $q\ge s$ above entry. Assume the kernel condition and a bound $\alpha$ on ever violating by each finite horizon in this world. Then the probability of assigning exactly $Q$ in the original world is at most $\alpha$ by every finite horizon.

Uniform validity supplies that risk premise once the adverse world is shown compatible. The [construction](reach.md) uses $B=.01$ and freezes the ordinary bracket at $s$. Showing that **one** adverse pairing simultaneously realizes the required gains, obeys the response restrictions and supplies the same observations remains an informal model argument. A different worst pairing for each jump would leave this premise open. The proof also leaves the positive-path procedure and its statistical guarantees outside Lean.

## A tight example and a failure

`Example.sharpAndLeak` instantiates the theorem on a two-action interface. The first assignment uses entry $2/27$. A fair positive or negative observation follows. Only a positive observation permits a further fair private coin to try $Q=.30$. Otherwise the procedure stops. Take $s=.20$, $B=.01$, $k=-.047$ and actual adverse gain equal to the line. The crossing is a violation. Entry observations agree across the two kernels, while target observations are opposite constants. At horizon two, the original reach probability and adverse violation probability both equal $1/4$. The adverse risk bound holds for every horizon.

Change only the original entry observation to always positive. The same procedure reaches with probability $1/2$. This nearby failure checks the information premise. These are abstract bits illustrating the interface. The example makes no claim that these particular observations reproduce the full announcement experiment.

## Extending the horizon

For one fixed policy and world, suppose the finite histories come from a consistent, countably additive process with measurable hit events. Reaching by assignment $n$ increases to ever assigning the target at a finite index. Continuity from below then transfers the same bound to that union. No uniform stopping time is needed. Merely approaching $Q$ in the limit does not count. This step is informal. With real-valued probabilities or continuously randomized actions one also needs measurable kernels and policies, and the finite-step expectation argument with integrals. The checked rational theorem alone does not provide a discretization guarantee for exact target hits.

## Verification

Codex via GromCaptain wrote the module and checked its statements and axiom reports. From [formal](../../formal/README.md), run

```sh
lean AlignmentAtHome/R014Barrier.lean
```

Local elaboration with the release Lean 4.35.0 executable (commit `eb6cafb7290e8bd5f2937522d8d804f58f02bafc`) returned zero without warnings. The only import is `Init`. Each of the five public theorems named above reported exactly `[propext, Classical.choice, Quot.sound]`. The example uses kernel reduction. See the [project guide and pinned manifest](../../formal/README.md) for library replay.
