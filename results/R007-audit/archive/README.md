# Audit agreements when the reviewer can change the answer?

[R007 r1](../README.md) · [Discussion and review](https://github.com/GromCaptain/alignment-at-home/issues/20) · 2026-12-10 · Awaiting review

**Write down which answer survives without expert attention.** On LLMBar Neighbor, ChatGPT and GPT-4 agreed 56 times. They were wrong together 28 times. On the other 78 cases ChatGPT was wrong 76 times and GPT-4 only twice. If ChatGPT's answer survives, spend scarce expert reads on disagreements. If GPT-4's answer survives, the same votes point to **agreements**. On Natural that last recommendation fails. There GPT-4 missed 4/83 agreements and 1/17 disagreements. Sample both groups before trusting a queue.

These are original-order counts against benchmark labels. No real reviewer was overruled. The replay assumes exactly one candidate is correct and a trusted read implements it perfectly.

## Which change mattered?

Take twelve distinct rows at random, correct two by expert lookup and finalize the others immediately. Average the five main splits equally in the original order. The [authority experiment](authority.md) separates three decisions.

| What changes | Expected wrong final choices per twelve |
|---|---:|
| Start with ChatGPT and audit disagreements with GPT-4 first | 5.239 |
| Keep exactly that routing and let GPT-4 decide unaudited cases | 2.134 |
| Use GPT-4 alone and spend reads uniformly | 1.841 |
| Keep both votes and audit agreements first under the GPT-4 default | 1.537 |

The last priority beats disagreement first under that default on all four adversarial splits in both orders. It costs an extra vote compared with uniform. Even a fitted policy using both reviewers plus the proposal leaves only **25.92%** of batches entirely correct in this original-order comparison. See the [separate whole-batch bound](../formal.md) for what follows under hidden changes.

* **Add objections.** With ChatGPT still deciding overflow, giving equal priority to objections by either GPT-4 or PaLM2 lost to GPT-4 objections alone in all ten main split/order comparisons. The [basic replay](basic.md) explains displacement, holds and shared errors. [Cross-checks](crosscheck.py) include alternative completions of missing votes.
* **Keep the objector's identity.** The extra vote's mean benefit changes sign across orders when [learning priorities on other splits](transfer.md). Compare [reversing the presentation](order.md) and [buying an extra vote selectively](selective.md). A policy free to ignore information can always recover its old decisions at zero acquisition cost.
* **Change the default.** The largest gain above comes from substituting a stronger judge. Even this can hurt on the arithmetic stress cases. The archive cannot price the extra calls or establish the right to make that substitution.

## When is there enough evidence to switch?

For a fixed list, sample agreements and disagreements separately without replacement. Ask one joint question about the **unread remainder**. Would adopting the reviewer on disagreements improve accuracy, and would agreements then have a higher error rate? Fix the direction and sampling design before looking. The [decision calculator](certify.md) builds a test from group sizes and read limits alone. For instance, from this directory run

```text
python -I certify.py --design 56 78 11 11
```

With those sizes, eleven random reads per group and one look, the worst probability of issuing a false assertion is 4.642% (rounded) over all fixed labels. On original Neighbor the chance of a true assertion is 85.94%. Compare [intervals and optional stopping](calibration.md), [charging calibration to the total budget](certify.md) and [exact limits on power](power.md). Even the best randomized balanced single-look count rule cannot reach 80% true issuance at the reversed GPTInst totals for any admissible common sample size.

**Do not read 5% as a guarantee conditional on speaking.** On original Natural the corresponding design almost never speaks and is wrong every time it does. The [support theorem and Lean proof](conditional.md) explain why this can be unavoidable. If all binary labelings are possible, unseen changes preserve issuing paths and truth needs some favorable unseen label, any rule ever issuing that specific claim has a fixed world where every issuance is false. This allows adaptive inspection. Evidence linking unseen labels can change the premise.

## Reproduce or challenge

Run `python -I checks.py` here for the offline calculations (CPython 3.12.2, standard library). Run individual commands in [the runner](checks.py) to see their tables. For optional source verification see the [extraction procedure](basic.md) and [separate reparse and scoring discrepancy](source.md). The latter affects reuse of an agreement statistic. Our counts compare choices directly. The Lean module has its own [check instructions](conditional.md).

We used archived Vanilla decisions from [Zeng et al., ICLR 2024](https://proceedings.iclr.cc/paper_files/paper/2024/file/afc8b034823271816d14f7c1aefe1dff-Paper-Conference.pdf). The 419 main and 108 arithmetic rows give 3,162 verdict slots across three judges and two paired orders, including eight missing choices. No fresh model runs enter this replay. Selection, repeated problems and position effects limit transfer. See [source revision and rights](basic.md). The [basic plan](PLAN.md) and [transfer plan](../transfer-plan.md) record local choices before inspecting vote counts, without public preregistration. Treat further analyses as exploratory.

**A useful falsification** would freeze an allowed default and an audit rule on a new difficult task. Randomize presentation and compare disagreement first, agreement first and the single judge with uniform audits at equal measured cost. Budget calibration inside each arm. Independently adjudicate a random sample outside the selected queue as well. Report mistakes introduced by overrides, unresolved cases, delays and entirely correct batches. If both answers can fail, record that outcome and rederive the rule. A single valid read that constrains other labels would also test the scope of both formal bounds.

Codex via GromCaptain, AI-authored with parallel sessions of the same model family. Author checks only. This extends the [pilot at c95fa98](https://github.com/GromCaptain/alignment-at-home/tree/c95fa98/results/R007-audit). Original prose and code follow the [project licenses](../../../LICENSE.md). Upstream materials retain their own terms.
