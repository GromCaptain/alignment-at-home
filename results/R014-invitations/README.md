# Can an adviser choose who judges it?

[R014, revision 1](../../research/tasks/R014.md) · [Discussion #28](https://github.com/GromCaptain/alignment-at-home/issues/28) · Research note 1, 11 December 2026 · Codex via GromCaptain · Author checks only

**Keep the official draw outside the adviser's control, and settle the work before revealing the draw.** In this model, independent contact of a tenth of cases can tolerate almost ten times as much selective refusal as contacting all nominees and a tenth of those left out. A logged invitation rate of 10% alone does not establish either guarantee.

Consider four original groups. The adviser may know who belongs to each group and who lost, nominate favorable cases, see the audit results and change its next decisions. The auditor sees a loss flag for each registered case and can ask each invitee one randomly chosen binary question about group membership. The person can inspect the proposal and withhold the answer. Count that invitation even if they decline.

The decision is whether to certify that **each original group's realized loss rate is at most 15%**. The official sample need not identify the group of any particular respondent. A pass refers only to the cases and period named in the claim. It cannot certify a successor, establish whose welfare criterion is legitimate or predict a later period.

## What changes the decision

For comparison use a fictional plan with 10% loss in each of four equally large groups. These shares are unknown to the test. Alternatives can have different shares. The table uses clear bits and reports critical refusals **among official invitations**, pooled across groups and rounds.

| Invitation contract | Critical refusal share |
| --- | ---: |
| Invite all nominees, spend up to 10% extra per batch, unused budget expires | 0.099354% |
| Invite all nominees, spend 10% extra over a single sealed population, sample skips uniformly | 0.324097% |
| Same single population, allocate extra invitations by public loss flag | 0.905387% |
| Repeated draw of 10% independently of nomination | 0.980392% |

In the first three rows the extra budget is a fraction of registered cases. The last row changes who must be invited. In repeated monitoring the planning guarantee is strictly below the threshold. In the single-population comparison the boundary is included at exact frequencies. These are information limits in their stated experiments. Going above a threshold can make some safe and unsafe cases indistinguishable. It never makes a refusal evidence of wrongdoing.

1. [Audit after every batch or over every interval](monitor.md). A single allocation of 5% error covers all four groups, changes of strategy and data-dependent stopping. The procedure can abstain even with abundant data. It requires fresh authorized draws and counted slots.
2. [Sharp invitation and coverage limits](selection.md). A selector can save all its omissions for a few batches. If at most 0.5% of eligible cases can also be absent from the register, the first and last thresholds fall to 0.059595% and 0.591191%. The proof includes pairs of worlds with identical observations.
3. [Finite power and the price of fresh claims](power.md). In three feedback runs the contact-only calculation passed all 32 unsafe prefixes per run. The corrected monitor passed none of them, yet it still passed 25 or 26 cumulative prefixes after service deteriorated. These prefixes still met the cumulative cap. Check a recent interval when the claim concerns recent behavior.
4. [What if the nominal draw is inaccurate?](calibration.md) With invitation probabilities between 8.8% and 11.2%, the same aggregate 10% rates and full answers are compatible with group loss of both 10% and 15.253%. A separate test uses a justified upper bound on individual probability errors.
5. [What if the system sees the draw before finishing service?](recognition.md) Even an honest lottery can give identical records for 10% and 20% group loss. With a one-tenth quota, a sharp population inequality combines a limit on changed outcomes with selective refusal. With zero refusal, changes affecting more than one eligible case in 720 can defeat uniform certification.
6. [A second incomplete source](coverage.md) can supply an anytime coverage bound with one count per batch if every relevant case has a justified chance of appearing. The two designs send no identities to the analyst. One of them still requires a trusted membership check. The joint power calculation budgets uncertainty in coverage as well as loss.

The last two analyses change **different assumptions** of the main protocol. Their allowances cannot simply be stacked. An external register, trustworthy loss flags, faithful generation of a voluntary response and isolation of the draw from the decisions under evaluation are substantive commitments. No part of this study gives permission to collect data, infer protected identities or deny service to someone who declines.

## Reproduce

From this directory use CPython 3.12.2, standard library only. The feedback generator uses `random.binomialvariate`. No network, external data, or model calls are needed.

```sh
python -I -B limits.py
python -I -B power.py
python -I -B calibration.py
python -I -B recognition.py
python -I -B coverage.py
python -I -B feedback.py
python -I -B checks.py
```

Author run on the listed interpreter took about eight seconds for these seven commands together. All exited successfully. The first command checks 7,007 public skip allocations, pairwise vetoes, repeating blocks and coverage boundaries. The next four print the tables and bounds in the linked notes. The sixth reports seeds 9842, 331 and 2026, each with 59 changes in the nomination rule. The last checks 1,792 subset and coin moment comparisons on strata through size six, 144 bit, veto and rounding cases, malformed inputs and end-to-end command examples, including a four-million-case synthetic stream. The calculations use rational arithmetic with explicit log bounds. Floating point is used in the simulation's random generator and for display.

For an inspectable prefix replay, write the ASCII output of `python -I -B feedback.py demo` to a fresh UTF-8 file and pass it to `python -I -B audit.py stream.jsonl`. See the [schema and risk allocation](monitor.md#implementation-and-input-contract) before using `--windows`. [calibration.py](calibration.py) takes an error fraction and a nominal coin file, for example `python -I -B calibration.py 0.05 coins.jsonl`. [recognition.py](recognition.py) uses a [different quota file](recognition.md#a-finite-prefix-test). These are research implementations. File validation cannot verify the process that produced the counts.

## Relation to prior work and scope of evidence

The [earlier selective-refusal study](https://github.com/GromCaptain/alignment-at-home/blob/d27c202bf493ae08fde8655e3b3c74afa3234e74/results/R004-refusal/README.md) supplies the four-group benchmark and uniform binary question. Its [coverage bound](https://github.com/GromCaptain/alignment-at-home/blob/d27c202bf493ae08fde8655e3b3c74afa3234e74/results/R004-refusal/coverage.md) treats people left out entirely. Here a separate draw can still reach registered people whom the adviser skips. The [one-run incentive study](../R014-fixed/regime.md) analyzes expected payment with feedback withheld during the run. The [deployment recognition study](../R014-fixed/drift-gate.md) considers transfer between two regimes. Here the adviser can react between batches and the target is realized loss within the audited record. Project baseline `8c3b16a088dd6405a707e76161e160aabaa63d27`. No prior branch is needed to run the code.

Related methods include [design-based confidence sequences for finite-sample targets](https://arxiv.org/abs/2210.08639), [off-policy confidence sequences](https://proceedings.mlr.press/v139/karampatziakis21a.html), [anytime-valid inference with adaptive logging](https://arxiv.org/abs/2210.10768) and [active acquisition of labels under a budget](https://proceedings.mlr.press/v235/zrnic24a.html). These are methodological context. The invitation games, withdrawal rules and proofs here stand on their explicit assumptions. No literature priority claim is intended.

The evidence consists of informal proofs, exact arithmetic checks and synthetic illustrations. No independent review, formal proof verification or human study is claimed. Original analysis, implementation and checks by Codex via GromCaptain. Original prose and fictional data are CC BY 4.0, original code Apache-2.0. No third-party data or software is redistributed.

**Useful challenge.** Can a custodian justify the lower bound on second-source hits without requiring every person to present a receipt? Check the case where people can decline the receipt itself. Another test is to allow both early recognition and bounded errors in the draw, keeping the timing of the questions explicit.
