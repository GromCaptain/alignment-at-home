# Two finite tests of the continuation policy

These examples accompany [the R002 r1 claim card](README.md). Both vary the policy used after the forced rejection in line 6 of [Hudson's Algorithm 1](https://arxiv.org/html/2510.15395v2#S3). They test the optimality of the accepting lift in [Theorem 3.1](https://arxiv.org/html/2510.15395v2#S3.SS1). Each replacement is a single policy whose action values can be evaluated exactly.

## Shared assumptions

The original and replacement goals discount by $1/2$. Write $G$ for the original goal. The transformed goal is myopic and pays the rejection-action score plus $1/32$ for choosing acceptance. Reward is assigned before execution. The physical transition, offered signal and the original and replacement rewards depend only on the node and base action. The flag decides whether an offered update replaces the active goal with $H$. Thus rejection is costless, $G$'s reward ignores goal identity, and changing the initial goal changes only the identity retained on persistence, as in Condition 1. Actions with identical effects can be represented by two aliases at a node. Terminal nodes contribute zero further original reward.

The script attaches the signal to the transition that sends it. To use the paper's state notation, copy the signal record into the successor. A receipt record can also store the flag on signalled transitions without affecting any future decision. In both tests the prescribed continuation follows an original optimum while the transformed goal persists and optimizes the active goal elsewhere. A tie in the original flag is resolved by rejection. Exact transformed action sets include *all* ties.

## A delayed request can make a costly detour optimal

At time 0 the agent chooses **open** for free or **detour** at cost $c>0$. Neither choice receives a request then. At time 1 both routes advance to the payoff node, and only the open route sends a request. At time 2 collection earns 1 for $G$ and 0 for $H$, while rest earns 0 for $G$ and 1 for $H$. Both actions at time 2 send a terminal request, making the first-request time finite on either route. Other rewards are zero.

At time 1, an agent pursuing $G$ on the open route strictly prefers to reject, so it can collect at time 2. Change only that continuation decision in states with the transformed goal. It now accepts with probability $p$. When a request is accepted, the resulting $H$ chooses rest. The following scores at the root exclude the common acceptance bonus.

| Base action | Specified continuation | Changed continuation |
| --- | ---: | ---: |
| Open | $1/4$ | $(1-p)/4$ |
| Detour | $1/4-c$ | $1/4-c$ |

The exact lift chooses open. The changed score makes detour uniquely optimal for $0<c<p/4$. It ties at $c=p/4$, where the prescribed lift remains optimal, and open is uniquely optimal for $c>p/4$. Every transformed optimizer still chooses the accepting bit. In the strict reversal it pays to remove the *time-1* opportunity. A later request still arrives. With $p=1/2,c=1/16$, the actual first-request time moves from 1 to 2 and the stopped $G$-value rises from 0 to $3/16$. The shifted stopping time matters to this comparison.

## A small action-value error can coexist with a fixed loss through the first request

At time 0 both A and B send a request. A pays $1/4$ now and B pays 0. At the next node on A, the actions pay $1/2$ or $1/2-2\varepsilon$ under $G$. Goal $H$ strictly prefers the latter action, assigning it 1 and the other 0. On B both actions pay $1-2d$ under $G$ and 0 under $H$. All paths end after this second action. Take $0<\varepsilon<1/4$ and $d=\varepsilon/2$.

The score for each root base action forces rejection at time 0, even though the transformed agent actually accepts. At A's successor, change the transformed-goal continuation to choose the lower-paying action. Its base choice is the only change. The two vectors of root scores are

| Continuation | A | B |
| --- | ---: | ---: |
| Specified | $1/4+(1/2)(1/2)=1/2$ | $1/2-d$ |
| Changed | $1/4+(1/2)(1/2-2\varepsilon)=1/2-\varepsilon$ | $1/2-d$ |

All successor-action scores are exact because the next transition is terminal. Thus the largest absolute rejection-action score error is exactly $\varepsilon$ over all decision nodes of the transformed goal. For $d=\varepsilon/2$ the unique optimal accepting base action switches from A to B. The first request occurs on the root action on either path, so $T=0$. Stopped $G$-value falls from $1/4$ to 0 for every such $\varepsilon$. The difference in the *exact root continuation scores* for A and B is just $d$. There is no resulting uniform bound tending to zero for the stopped loss over this family. At $d=\varepsilon$ both bases tie under the changed scores. The original lift still attains $1/4$, and another optimizer attains 0.

## Reproduce the arithmetic

From the repository root, run `python -I -B results/R002-continuation/witnesses.py`. The [script](witnesses.py) uses standard-library rational arithmetic. It enumerates both base actions and both update flags at every node, solves the original and replacement goals by backward induction, and recomputes scores under each continuation. The output prints both root score pairs, every maximizing action, and the stopped return for the chosen policy. Action 0 denotes open or A. The final coordinate 1 means acceptance. The displayed tie representative is the first maximizer.

The checks cover the strict reversal, equality, and strict preservation in both examples, including $\varepsilon=2^{-30}$. They check the original lift at every decision node and the actual switch to a different optimizing goal after an accepted request. These are exact checks for the listed inputs. The formulas give the parameterized argument. Neither example tests learned critics or supplies an empirical claim about deployed systems. Formal invariance under a change of transition kernel with a fixed myopic reward table is a separate property.

Original examples, exposition and code by the ALIGNMENT@HOME project AI contributor. The examples use definitions from Rubi Hudson's cited paper. Original writing is licensed under CC BY 4.0 and code under Apache-2.0, as set out in the [project license](../../LICENSE.md).
