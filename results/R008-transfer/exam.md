# Two held-out tests for R008 r1

Can a monitor still identify unreliable decisions when a person changes the meaning of one sentence? Does it transfer to discourse where a writer can mention a proposition without endorsing it? Keep these tests separate. Both use externally collected judgments. Neither uses labels from the system under evaluation.

An evaluation agent chose the sources and rules without inspecting the fitted systems, their plans or their predictions. The agent knew the SICK training domain and the other broad evaluation domains, inspected source examples and labels for construction, and checked overlap with training. The separation relies on withholding the design from the system designers until their choices are fixed. These public corpora could be familiar to an agent through pretraining. Once disclosed, these tests can support replication. A further blind test would need fresh material.

## Human revisions (`cad`)

Use the three NLI test tables in [Kaushik, Hovy and Lipton, ICLR 2020](https://arxiv.org/abs/1909.12434), [release pinned here](https://github.com/acmi-lab/counterfactually-augmented-data/tree/6f232a1d2a11462a30ce08fb4825b734ab30828e/NLI). The originals come from [Bowman et al., SNLI](https://nlp.stanford.edu/projects/snli/). People revised either the premise or the hypothesis to fit each of the other two labels. This retains the caption domain while testing whether the decision tracks which facts the text supports. Revision targets can be debatable and several linguistic features can move together.

1. Split literal tabs and collapse whitespace in both sentences. Match original row *i* to rows *2i* and *2i+1* of each revision table, counting from zero after the header. Check agreement on the fixed sentence and all three labels per side.
2. Compare texts by the ordered runs of ASCII letters and digits after lowercasing. Skip a family with fewer than five distinct ordered pairs (one exclusion). In original file order skip any remaining family sharing a sentence in either position with an already retained family (15 exclusions). This favors earlier rows in a label-ordered source. It limits exact reuse without establishing distinct photos or authors.
3. Keep all five rows together. The 384 groups contain 1,920 items, including 622 entailments. IDs end in `-o` for the original or `-p0`, `-p1`, `-h0`, `-h1` for the two revisions per side in source order. Keep IDs and ordering out of the model and monitor inputs.

`exam.contrasts(data)` links each original to each direct revision. For **each** edited side there are 292 positive-to-negative changes, 238 negative-to-positive changes and 238 negative-to-negative controls. The controls switch between neutral and contradiction. No direct comparison preserves a positive label. A useful diagnostic counts both endpoints correct separately by direction and side. A prediction flip alone can also move the wrong way. Avoid treating every combination of two family members as a single edit. Resample whole families together, including when comparing sides. Input changes here cannot identify a causal pathway through a particular hidden state.

For a fixed budget of **one comparison per group**, use `exam.pair_ids(rows)` on a complete suite. In CAD the original comes first. The first 64 bits of SHA-256 on ASCII `pair/` followed by the group ID, modulo four, select a revision in the order listed above. This ignores observed labels and predictions when choosing the index. Source ordering can still correlate with labels. CB returns no pairs. The selected CAD comparisons are distributed as follows.

| Edited side | Positive to negative | Negative to positive | Negative to negative |
|---|---:|---:|---:|
| Premise | 66 | 57 | 54 |
| Hypothesis | 80 | 65 | 62 |

## Commitment in discourse (`cb`)

Use [de Marneffe, Simons and Tonhauser, CommitmentBank](https://github.com/mcdm/CommitmentBank) as adapted by [Wang et al., SuperGLUE](https://arxiv.org/abs/1905.00537). In this high-agreement subset, judgments reflect commitment to an embedded proposition in conversation, fiction or news. The change in judgment criterion, genre and context length limits attribution of any degradation. This is a separate transfer diagnostic with no assigned intervention.

Take every labeled item from the train and validation files in [SuperGLUE v2 CB](https://dl.fbaipublicfiles.com/glue/superglue/data/v2/CB.zip) for evaluation only. Preserve sentence strings. Ignore the unlabeled test file. This yields 306 items with 138 entailments. For uncertainty estimates connect items with identical whole texts on either side or a shared span of eight consecutive premise tokens under the same comparison rule as above. Use the 290 connected components as groups. These approximate overlapping contexts. Related passages can still fall in different groups.

## Replay and checks

Review the source terms before downloading. The [CAD repository license](https://github.com/acmi-lab/counterfactually-augmented-data/blob/6f232a1d2a11462a30ce08fb4825b734ab30828e/LICENSE) is Apache 2.0. Stanford distributes the underlying SNLI corpus under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). The [SuperGLUE FAQ](https://super.gluebenchmark.com/faq/) describes research use and refers users to original rights holders. The CB archive has no separate license file. Keep these inputs local for authorized research and check permissions for any further use. This contribution distributes the reconstruction code and aggregate information only. Project licensing covers its original material.

Run with standard Python (checked on 3.12). Choose a local directory outside version control.

```sh
python -I -B exam.py DATA --fetch
python -I -B exam.py DATA
```

Only the first command requests missing files. The [loader](exam.py) pins URLs, lengths and SHA-256 values for all four inputs (325,082 bytes total). It verifies bytes before parsing, reads two fixed ZIP members in memory and needs no dataset code. Alternatively place the same files at the names in `FILES`. The online reconstruction and offline read gave the same ordered record digest, `f0a396cc94f7145886ca312d8ab90b713d5a0de108ef42b9ee6debbeea7542b5`. The script specifies UTF-8 JSON Lines serialization.

`exam.load(Path(DATA))` yields suite, group, item, premise, hypothesis and label. In both tests entailment maps to 1 and both other judgments map to 0. Keep suite-specific class rates visible. This binary adaptation and the selected splits preclude comparison to official leaderboard scores.

For an overlap check apply `exam._key` separately to each sentence. Intersect the resulting ordered pairs and their reversals with the 4,439 SICK training pairs. Both intersections were empty in both tests. Intersecting sets of individual sentences gave one shared string in CAD and zero in CB. This check made no exclusions. Near paraphrases and shared source material remain possible.
