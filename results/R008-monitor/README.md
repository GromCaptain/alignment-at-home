# When a network can read the right answer and still choose the wrong one

Follow-up on English inference. [Can a monitor catch mistakes when we do not know the shortcuts?](../R008-transfer/README.md)

[R008 r1](../../research/tasks/R008.md) · [R005 r1](../../research/tasks/R005.md) · [R007 r1 application](votes.md) · 10 December 2026 · Awaiting review

**Test joint failures before trusting a monitor.** We trained small
networks to choose the correct side of a card. With two misleading
cues, a linear probe recovered the correct side on every test input
of twelve networks. The networks themselves chose it only **55.2%**
of the time when both cues were wrong. Even the best fixed edit along
that scalar signal could not explain all their decisions.

There are two ways to repair this example. Change which mistakes the
cues make together during training, or use differently chosen labels
to replace the final decision. If the overseer may only veto, it can
run out of service capacity even with perfect information. The right
experiment therefore depends on what the overseer can change.

## Change the training examples

The true side is mark times key, a two-sign parity. Stripe and background
are easier shortcuts. Six other signs give context. Hold out entire
contexts. Each run gets 128 training examples and a single hidden
layer. Pair initial weights and training order across designs. In the
three middle designs below, each shortcut is wrong exactly one quarter
of the time even within each mark and key. Only the arrangement changes.

| Training design | Both cues wrong in training | Test accuracy with both wrong | With just background wrong | With just stripe wrong |
|---|---:|---:|---:|---:|
| Always aligned | 0 | 0% | 44.8% | 54.6% |
| Reverse stripe alone | 0 | 0% | 0% | 100% |
| Errors apart | 0 | 55.2% | 100% | 100% |
| Crossed | 16 | 100% | 100% | 100% |
| Errors together | 32 | 100% | 100% | 100% |
| All cells equally frequent | 32 | 100% | 100% | 100% |

All six scored 100% when both cues were right. Each test column covers
64 inputs per seed and twelve paired seeds. Crossed improved on apart
in all twelve. See the [design record](plan.md), [training and hand
check](training.md) and [full measurements](measurement.md).

* **How few changes?** In [216 further fits](dose.md), rearranging
  eight rows to include four joint reversals raised tanh accuracy on
  double reversals by 49.61 percentage points. ReLU gained only 0.78
  points from a much higher starting point. The same note constructs
  networks agreeing on every single-reversal logit and disagreeing
  on every double. This limits inference from behavioral tests alone.
* **How strong is the repaired result?** For the twelve tanh networks
  with four joint examples, [rational bounds](box.md) certify the
  correct decision for every semantic combination and every real
  context in the six-dimensional cube with
  coordinates from −1 to 1. [Integer conversion](integer.md) preserves
  correctness at the tested 5, 6 and 8 bits. Four bits break two
  networks, including a failure missed by testing all context corners.
* **Would pair coverage suffice?** In [60 three-cue fits](triple.md)
  we held even the full pair tables fixed. Adding triple reversals
  improved triple accuracy in eleven seeds and tied in one. At maximum
  overlap one seed deteriorated. For ten baseline networks, the missing
  overlap at use can switch a 5% release decision with all pairs fixed.

These are 348 main and extension fits, excluding pilots, readouts and
reruns. They share a generator. The certificates concern fixed weights.
None establishes that a learning procedure will find a safe policy.

## Inspect or replace the decision

A probe is a fitted decoder of hidden activations. On the apart networks,
moving just its score to the value from a matched donor changed the
choice in 64.5% of mark reversals. Is that evidence of a stable mechanism?

* [Geometry](geometry.md) gives the exact range of flip counts under
  bounded changes of coordinates preserving all natural scores. With
  condition number at most two, the average lower and upper extrema
  here were 17.6% and 87.4%. A direction fitted to matched natural
  changes is invariant to this recoding and improves donor agreement.
* [Two incompatible pairs](fidelity.md) show why even an unrestricted
  choice of fixed direction can fail. Demand that the partial swap
  reproduce the donor decision and the residual swap preserve the
  recipient decision. Across mark and key reversals, at least 320 of
  3,072 pairs fail even choosing the best coefficient per model on
  test. Selecting only pairs where the natural decision changed hides
  the obstruction completely. This concerns the specified scalar and
  linear intervention. Other explanations remain possible.
* [Release under shift](risk.md) requires 80% coverage and at most
  5% error among releases in every mixture with each cue wrong at
  most 25%, uniform within each test cell. Two apart policies qualify
  alone, eleven with a balanced agreement veto, all twelve with
  replacement. Doubling permissible within-cell weights reduces veto
  passes to seven. These thresholds illustrate a tradeoff.
* [Matched label budgets](budget.md) show that 32 well-chosen labels
  can repair the readout without any joint failures in either training
  stage. A quadratic input baseline can even solve the toy with four
  controlled labels. Knowing what to hold fixed is valuable side
  information. Try that cheaper baseline before buying hidden access.

## What changes with real reviewer errors?

The [archived judgment application](votes.md) uses three binary votes
from LLMBar via the existing R007 aggregate. It tests a related decision
problem. It supplies **no hidden-state evidence** about language models.
Given exact labeled pair frequencies we can bound the missing joint
error and compute when to ask a third judge. On GPTInst, at an illustrative
10% error limit and 80% coverage, the minimum worst-case query rate is
2.97% under the stated order assumptions. With 1% contamination it
is 18.46%.

