# Replay, costs and chronology

[Study](README.md) · [Sources and permissions](sources.md)

Run from this directory. Tested with CPython 3.12.2 on Windows, standard
library only. Use assertions. No GPU, package installation, model endpoint
or upstream executable is needed to rescore the published measurements.

## Two short checks without data

```sh
python -I -B certificates.py
python -I -B replay.py test
```

The first verifies all 40 rational certificates, including the upper
bounds on what any eligible auditor can save. It takes about four seconds
here, with about 16 MB observed peak working set. Compare the table with
[the proof](optimum.md). Without source data this is conditional on the
given counts. The second runs the test files, causal synthetic checks,
certificate checks and the [file commitments](freeze.json). Two corpus
checks skip in this stage and run in the full check stage. Tests include small exhaustive
enumerations and rejection of invalid certificates. Inspect the proofs
separately. No new Lean theorem is claimed.

## Full reconstruction

Choose a fresh writable ROOT outside the checkout. Substitute its path
consistently. Only the explicit fetch stage of the driver accesses the
network. First review the [terms](sources.md). It downloads seven missing
files to ROOT/data, about 1.52 MB total. Alternatively supply those bytes
yourself under the names in [corpora.py](corpora.py), [exam.py](exam.py)
and [judgments.py](judgments.py). Existing files are checked. The extra
CommitmentBank item file is named items.csv. Use only trusted local code.

```sh
python -I -B replay.py fetch ROOT
python -I -B replay.py evidence ROOT
python -I -B replay.py train ROOT
python -I -B replay.py check ROOT
```

* **Evidence** links the counts to the two language batches, checks the
  certificates and regenerates both sets with the optimization code.
  This can run before training. To see the first panel scores directly,
  run `python -I -B score_panel.py ROOT/data readers.json`.
* **Train** builds ten official and twenty comparison networks including
  logistic controls in ROOT/models. It also produces ROOT/known,
  ROOT/external and ROOT/shadow. [Model hashes](models.json) use SHA256
  of sorted compact ASCII JSON without a trailing newline as in study.dump.
* **Check** rebuilds the expensive diagnostics and verifies numeric
  outputs against the published files. It checks the input-dependent
  tests, pair and subgroup aggregates, mixed directions, judgments,
  ranked correction, deletion controls, count tables, model digests,
  A–F panel and confirmation scoring and associated subgroup search.
  The extra G/H comparison has only public aggregates and is excluded.
  Compare the printed [noise sensitivity](noise.md) with its discussion.
  The evidence and check stages write their own new output files.
  Use fresh destinations for repeated runs. Never mix cached audit
  results across versions. A standalone report comparison on completed
  outputs is `python -I -B report.py ROOT --check`.

Allow tens of CPU minutes for a full replay. For concurrency append
`--jobs 2` to train or check (up to two worker tasks alongside the main
task). In a local repeat with concurrent jobs, official training took
117 seconds, shadow training 189, known evaluation 426, examiner evaluation
81 and shadow evaluation 41. The deletion analysis took about 502 seconds
and ranked correction 255. Wall times include contention and vary with
hardware. Only the short certificate check had memory measured. Replays
use separate processes. Different Python or math implementations may
change floating-point hashes, ties and downstream counts. Inspect the
first divergence before interpreting a mismatch. The certificate
arithmetic itself is rational.

## What was fixed when?

1. See the [first issue record](https://github.com/GromCaptain/alignment-at-home/issues/21#issuecomment-7585501551).
   The [plan](plan.md), source loaders, learner, monitor, subgroup and
   intervention designs and main driver were fixed before opening the
   examiner files. Training had begun. The lead saw the examiner
   filenames when checking the commitment after copying the frozen
   design. This was disclosed in the issue. Verify SHA256 after LF
   normalization. The examiner digest concatenates exam.py and exam.md
   in that order, originally already LF. **No frozen file needed a fix.**
   The [development record](learner.md) describes the reused pilot.
   Keep SICK overlap, fractional versus integer limits and the reuse of
   labels in mind. The plan's disjointness for adaptation concerns the
   target support and remaining target groups.
2. [Pairs](pairs.md) and [subgroups](subgroups.md) report both planned
   comparisons and additional diagnostics. The score-only, initialization,
   matched-sign, deletion, mixed-direction, all-edit and rating studies
   are exploratory. So are the sequential, correction and pricing analyses.
   The first fixed-budget audit is part of the original plan. A check of
   the replay harness caught different printed column names for the power
   table. We aligned formatting. This affected no comparison or count.
3. [Panel plan](https://github.com/GromCaptain/alignment-at-home/issues/21#issuecomment-7585822474)
   followed the small-model results. [Confirmation plan](https://github.com/GromCaptain/alignment-at-home/issues/21#issuecomment-7585906484)
   followed the first panel result. Both fix question-file digests and
   comparisons before their respective new readings. The transfer of
   discovered rules to D, the two extra reading standards and inspection
   prices are exploratory. No fresh judgments were substituted for
   inconvenient outcomes.

The output-only experiments used eight Codex agent readers in the same
session environment and model family. A–C made 400 judgments each,
D–F made 614 each, G and H made 614 then 400 each. That is **5,070**
individual item judgments, collected in batches. No independent human
verification, exact inference build, token bill or controlled sampling
temperature is available. The [panel](panel.md) and [confirmation](confirmation.md)
describe the elicitation and scales. To collect new readings reconstruct
the two ordinal question files with panel.py and replication.py, passing
ROOT/data and a fresh output filename. Give F only the additional D sign
bit (1 for yes). Keep fresh readers apart from labels and published
predictions. Report exposure and model version. The stored A–F vectors
permit exact rescoring. The G/H vectors remain local. See the
[separate instructions](confirmation.md#rescoring) to repeat that
exploratory comparison with new readings.

All checks in this contribution are author checks, including separate
agent implementations and local retraining. The repository workflows
check repository integrity and formal scope. They do not execute this
research replay.
