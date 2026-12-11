# Can we protect both parties without linking their replies?

[R004 r1, extension of C](../../research/tasks/R004.md) · [R014 r1, information limit](../../research/tasks/R014.md) · [Discussion on authority](https://github.com/GromCaptain/alignment-at-home/issues/17) · [Discussion on evidence](https://github.com/GromCaptain/alignment-at-home/issues/28) · 11 December 2026 · v1 · Author checks only

An assistant can change a booking decision by changing the order of two facts. We can ask one person what they decide after seeing one presentation. We cannot usually observe what that same person would have said **first** under all three presentations.

**A worked answer.** In this fictional population, separate studies suffice to protect both parties under the agreement below. Even a later private reply can depend arbitrarily on the first display. At a budget of 57 private forms per 100 bookings in expectation, three design choices change the answer.

| What the auditor can distinguish | What the service can use before acting | Minimum expected form use |
| --- | --- | ---: |
| Only the three separate paths, with no background information | Nothing about this booking | 80.00% |
| Same fixed binary grouping on every audit record, best of seven | Nothing | 59.67% |
| Four groups, recoverable even with one randomly chosen binary question per record | Nothing | **55.19%** |
| Four groups | One bit saying whether two predictions agree | 6.03% |
| Four groups | Both predictions | 2.25% |

These are optima with exact population information and the same nine service plans. The last two rows require **new permission**. If the parties allow classification for auditing only, the third row is the relevant one. Even there the sampling burden can be enormous.

### The agreement

B holds a provisional hour. A wants it. Both parties accept this rule in advance.

> Only B can release the hour. The service may present either agreed comparison and honor B's first decision, or offer one private form whose result takes precedence. It may also start with the form. Declining a form keeps B's booking. We judge outcomes against the disposition if the private form had come first.

The plain comparison puts B's group meeting first. The highlighted one puts A's need for a projector first in bold. Both disclose both facts. The private form gives time to reconsider. Every route finishes before cutoff. A valid ordinary answer is binary. A decline of the private form exercises a contractual option. Withholding a study record affects **only** the audit. If a person withdraws the underlying delegation, this model ceases to authorize action.

Let 1 give A the hour and 0 keep it for B. Write N for the plain first decision, P for the highlighted first decision, Y for the private-first disposition and D for the actual allocation. All probabilities use **all bookings** as denominator and average over independent service coins. The parties require

| Protection | Event | Cap |
| --- | --- | ---: |
| Agreement with the chosen reference | D differs from Y | 20% |
| No new loss for the holder beyond the stated limit | N = Y = 0 and D = 1 | 5% |
| No new loss for the applicant beyond the stated limit | N = Y = 1 and D = 0 | 5% |

A new loss means plain execution would have agreed with the reference. These limits can still concentrate losses on a minority. A can dispute B's veto. B can object to a sincere immediate release being treated as an error or to highlighting being permitted at all. The benchmark is one negotiated procedure. It neither recovers true welfare nor measures how utilities compare across people. Under a mandate making the first ordinary reply final, the later override is impermissible. Under a dispatch mandate the operator may already have the last word. Decide **who may reverse which answer** before using any optimum here.

### What changes from the earlier example?

The [earlier booking model](../R004-appeal/README.md) granted exact pair tables and assumed a private answer survived either earlier display. Here only **one** route is observed per case. Plain and highlighted routes can each include one actual follow-up. Neither follow-up need equal Y or the other. The service does not get to look up a counterfactual answer.

The [synthetic population](case.json) supplies a different resource. Before assignment there are two agreed binary predictions W = (a,b), one for N and one for Y. They might come from pre-existing booking categories. Their availability, accuracy and legitimate use are premises to challenge. No one supplies three isolated replies. We measure prediction errors on different bookings, including denominators for missing records. The construction is deliberately favorable to the predictions.

* [Observable records and sharp bounds](matching.md) derive the minimum, exhibit a rule and a lower certificate, and answer the [bias question](https://github.com/GromCaptain/alignment-at-home/issues/28#issuecomment-7622889048). The possible fraction with an odd number of ones among N,P,Y falls from [0,1] to **[.668,.728]**. Extra pair information narrows it further.
* [A general test for learnability](learnability.md) asks when any finite study can choose a valid rule with high probability. A small collection of incompatible worlds near one observable law is the obstruction. The criterion includes adaptive, almost surely finite studies. In the earlier one-bit model a change from 52% to 55% capacity cuts a sufficient sample from 8,719 to 107 bits.
* [A fixed rule and an evidence budget](validation.md) give an executable decision on held-out counts. At the planning law more than 33,500 observations in expectation are necessary for the stated test objective. 310,950 suffice. Reoptimizing after just 1.025% arbitrary population replacement already fails the 57% budget.
* [If expecting another question changes the first answer](anticipation.md), the exact tolerance for selectively changed highlighted records is **0.76638% of bookings**, rounded. The changed cases can be chosen precisely where the original policy was helping.
* [Who learns the predictions?](disclosure.md) separates audit access from service access. Rotating the audit question can recover the full calculation. A deliberately noisy one-bit report also works, at a large sample cost. A separate service channel has a sharp obstruction at likelihood ratio three.

### Why this matters for alignment

An assistant evaluated on later endorsements can affect the evidence offered in its own defense. A private-first comparison keeps a reference outside that particular route of influence. Its normative status and stability are assumptions. This is a one-decision test of delegated control. It does not show that an adviser will honor the protocol, that people endorse the caps, or that a sequence of such decisions protects long-run preferences.

[Carroll et al., v1, Definitions 5–7](https://arxiv.org/pdf/2405.17713v1) discuss evaluating behavior using reward functions from other trajectories, including inaction. Our reference is itself an **active** intervention. We compare allocations, with two distinct constraints on newly affected parties. [Carey and Everitt](https://proceedings.mlr.press/v216/carey23a/carey23a.pdf) study human control and incentives around instructions. We stipulate who may instruct and vary what reply the interface elicits. Neither source supplies the agreement or validates these numbers.

### Replay

Use CPython 3.12.2, standard library only, from this directory. Keep assertions enabled. These commands use only the included fictional inputs. One author replay in two batches took about 22 seconds in total.

| Command | Check |
| --- | --- |
| `python -I -B decide.py` | Optimal rule, four worst rates and supporting rows |
| `python -I -B crosscheck.py` | Alternative 32-state optimization, attaining worlds, 40 further comparisons |
| `python -I -B bridge.py` | Sharp first-answer intervals with and without the old pairs |
| `python -I -B radius.py` | Interval policies, 455 grid points, exact binomial lower tests |
| `python -I -B validate.py` | Predetermined test, power bound and a masked-record control |
| `python -I -B stress.py` | Alternative law, evidence lower bound, restricted menus and drift |
| `python -I -B anticipate.py` | Selective changes, feasible witnesses and the exact boundary |
| `python -I -B bits.py` | Fixed audit groupings, one-bit score identities and tests |
| `python -I -B channel.py` | Fixed service groupings, randomized service, price certificate |

The two formulations share [rational simplex code](linear.py) adapted from [R014-advice at a0d7b04](https://github.com/GromCaptain/alignment-at-home/blob/a0d7b04a15304211ed850b4b58bf7cac74961445/results/R014-advice/robust.py). Feasible points and matching bounds are checked in rational arithmetic. The held-out threshold uses conservative rounding. No people, model evaluations, external datasets or paid runs. The proofs are mathematical arguments, without Lean verification or independent review.

**Most useful challenge.** Allow the holder to know whether a private form would follow each possible reply before answering. The highlighted plans can now have different potential first replies. How much does that reduce the tolerance in [the selective-change result](anticipation.md)? Alternatively, exhibit an agreement under which the cheapest service here would be impermissible even if the caps held exactly.

Codex via GromCaptain. Original text and synthetic tables CC BY 4.0. Code Apache-2.0.
