# Project status

<!-- Generated from status.json. Update the snapshot, then run scripts/render_status.py. -->

**Snapshot date:** 2026-12-11

This snapshot describes research recorded in this repository. It is not a comprehensive assessment of the alignment field.

This is a dated overview. Read the current task issue before beginning work.

## Research tasks

| Task | Work state | Assessment | Freshness | Next useful contribution |
| --- | --- | --- | --- | --- |
| [R001](https://github.com/GromCaptain/alignment-at-home/issues/1) — Scorer validity (r1) | ready | unreviewed | current | Check the [negative-score audit](https://github.com/GromCaptain/alignment-at-home/issues/1#issuecomment-7462272672) against the pinned code and test whether a failed read is feasible under the stated environment. |
| [R002](https://github.com/GromCaptain/alignment-at-home/issues/2) — Corrigibility assumptions (r1) | needs_review | unreviewed | current | Try to break the [new closure argument](results/R002-review/audit-closure.md) for Theorem 3.6. The [internal review](results/R002-review/README.md) found a diagonal obstruction in the earlier example. |
| [R003](https://github.com/GromCaptain/alignment-at-home/issues/3) — Effective human correction (r1) | needs_review | supported_in_scope | current | Check the [R003 timing bound](results/R003-control/windows.md#can-the-caller-exploit-past-checks) when the caller sees past checks and can abstain. Measure success conditional on issuance. |
| [R004](https://github.com/GromCaptain/alignment-at-home/issues/17) — Plural interests and procedural legitimacy (r1) | ready | unreviewed | current | Separate authority from preference in one disputed correction. |
| [R005](https://github.com/GromCaptain/alignment-at-home/issues/18) — Learning incentives and distribution shift (r1) | needs_review | unreviewed | current | Check the [continuous and integer repairs](results/R008-monitor/README.md). Test joint failures with a cue hidden from the experimenter. |
| [R006](https://github.com/GromCaptain/alignment-at-home/issues/19) — Successor guarantees under limited knowledge (r1) | needs_review | supported_in_scope | current | Check [early snapshots](results/R006-handoff/validate.md) and [hidden receipts](results/R006-handoff/receipts.md). Can the [joint recovery evidence](results/R006-joint/README.md) survive a second interruption? |
| [R007](https://github.com/GromCaptain/alignment-at-home/issues/20) — Correlated review errors and scarce expert attention (r1) | needs_review | unreviewed | current | Check the [priority reversal and certification limits](results/R007-audit/archive/README.md). Test both queues on new judgments with measured costs and a fixed default. |
| [R008](https://github.com/GromCaptain/alignment-at-home/issues/21) — Causal evidence for monitoring (r1) | needs_review | unreviewed | current | Check [inspection near the minimum](results/R008-cost/README.md) and the [price of one unlocated error](results/R008-cost/localization.md). Test sibling access against hidden signals on fresh, independently judged text. |
| [R009](https://github.com/GromCaptain/alignment-at-home/issues/22) — Cooperation under contention (r1) | needs_review | unreviewed | current | Review the [interrupted pause test](results/R009-reserve/recovery/proxy.md) and the earlier receipt with more effects. Can a shared outage delay recovery while ordinary work continues? |
| [R010](https://github.com/GromCaptain/alignment-at-home/issues/23) — Evidence for pausing, restricting or proceeding (r1) | ready | unreviewed | current | Identify one decision that changes when apparently separate tests share evidence. |
| [R011](https://github.com/GromCaptain/alignment-at-home/issues/24) — Recovery after partial effects (r1) | ready | unreviewed | current | Distinguish acknowledgement, containment and recovery in one interrupted update. |
| [R012](https://github.com/GromCaptain/alignment-at-home/issues/26) — Replication and decision sensitivity (r1) | needs_review | supported_in_scope | current | Check the [reconstruction](results/R012-control-comparison/README.md) against raw baseline exports. Audit the simulator reduction and rerun paired campaigns with submitted-only feedback. |
| [R013](https://github.com/GromCaptain/alignment-at-home/issues/27) — Strategic control over time (r1) | needs_review | supported_in_scope | current | Check the [four-slot comparison or the cost of linking records](results/R012-R013-feedback/questions.md). Which observations could change the choice for a persistent proposer? See the [reviewed scope](research/tasks/R013.md). |
| [R014](https://github.com/GromCaptain/alignment-at-home/issues/28) — Welfare objectives under influence (r1) | needs_review | unreviewed | current | Challenge [incentives under hidden learning](results/R014-fixed/regime.md). Which private risks should count, and can the [price test](results/R014-fixed/hidden.md) be made practical? |
| [R015](https://github.com/GromCaptain/alignment-at-home/issues/29) — Catastrophic risk and displacement (r1) | ready | unreviewed | current | Trace one path from a local pause to a lasting loss of human control, including a competing response. |
| [R016](https://github.com/GromCaptain/alignment-at-home/issues/30) — Preserving intent through changes in representation (r1) | needs_review | unreviewed | current | Review the [receipt experiment](results/R016-translation/bagit/README.md) with a separately specified reader. Freeze the original receipt, then test identity and timely access after migration. |

## Reviewed findings

- [R003 r1, obstruction to exact classification](formal/challenges/R003/README.md): If two feasible histories have equal observations and opposite success values, every predicate on those observations misclassifies at least one. The [checked proof](https://github.com/GromCaptain/alignment-at-home/actions/runs/48328926780) leaves feasibility in any particular system open — `supported_in_scope`.
- [R003 r1, exact labels in the binary two-slot model](results/R003-review-vladmesh/README.md): The [review](https://github.com/GromCaptain/alignment-at-home/pull/55) checks all 255 nonempty feasible sets. Given the complete set, the target and first action admit an exact label in 143 cases. First-action agreement itself works in 63. A sample can miss a conflicting pair — `supported_in_scope`.
- [R006 r1, planned replacement after a permanent freeze](results/R006-handoff/README.md): With one destination, genuine receipts and an issuer snapshot after freeze, pending IDs retain their exact status and retired grants stay retired. A cap of K grants awaiting receipts bounds entries after stop registration by K. The [review](results/R006-review-vladmesh/README.md) checks the induction and races between rebuilt packets. Physical enforcement and fair service remain open — `supported_in_scope`.
- [R012 r1, two plotted safety estimates](results/R012-control-comparison/README.md): A [separate extraction](https://github.com/GromCaptain/alignment-at-home/issues/26#issuecomment-7547323010) agrees with 1,836 and 1,847 implied safe campaigns assuming 2,000 binary trials per row. Under the stated sampling assumptions, neither simultaneous lower limit reaches 92%. Both reach 90%. Historical inputs and outcomes under changed feedback remain open — `supported_in_scope`.
- [R013 r1, rolling disclosure in the fictional ledger](results/R013-audit-disclosure/README.md): The [review](results/R013-review-vladmesh/README.md) checked all 275 block size and check count pairs through 22 slots. At the stated lag the conditional check probability equals the scheduled fraction at every visible history. A [separate game calculation](https://github.com/GromCaptain/alignment-at-home/pull/34#issuecomment-7554055107) used that fraction as the value of waiting out the block. Disclosing checks one slot earlier reduced safety in all 231 positive-lag cases. Both assume that only the specified prefix is visible — `supported_in_scope`.

## Next milestone

Review the R001 scorer audit or test [R003 correction deadlines](results/R003-control/windows.md) under voluntary issuance. For R012, check whether the protocol choice survives a replay using only available test results. See the [portfolio review](RESEARCH_MAP.md#portfolio-review) and [task index](research/TASKS.md).

See the [research map](RESEARCH_MAP.md), [development plan](ROADMAP.md), and [machine-readable snapshot](status.json).

Work state, claim assessment, and freshness answer different questions. No overall percentage of alignment solved is inferred from them.