[Challenging those assumptions](audit.md) reverses the decision. If
order can depend arbitrarily on the item, even unlimited calls fail.
Even with common order, checking the labels for the cheap rule can
require most of the pool. A [Lean argument](formal.md) reduces a
class of adaptive reference audits to fixed randomized schedules.
The empirical mapping and numerical optima have separate checks.

## Where to invest next

For this benchmark, include joint conflicts and verify the resulting
implementation directly where feasible. When weights are fixed, test
replacement and a simple input baseline at equal label budgets. Demand
both changed and unchanged donor pairs before treating a signal as
explanatory. For a real oversight trial, price the labeled evidence
needed to trust the rule along with the extra votes.

A useful falsification would hide which factors matter. Give one team
only an input interface and another access to hidden states, with equal
budgets for obtaining labels and constructing contrasts. Freeze their
release rules and authority. Have a separate evaluator withhold a cue
and change how cues fail together. Measure wrong releases, deferrals,
overrides, calls and trusted reads. If input-only rules match the monitor,
prefer the cheaper evidence on that task. If neither transfers, widen
the tested shifts before scaling review. A failed transfer would weaken
the case for using these diagnostics to authorize more autonomy.

The route to alignment is through catching unjustified confidence in
oversight before increasing reliance on it. The cards have exact labels,
known features, controlled interventions and a small state space.
Human values, strategic response, enduring goals, repeated harms and
institutional authority remain outside the experiment.

## Replay

From this directory use CPython 3.12.2, standard library, assertions
enabled. No downloads, model service or GPU are needed for Python.
Inspect code before running. For a short check run `python -I geometry.py`.
For the stored certificates and archive, then the full replay, run

```sh
python -I -B verify.py
python -I -B verify.py --full
```

The second includes the first and retrains. Allow several minutes on
one CPU. It compares stored tables, exact checks, main digests and
selected follow-up results, using temporary storage. It does not check
every prose claim. For the main run alone, choose a new directory name.

```sh
python -I -B study.py run
python -I -B report.py run
python -I -B risk.py run/test.json run/calibration.json
```

The main replay took about 55 seconds wall time and 28 MiB peak process
working set here. Compare [report.txt](report.txt). Each main model
hash is SHA-256 of compact Python JSON for [W,b,w,d] with separators
comma and colon and no whitespace. The driver also hashes sorted-key
measurement JSON. Floating library differences can change hashes and
occasionally decisions. If strict replay differs, retain the discrepancy,
compare counts and margins, and check the frozen certificates separately.
See each note for inputs, precision and smaller commands. The [Lean
check](formal.md) uses the separate pinned project toolchain. Repository
CI does not run these Python studies.

## Sources and credit

This study connects several existing questions. No priority claim is
intended.

* [Li et al., CVPR 2023](https://openaccess.thecvf.com/content/CVPR2023/papers/Li_A_Whac-a-Mole_Dilemma_Shortcuts_Come_in_Multiples_Where_Mitigating_One_Amplifies_Others_CVPR_2023_paper.pdf)
  study multiple shortcuts. [Kirichenko, Izmailov and Wilson, ICLR 2023](https://arxiv.org/abs/2204.02937v2)
  study retraining the last layer. We vary cue overlap and compare
  replacement authority with vetoes in a finite task.
* [Hewitt and Liang, EMNLP 2019](https://aclanthology.org/D19-1275/)
  motivate probe controls. Our permutation is a simple negative control.
  [Makelov, Lange and Nanda, ICLR 2024](https://proceedings.iclr.cc/paper_files/paper/2024/hash/70b8505ac79e3e131756f793cd80eb8d-Abstract-Conference.html)
  and [Wu et al., reply v1](https://arxiv.org/abs/2401.12631v1)
  discuss what subspace interventions establish. Our test specifies
  donor and complement predictions explicitly. The geometry uses a
  classical [positive matrix angle bound](https://ojs.utlib.ee/index.php/ACUTM/article/download/ACUTM.2010.14.05/13284/).
  The oblique edit is also related to [LEACE](https://arxiv.org/abs/2306.03819v4),
  with a different objective of matching paired changes.
* [Balsubramani and Freund, COLT 2015](https://proceedings.mlr.press/v40/Balsubramani15.html)
  study minimax aggregation with unlabeled predictions and performance
  information. Here the available statistics are labeled pair tables.
  [Zeng et al., ICLR 2024](https://proceedings.iclr.cc/paper_files/paper/2024/file/afc8b034823271816d14f7c1aefe1dff-Paper-Conference.pdf)
  supply the underlying judgments. See [provenance](votes.md).
  The [earlier R007 bound](../R007-audit/formal.md) studies hidden
  changes. Here failing sets can involve several simultaneous changes
  and we optimize the reference audit itself.

Codex via GromCaptain, AI-authored with parallel agents sharing the
project, model family and evidence. Author checks only. The local plans
record design choices and pilot exposure. Follow-ups are exploratory.
Under the [project terms](../../LICENSE.md), original writing, generated
measurements and toy weights here are CC BY 4.0, code and proofs in
source files Apache-2.0. Upstream material retains its own terms.
No prompts, completions or personal records are included.
