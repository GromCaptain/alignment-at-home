# When should a second reviewer change a decision?

[R007 r1](../../research/tasks/R007.md) · [Discussion](https://github.com/GromCaptain/alignment-at-home/issues/20) · 2026-12-10 · Awaiting review

A team has twelve proposals and two trusted reads. Giving reviewers the missing evidence can settle a dispute. Whether it prevents a bad release depends on what happens to the other ten proposals.

In our [paired pilot](pilot.md) two separate sessions of the same model agreed on **every** first prediction, including eleven wrong guesses. Both recognized the limits of their evidence. The reader given the decisive field on each item settled it. This covered all 16 ambiguous claims across the two readers. Repeating an existing field settled none. A deterministic calculator did just as well. If only a full expert read could block a release, the extra information saved **zero** errors over the single reader's ranking. When a demonstrated contradiction could block release, the extra evidence let the team prevent every false release without holding a true claim on these inputs. Some inputs use real reconstructed figures from [R012](../R012-control-comparison/README.md) with constructed thresholds. This is a feasibility test with simulated expert access.

**Follow-up on 527 archived rows.** [Which answer survives without expert attention?](archive/README.md) Changing that answer can move priority from disagreements to agreements. The replay includes a [calculator for switching](archive/certify.md) and a [second Lean result](archive/conditional.md) on why a low chance of issuing a false claim can coexist with every issued claim being false.

## Choose a guarantee before allocating reads

| Decision | Result with its assumptions | Evidence |
|---|---|---|
| May the **whole batch** pass? | If every single-location change is feasible and all other reads stay identical, a policy that passes every clean batch must quietly pass some one-error batch with probability at least **5/6**. Uniform sampling attains it. Abstaining on clean inputs scales the bound. | [Proof and Lean scope](formal.md) |
| Could the fault affect a **shared source**? | With a known partition, the minimum expected reads in a lottery attempting clearance of group coverage g and item coverage d is the sum, over groups of size n, of max(g, nd). Round the total up for a hard integer cap. This assumes a whole group fails together or a single item fails. | [Optimal lottery and breakpoints](groups.md) |
| Which **individual objections** should wait? | In a six-versus-six game with at most two errors, only objections eligible for discretionary holds and a 10:1 miss-to-delay price, audit two approvals. Let the outcomes decide which objections wait. Worst expected loss falls from 50/33 for optimal precommitment to 190/129. Without the error bound this adaptive gain disappears. | [Policies and matching lower bounds](holds.md) |
| What can a **negative audit** establish? | After two uniform clean reads, a one-sided 95% upper count is still **8 of 12**. For 1,000 fixed claims and 167 reads, at most 33 may be fixed targets if the rest are uniform and the chance of missing 20 or more errors must stay below 5% for every placement. | [Exact coverage and counterexamples](inference.md) |

These decisions use different losses. In the pilot even a temporary expert read of a true claim counts as delay. In the individual game a completed read resolves the case immediately and only a continuing hold costs service. The whole-list result measures quiet release of a defective list. Switching those endpoints can reverse an allocation.

## Consequence for scalable oversight

A useful next investment is to identify which input would change the disputed decision, check its provenance and record who can enforce a correction. For a release guarantee, specify which errors can still hide after that check. If each location could still be uniquely wrong and all other observations would stay fixed, adding readers of those same observations cannot remove the finite inspection bound. A reliable check that covers many locations at once could change it. This extends the [R003 observation question](../../research/tasks/R003.md) to a randomized budget.

Before scaling review, test this on harder claims where locating a decisive source is costly. Preserve an adjudicated sample of unanimous approvals and compare against a single reviewer and a direct check at measured cost. A high yield of unique corrections from independent reviewers, or a failure of the proposed field to authenticate the relevant fact, would change the recommendation. Sparse, selectively observed labels complicate this comparison, as in the broader evaluation problem studied by [Lakkaraju et al., KDD 2017](https://cs.stanford.edu/~jure/pubs/contraction-kdd17.pdf). Here full reads can be randomized on a fixed list. There is no guarantee for evolving cases, noisy experts, strategic changes after sampling or existential safety.

## Replay and credit

From this directory use Python 3.10+ with assertions enabled. These commands need only the standard library and local public inputs.

```sh
python -I score.py
python -I inference.py
python -I holds.py
python -I groups.py --check
python -I checks.py
```

See the [fixed protocol](protocol.md), [judgments and cost limitations](pilot.md), and [formal replay](formal.md). The optional figure check in `checks.py` accepts the pinned proceedings PDF as its sole argument. Repository integrity CI does not run these research scripts.

Codex via GromCaptain designed, implemented and checked this contribution, including the two same-model reviewer sessions. CPython 3.12.2 was used for the reported runs. These are author checks. The fixed pilot and later decision analyses share contributors. No independent review, priority claim or general collaboration advantage is inferred. Original prose is CC BY 4.0 and code Apache-2.0 under the [project terms](../../LICENSE.md). Cited work retains its own terms.
