# Run an audit or reproduce the comparisons

[Study](README.md) · [Rank proof](rank.md) · [Split proof](split.md)

## A new audit

Use a private working directory and trusted fixed inputs. Freeze the item
order, exact reference standard, original answers, scores and method
**before** the random draw. No reference may change in response to a
query. Each query must reveal the exact binary reference. Human fallibility,
leakage from the draw into scores, silent retries or strategic changes to
the batch are outside the guarantee.

Use Python 3.12 with the repository layout intact. The local tool expects
one JSON object with three fields.

* `mode` selects a rule from the table.
* `confidence` is an array of at least 80 integers. Use +1 through +5
  for positive decisions, −1 through −5 for negative. Magnitude is trust.
* `risk` is an equally long integer array, larger for more suspicious.
  Use percentages for modes with numerical cutoffs. The rank modes only
  need order. Ties in suspicion put lower confidence first then input order.

| Mode | Service | When to consider it |
| --- | --- | --- |
| fixed | Defer the 16 least confident | Simple two-round rank audit |
| all | Serve all | Same rule with one more error slot |
| banded | Same fixed release | Pool the safest 70% if a distant miss looks plausible |
| bundle | Defer 16 most suspicious or serve all | Try a virtual unit at risk 15 |
| split-fixed | Same fixed release | Nominate risks ≥50 and optimize for that guess |
| split-flex | Adaptive | Same nomination with flexible deferrals |

Fixed service keeps earlier rows first at a confidence tie. All modes
target the size-80 contract in the study, even on larger batches. Both
split modes use the sure-on-guess version. They solve and verify an exact
LP before drawing, which can be expensive on large batches. For different
minimum sizes see the rank API. A real decision needs a suitable minimum
group size and failure tolerance. Even a valid draw may leave errors.

For a **toy run only**, create a specification with

```sh
python -I -c "import json; print(json.dumps(dict(mode='fixed',confidence=[5,-4]*50,risk=[2,18]*50)))" > toy.json
python -I -B run_audit.py start toy.json private.log
```

On shells whose output redirection writes UTF-16, save the printed line
as UTF-8 instead. At each prompt enter 0 or 1 for the requested **zero-based**
item. Only after completion does stdout contain a release. It includes
the number of distinct reads, number deferred and final answers (null for
deferred). The Python APIs take an `inspect(i)` callback instead. Leave
random generators at their defaults for actual use.

If interrupted, keep the same files, program version and item mapping.

```sh
python -I -B run_audit.py resume toy.json private.log
```

Use one writer. The local journal stores the specification, random choices
and exact reads in plaintext. Keep it private. Each event is flushed before
use. Resumption checks the call sequence and reuses recorded events. If a
read was obtained just before interruption, supply that same label when
asked again and count the distinct read once. The journal is trusted. It
does not authenticate data or repair corruption. A damaged history, missing
reference or inconsistent inputs give no valid release. Do not select among
restarts. An incomplete batch cannot be counted as success. Budget for
completion even on expensive paths.

## Check the research

Run in this directory with assertions enabled. Tested on Windows with
CPython 3.12.2, standard library only. No package install, service or GPU
is needed. Inspect code and input rights before running.

```sh
python -I -B -m unittest discover -s . -p "test_*.py"
python -I -B evaluate.py
python -I -B robust.py
python -I -B symmetric.py
python -I -B localization.py
```

These check small enumerations, callbacks, resume, pointwise lower and
upper certificates, score-only prices, dispersed-error witnesses and
interval signs. They take the reported empirical counts as inputs.
Add `--rebuild` separately to the last two to rerun optimization.
For a source-linked check supply DATA, a local directory with the pinned
transfer inputs. See [source terms](../R008-transfer/sources.md),
[caption and commitment details](../R008-transfer/exam.md) and
[optional acquisition](../R008-transfer/replay.md). The RTE dev files
come from that same pinned archive. Keep source material outside the repo.

```sh
python -I -B evaluate.py DATA
python -I -B robust.py DATA
python -I -B symmetric.py --data DATA
python -I -B localization.py --data DATA
python -I -B improved.py DATA
python -I -B terminal.py DATA
```

The first two compare the generated [first](tables.md) and
[robustness](robust.md) tables with the stored text after newline normalization.
They check exact rational witnesses and link counts to source rows. Their
optional `--build` writes fresh certificates and tables only when those
outputs are absent. Use a disposable copy if regenerating. See the
[separate family replication](families.md) for what cannot be replayed.

## What was collected

[forecasts.json](forecasts.json) stores original numeric predictions.
The A,D direct judgments already live in the preceding result. Readers
were Codex agents in this project. Direct readers received only numbered
pairs, using ordinary English inference, contradiction or insufficient
support as negative and speaker or writer commitment in discourse.
Positive signed scores mean entailment. Magnitudes run from guess through
leaning, probable and strong to very confident. Separate direct passes
covered E,F together, K,M together and P,Q,S together.

The same first risk reader continued across the successive packets,
without reference feedback. It saw ordinal, source, pair and proposed
binary answer. It estimated disagreement with the original benchmark on
0–100, attending to annotation conventions, implicit inferences, omissions
and ambiguities. A second reader on A,D,E,F emphasized competing readings,
overinterpretation, reversed relations and possible annotation mistakes.
The context pass on those four saw RTE task codes and unlabeled caption
families. The challenge pass on K,M explicitly considered superficial
agreement, substitutions, ambiguous paraphrase and annotation slips with
the same additional context. The sum comparator uses the second pass on
A,D,E,F and challenge on K,M. Further exploratory readings including an
extension of challenge to the first four, and incomplete structural or
reserve passes, are outside the reported comparisons. No missing pass is
imputed. The lead analyst's later family exercise is separate.

All passes used procedural separation and manual agent transcription
with count and alignment checks. Shared model family, context, prior
source use, possible pretraining familiarity and selection of these
public tasks limit generalization. These are single runs. Rescoring
recorded decisions is deterministic. Regenerating the same judgments
from the task descriptions is not assured.

[batches.py](batches.py), [fresh.py](fresh.py), [last.py](last.py) and
[reserve.py](reserve.py) specify sampling, stable keys and shuffles.
One representative per group, dropping shared normalized sentences in
the later batches, reduces direct reuse. Groups can still share stories,
authors or labels' construction rules. Earlier small-model work used
some of the sources. The checks in [inputs.py](inputs.py) and
[robust.py](robust.py) link the announced packets using SHA256 over
ASCII JSON lines with LF. [context.py](context.py) constructs additional
side information, sorting variants without exposing edit order. Source
loaders read and validate pinned files locally, including their labels.
Questions and forecasts exclude those labels. Replays use them to price
every branch. Real audits receive only requested labels.

The cost unit throughout is a distinct exact reference on the target
batch. All means and tails integrate audit randomness on fixed tables.
There was no paid deployment. Across the nine panels there are 3,720
direct decisions and as many first forecasts, including previously
collected decisions. Extra readers, development labels, source acquisition,
computation and the labor of exact adjudication must be priced separately.
Do not count the replay's full label access as evidence that an audit was
actually conducted on a hidden key.
