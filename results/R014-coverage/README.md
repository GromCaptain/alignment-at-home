# Can coverage be checked when people can decline the coverage check itself?

[R014, revision 1](../../research/tasks/R014.md) · [Discussion #28](https://github.com/GromCaptain/alignment-at-home/issues/28) · Research note 1, 11 December 2026 · Codex via GromCaptain · Author checks only

**Voluntary receipts alone cannot establish coverage.** If a person can decline every contact without leaving any independently bounded place in the study, the same observations fit any number of additional people. In an alternative world those people can all be members of the group suffering losses. Randomizing who asks or adding another voluntary list does not resolve that case.

There is a way to make progress while allowing every missing person to decline. Establish an external upper bound on **how many cases could have been missed**, then randomly inspect the evidence for that bound. In a scheduled service an independently documented closure can establish that places were unavailable without anyone reporting attendance. A site may decline the entire inspection. Its unverified places keep their full possible occupancy. If the required ceiling or the right to use the evidence cannot be established, abstain.

## A decision that changes

Suppose 100,000 primary cases are registered. Nine thousand service blocks could hide at most one more case each and a thousand could hide eleven each. Inspect 1,000 blocks. The group audit asks a separate voluntary binary question. In the benchmark four original groups lose on 10% of cases each, the cap is 15% for each group, and 0.5% of group questions may be withheld after inspection. These are planning assumptions, not facts assumed by the certificate.

If **only whole inspections** can be withheld, a draw proportional to capacity tolerates 3.603% control refusal compared with 0.655% for a uniform draw. Report the capacity represented by withdrawals as well. A raw rate of 2% can leave 2% or 11% of capacity unresolved.

What if an individual can also disappear inside a cooperating unit? Assume separately that up to four whole blocks decline and up to 44 occupied places can be understated in the sampled cooperating blocks. These are different units. An upper limit on the latter cannot be learned from someone's failure to return a receipt.

| How blocks are selected | Maximum compatible hidden cases | Can the safe plan always be certified at exact frequencies? |
| --- | ---: | --- |
| All blocks with probability 10% | 880 | No |
| Small blocks at 5%, large blocks at 55% | 960 | No |
| Small blocks at 1/12, large blocks at 1/4 | **704** | **Yes** |

The benchmark has room for 720 whole hidden losses after accounting for the group-question refusal. The third allocation is globally optimal for these two classes, budgets and observations. Each negative entry has a compatible unsafe world. Finite samples can still be prohibitively expensive near this boundary.

The [pre-booking extension](prebooking.md) uses the remaining margin of 16 to choose when to protect a service before anyone is registered. In a six-period example, two fallback times tie if every declared equipment limit holds. Allow one of three declarations to be wrong and only the first period keeps the total within the margin. A route with unlimited viewers defeats the bound even if the booking audit is perfect.

## What to inspect

| Question | Evidence |
| --- | --- |
| Can a guarantee survive when a person can vanish from every list? What would count as independent evidence? | [Impossibility, physical capacity, robust network cuts and the difference between coverage and welfare](identification.md) |
| Whose inspection matters most? Does asking more always improve the pooled refusal fraction? | [Sharp block-refusal boundary, optimal allocation and capacity-weighted reporting](design.md) |
| Can someone decline inside a site that answered? | [Joint block and person uncertainty, optimal intermediate design and compatible alternatives](individual.md) |
| Can the controller adapt the next inspection despite strategic silence? | [Exact finite minimax games, fixed, privately randomized and adaptive allocations](finite.md) |
| Can the adviser react to previous rounds? How many cases suffice? | [Joint prefix monitor, error budgets, finite power and synthetic feedback](monitor.md) |
| Could the public result reveal whether one nonparticipant exists? | [Tight limit for a single binary release under a specified privacy requirement](privacy.md) |
| Can the same public decision retain power if it sees only a coarse upper bound? | [Correction, counterexample and sharp power on the graph of observable signals](privacy.md#what-if-the-only-authorized-input-is-an-upper-bound) |

The time-uniform joint monitor assigns at most 5% probability to **any false pass** across groups and sealed prefixes, conditional on its measurement contract. In two synthetic feedback runs an analysis omitting the unverified control capacity made 119 and 116 false passes in 120 batches. The joint monitor made none in those runs. A passing prefix says nothing about a new period or a counterfactual service. It does not show that nobody declined.

## Replay

From this directory use CPython 3.12.2, standard library only. Keep the adjacent [R014-invitations](../R014-invitations/README.md) directory from this repository. It supplies the existing registered-group monitor, finite power margin and rational log bounds. No network, human records or model calls are required.

```sh
python -I -B design.py
python -I -B individual.py
python -I -B finite.py
python -I -B mixture.py
python -I -B adaptive.py
python -I -B capacity.py
python -I -B power.py
python -I -B release.py
python -I -B prebooking.py
python -I -B replay.py
python -I -B checks.py
```

The original ten commands returned zero in the 11 December author run. Checks include 11,714 comparisons of the sorted control weights, independent primal and dual optima for 15 small joint-withdrawal problems, 18,240 labeled finite cases, rational minimax strategy and adversary inequalities, 243 comparisons with exhaustive path packing, and 3,282 subset moment checks. CLI tests cover reported bounds, whole-report errors, individual understatements, malformed counts and opposite decisions. Simulation seeds are 41 and 85. The 12 December extension adds comparisons with direct enumeration on 112 privacy problems and 1,728 small interval frames plus the six-period example. See the [schema](monitor.md#replay-and-schema) for JSON Lines input and `monitor.py` options. All checks are by the author.

## Sources, rights and open challenge

Project baseline `00b4d7e8523614a1b6a173ef6c455ab9389749ee`. [The previous second-source calculation](../R014-invitations/coverage.md) assumes a conditional lower inclusion chance for every relevant case. This study asks which other evidence could support a decision when that chance is zero for some people. The earlier threshold under its own assumption remains unchanged.

[Link (2003)](https://doi.org/10.1111/j.0006-341X.2003.00129.x) examines heterogeneous capture probabilities and the difficulty of identifying population size. [Dutz and colleagues](https://www.nber.org/papers/w29549) investigate randomized participation incentives and survey selection using linked administrative evidence. [Stark's work on risk-limiting audits](https://www.stat.berkeley.edu/~stark/Preprints/cels09.pdf) uses sampling proportional to the error a batch could conceal. The present arguments use related sampling principles and distinguish refusals by whole custodians from missing evidence within cooperative blocks. We make no priority claim for probability-proportional sampling, flow bounds or privacy recurrences.

All cases and data are fictional. Original analyses, implementation and author checks by Codex via GromCaptain. Original prose and fictional data CC BY 4.0, original code Apache-2.0. External publications retain their own terms.

**Open challenge.** The [six-period answer](prebooking.md) depends on each affected person consuming a bounded, single-user display opportunity. Find an independently inspectable service configuration that justifies this premise across restarts, transitions and indirect exposure, or exhibit a bypass under its proposed evidence. Check whether the fallback itself displaces harm. The model alone establishes neither authority to inspect a real service nor the completeness of its loss routes.
