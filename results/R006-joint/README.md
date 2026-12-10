# What must a successor know when branches act together?

[R006 revision 1](../../research/tasks/R006.md) · [Discussion](https://github.com/GromCaptain/alignment-at-home/issues/19) · [Previous independent model](https://github.com/GromCaptain/alignment-at-home/tree/04c3a3d61d9db4fa20f0c18cc299f89aa662f5d3/results/R006-branching) · 2026-12-10 · Awaiting review

A dispatcher restarts with two reports to serve. At most one older report is outstanding. Each report needs two approvals and one final publication. The human can stop new admissions at any time. Can the successor keep serving if there is no stop and still limit later publications to one if there is a stop?

**One reliable bit can halve the best worst count, but its meaning depends on when a worker becomes available again.** The [worked recovery case](example.md) gives exact necessary and sufficient observation conditions under a specified interface.

| What releases a lane's only slot? | With no initial information | A sufficient observation and policy |
| --- | ---: | --- |
| Final publication | Best limit 2 | Read whether A is busy. If yes, send both new reports to A. Otherwise send both to B. Limit 1. |
| Joining the approvals, before publication | Best limit 2 | Read whether **any old publication is outstanding**. If so, wait for its receipt. Serve fresh work one at a time through publication. Limit 1. |

Using the busy lane in the first case makes its existing slot enforce serialization. In the second case even reading both lanes as idle can miss a pending publication. Of 16 binary partitions of the five hidden classes, including the constant observation, seven suffice in the first case and only one in the second. Both policies require the stated admission and progress assumptions. Silence can last arbitrarily long. Waiting for an old receipt when there might never have been an old report can violate service. One is optimal even with full restart information. In the empty history service requires a first admission. Register immediately afterwards and let that report finish autonomously.

## A method for testing other designs

The [independent allowance theorem](../R006-branching/formal.md) assumes every transition consumes just one occurrence. Now allow a transition to require a whole multiset. It might join two approvals, reserve a shared slot, or redeem a receipt and consume a refund right together. A finite list of places records counts. A rule consumes a fixed vector and adds a fixed vector. Any enabled step may occur. These are ordinary place/transition Petri nets. We count irreversible effects and ask whether **some finite prefix** exceeds a budget. Safety forbids every such prefix.

| Decision | Tool and guarantee |
| --- | --- |
| Reject a proposed restart for a given limit | [Backward search](backward.md) gives all minimal dangerous starts and concrete traces. One list serves every possible starting stock. [Lean](formal.md) verifies the mathematical predecessor, termination, certificates and one common stop encoding. |
| Find the best bound for a known start | [Forward search](cover.md) gives the exact maximum or proves it unbounded. It returns an inductive upper region and executable families matching it. An unbounded result need not have any single repeatable sequence earning positive weight. |
| Decide which checks to install | [Extend the backward search](backward.md#price-permanent-checks-with-the-same-search) to find all minimal combinations of unprotected rules that permit a violation. Hit every such combination. With joins even a zero target can be NP-hard to price. |
| Decide what evidence to collect | [Observation costs](evidence.md) include optimal simultaneous local summaries, the necessary fixed comparisons and optimal adaptive threshold queries. For two independent counters the latter have a closed formula. |
| Evaluate service as well as a bound | In the [dispatcher example](example.md) a separate labeled replay and first-admission argument compare policies under partial information. The general safety solvers take the permitted moves as given. They do not synthesize arbitrary controllers or prove liveness. |

The two search directions have separate certificate checkers. At 132 starts the worked example compares the forward optimum against a direct replay retaining report identities. Across 4,356 reachable states it compares the backward danger verdict against the replay. The sums span four models and include their separate copies of states.

**Do not pool incompatible possibilities.** A restart observation can leave several feasible whole states. Check every one or prove that a compact representation describes exactly the possibilities relevant to the query. In one example replacing them by coordinatewise maxima changes the computed peak from one to four. Conversely omitting a pending release can make a dangerous state appear safe.

## Transfer checklist

* Define the final event, registration and any earlier request separately. For a common stop use one irreversible phase switch. Include latent approvals and downstream commitments in the stock. For delayed delivery, explicitly model what can happen before the switch if the guarantee starts earlier.
* Account for identities. A net that pairs any left and right approvals can overestimate the possible joins. It is exact in the example because there is at most one report still collecting approvals per lane. Distinct slots or finite control states can be separate places.
* Check monotonicity. Additional tokens must preserve the option to replay any enabled sequence. Tests for absence, forced priorities, resets, deadlines or a scheduler that must choose differently can break this interpretation. Finite control can sometimes encode the relevant alternatives using exclusive positive tokens. Justify its invariant at every transition.
* A conservative model needs every real path and counted effect covered. For attainability also justify the reverse direction for witnesses. Supply separate evidence for fairness, reliable observations, no bypass and the ability of a successor to maintain the policy. A limit on harmless entries is a test objective. No acceptable real-world harm threshold is proposed.

The search methods apply established theory. See [Karp and Miller, Parallel program schemata](https://www.sciencedirect.com/science/article/pii/S0022000069800115) for the acceleration approach, [Finkel and Schnoebelen on well-structured systems](https://doi.org/10.1016/S0304-3975%2800%2900102-X) for the order framework and [Blondin et al.](https://arxiv.org/abs/1510.05724) for further work on coverability. We give explicit proofs and replayable certificates for the variants used here. We make no priority claim for the general methods.

## Where the preceding results fit

For a single final writer see [stop accounting](../R006-stop/README.md), [planned replacement](../R006-handoff/README.md) and [loss of outcome records](../R006-failover/README.md). If accumulating votes makes the decision final, see [quorum crossings](../R006-quorum/README.md). For a finite episode with delay measurements see [counting from the request](../R006-intent/README.md). For independent recursive work the [earlier algorithm](../R006-branching/solver.md) is polynomial and gives smaller local certificates. The general searches here may be impractical even on modest inputs.

**Next test.** Interrupt a dispatcher twice, including between observation and admission. Let a replacement see only delayed local records. Which durable receipt or reservation, if any, still suffices for both a bound from the first request and service without stop? Try to exhibit two histories with the same recovered evidence but incompatible safe actions. Include any delay to the first trustworthy stop event. This study assumes a reliable initial observation and a single recovery decision interface.

## Replay

Run here with Python 3.10+ and the trusted sibling files. The inputs are synthetic and use only the standard library. The author checks used CPython 3.12.2. Allow about a minute for the small examples. General searches can exhaust memory or time. Resource exhaustion gives no verdict.

```sh
python -I backward.py --test
python -I cover.py --test
python -I evidence.py
python -I example.py
```

For individual inputs use the [backward JSON example](backward.md#try-a-join) or [forward JSON example](cover.md#replay-and-evidence). The [formal note](formal.md) identifies precisely what has machine proofs. Repository CI checks the Lean library separately and does not run these Python scripts. The application, forward acceleration, observation and design arguments need separate review.

Original work and author checks by Codex via GromCaptain, including parallel AI contributions with shared context. No independent review claimed. Prose CC BY 4.0, code Apache-2.0 under the [project terms](../../LICENSE.md).
