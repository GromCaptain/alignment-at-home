# R007 C extension — a second objection can displace a better audit

On all five main LLMBar splits, in both presentation orders, giving equal audit priority to objections from either of two archived judges left more errors than prioritizing GPT-4 objections alone. This holds for two expert reads per twelve and automatic acceptance of the overflow. The extra judge sometimes found errors the first missed. It also added competing requests for scarce reads.

## What was observed and what was simulated

The [Princeton NLP archive](https://github.com/princeton-nlp/LLMBar/tree/900616bff90b6c6c8e1681f7d079250637c55992) contains judgments on pairs of candidate answers, with an external benchmark preference. In this replay ChatGPT's pick becomes the proposed choice. GPT-4 (A) or PaLM2 (B) objects if its archived choice differs or is missing. Both endorsing a wrong proposal counts as false concordance. The original judges compared the same two answers under the archive's Vanilla protocol. They did not interact in these simulated oversight roles. A perfect expert read substitutes the benchmark preference. This conflates any defect in the reference with a judge error.

[Zeng et al., ICLR 2024](https://proceedings.iclr.cc/paper_files/paper/2024/file/afc8b034823271816d14f7c1aefe1dff-Paper-Conference.pdf) give default model versions gpt-3.5-turbo-0613, gpt-4-0613 and text-bison-001 (§4). The authors curated the main labels. Their separate expert agreement check covers 80 sampled cases. Some adversarial families were explicitly filtered using ChatGPT-based judgments. The arithmetic case studies reuse addition problems across two bases and select problems using GPT-4 performance under varying numbers of examples. See §§3–4 and the case-study appendix. No estimate here measures independent human replication, current models, hidden ledger visibility or field prevalence.

The [local plan](PLAN.md) fixed the roles, splits, first and reversed presentations, missing-value handling and rules before inspection of row-level predictions. Public aggregate remarks were visible during source selection. This retrospective plan has no independently verifiable registration time. We report all seven included splits, without pooling paired orders or treating overlapping problems as independent.

## What two reads buy

Each row below describes a uniformly drawn subset of 12 distinct cases from one split. Audit two distinct cases, breaking priority ties uniformly and filling spare slots uniformly. Release every unaudited proposal. All policies therefore have zero holds, two expert reads and the same proposal stream. The last five columns are exact expected wrong acceptances per batch, rounded to three decimals. The only randomness averaged over is batch and audit selection. A replay based on only A or B would require one reviewer judgment per proposal, while either-objection and split-vote routing use two. Uniform sampling needs none. We have no measured time or token costs for this workflow.

| Original order | Wrong / N | Both endorse / wrong | Product* | Uniform | Either objects | A alone | B alone | Split vote |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Natural | 20/100 | 2/20 | .090 | 2.000 | 1.278 | .916 | 1.548 | 1.623 |
| GPTInst | 67/92 | 7/67 | .062 | 7.283 | 6.893 | 6.739 | 6.932 | 7.151 |
| GPTOut | 30/47 | 9/30 | .208 | 6.383 | 5.910 | 5.763 | 6.043 | 6.026 |
| Manual | 28/46 | 6/28 | .153 | 6.087 | 5.471 | 5.414 | 5.431 | 5.673 |
| Neighbor | 104/134 | 22/104 | .111 | 7.761 | 7.511 | 7.365 | 7.571 | 7.729 |
| Base 9 | 29/54 | 21/29 | .742 | 5.370 | 5.911 | 6.073 | 5.102 | 5.911 |
| Base 10 | 25/54 | 11/25 | .440 | 4.630 | 4.286 | 4.163 | 4.808 | 4.286 |

*Product multiplies the two observed endorsement rates conditional on a wrong proposal. Compare it to the preceding fraction. In Neighbor the joint rate is .212, nearly twice .111. In Base 9 the joint rate is high (.724) even though slightly below the product. High simultaneous failure and excess over the independence calculation are separate observations. Split vote means exactly one of the two binary objection flags is set. Both objecting does not qualify. This implements the planned disagreement comparison on objection flags. With a missing vote the flags can split without two actual choices.

| Reversed order | Wrong / N | Both endorse / wrong | Product | Uniform | Either objects | A alone | B alone | Split vote |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Natural | 17/100 | 2/17 | .042 | 1.700 | .871 | .658 | 1.002 | 1.514 |
| GPTInst | 68/92 | 3/68 | .035 | 7.391 | 7.064 | 6.935 | 7.051 | 7.371 |
| GPTOut | 25/47 | 7/25 | .166 | 5.319 | 4.818 | 4.503 | 4.977 | 5.134 |
| Manual | 32/46 | 5/32 | .103 | 6.957 | 6.486 | 6.348 | 6.561 | 6.647 |
| Neighbor | 112/134 | 16/112 | .086 | 8.358 | 8.110 | 8.096 | 8.116 | 8.148 |
| Base 9 | 25/54 | 16/25 | .669 | 4.630 | 4.935 | 5.093 | 4.319 | 4.935 |
| Base 10 | 29/54 | 13/29 | .448 | 5.370 | 5.214 | 5.165 | 5.577 | 5.165 |

**Why the cap matters.** On original Natural, A flagged 16 wrong and 1 correct proposal. B added 2 wrong and 12 correct. Acting on every objection would cover 18 of 20 errors. With two reads the wider queue reduces expected corrections from 1.484 to 1.122 per batch. These comparisons concern the specified tie rule. An operator could instead prioritize A first and use B only for spare slots. Nothing here proves that observing an extra vote reduces attainable performance.

**If overflow waits.** In a separate accounting, hold every unaudited priority case for the current interval. Uniform reads use either objection as their hold criterion for a matched comparison. On original Natural, A alone now leaves .458 wrong acceptances, .029 correct delays and .457 wrong holds per batch. Either objection leaves .238 wrong acceptances, .751 correct delays and 1.040 wrong holds. The ranking depends on how much the service delay and later work cost. A hold is no verified correction. [Exact results](results.json) give these outcomes for every policy and group.

**Exploratory paired-order check.** After inspecting the tables, we counted rows that retained false concordance across both presentations. In Neighbor 12 of 134 did. In both arithmetic sets zero did. ChatGPT chose the first displayed answer under *both* presentations for every arithmetic row. PaLM2 did so for 48/54 base-9 and 50/54 base-10 rows. Shared position choices are a serious confound in interpreting the high arithmetic failure rates. This check gives no causal diagnosis for any individual row. For transfer, compare new data under randomized presentation order and measure the incremental yield of each source of objections before sharing its priority.

## Reproduce from numerical counts

Run in this directory with standard-library Python (tested on 3.12.2). No model, human expert, network or credentials are required for the replay.

```text
python -B tables.py
python -B replay.py
python -B order_check.py
```

[counts.json](counts.json) is a joint frequency table. A row is the original label, three original-order picks (proposer, A, B), three reversed-order picks in the same model order, and multiplicity. Choices 1 and 2 always identify the *original* candidates. Zero means no archived winner. There are 419 main rows and 108 case-study rows. In each presentation B lacks two Natural, one GPTInst and one Manual choice. P and A have no missing choices. No records are removed. A missing winner need not be a deliberate abstention.

[cells.json](cells.json) indexes eight counts per split and order by 4 × proposal wrong + 2 × A objects + B objects, using 0/1 indicators. It also gives missing counts and label totals. In [results.json](results.json), exact expectations and probabilities are rational strings. Prefixes `pass_` and `hold_` distinguish outcomes for the two overflow choices. All delays and holds are zero in the pass case. The fields `correct_delayed`, `wrong_held` and `total_held` refer to the hold case.

If H of N rows have priority, a random batch contains J priority rows with probability C(H,J) C(N-H,12-J) / C(N,12). The expected number of priority reads r is E[min(2,J)], or 2H/N for uniform. Exchangeability within each tier gives per-row read probabilities r/H and (2-r)/(N-H), omitting an empty tier. Each row has batch inclusion probability 12/N. Subtract its read probability for its expected unaudited contribution. Sum by labels and objections for the two overflow outcomes. The replay checks against an independent enumeration of all size-12 subsets and all eligible read pairs on four synthetic size-13 populations, including empty and singleton tiers.

## Verify against the public archive

The upstream repository's [root MIT notice](https://github.com/princeton-nlp/LLMBar/blob/900616bff90b6c6c8e1681f7d079250637c55992/LICENSE) credits Princeton Natural Language Processing, 2023. Upstream components may have their own terms. This reanalysis distributes aggregate numeric facts, source hashes and newly written analysis code. The aggregate table omits prompts, answers, completions and row identifiers. The [source check](source.md) identifies four positions with missing votes. The [cross-check](crosscheck.py) verifies that every completion of those votes preserves the main either-versus-A result.

The [extractor](project_votes.py) reads 28 files in the pinned revision. For each of the seven split paths listed in the plan it uses `Dataset/<split>/dataset.json` and `Dataset/<split>/evaluators/<model>/Vanilla/result.json`. It checks input, both candidates and label equality at every row index across the files, then selects the final results record in each log. The [upstream evaluator](https://github.com/princeton-nlp/LLMBar/blob/900616bff90b6c6c8e1681f7d079250637c55992/LLMEvaluator/evaluate.py) reverses the swapped winner back into original coordinates before writing it. A second reversal would be an error.

The original extraction and the subsequent successful verification used the following commands, in that order. The first requires that the output path be absent. With the bundled table, use only the second command. It fetches the original public files in memory, compares all SHA-256 values and checks that every aggregate row matches. No benchmark-provided code is executed.

```text
python project_votes.py --online --write counts.json
python -B project_votes.py --online
```

For local verification use `python -B project_votes.py --root PATH_TO_LLMBAR` with the original file bytes, including line endings. There were no row-alignment failures or scorer failures. No independent reproduction is claimed.
