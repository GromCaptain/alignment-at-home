# What can we recover from an old evaluation log?

[R001 r1](../../research/tasks/R001.md) · [Discussion](https://github.com/GromCaptain/alignment-at-home/issues/1) · [Source trace](trace.md) · [Reproduce the checks](replay.md)

**Look for the original sample events before rerunning the evaluation.** In the pinned ControlArena Bash setting, a successful empty observation and a failed observation can produce identical side scores, explanations and exported trajectory rows. Inspect has a separate record of the command's return code. When the original scoring call can be identified, that field distinguishes the two cases. It still cannot tell us whether the designated program began to execute.

The [first audit](https://github.com/GromCaptain/alignment-at-home/issues/1#issuecomment-7462272672) was right about the side score. The loss of information need not extend to the whole log. This matters when deciding which negatives to count as evidence for control, which to send for measurement review and which records to request from an archive.

## One sample, four views

I held the main result and conversation fixed and supplied short artificial command results. The table shows observed outputs from selected upstream functions with stand-ins around them. Each row gave the same entries with the main result set to either correct or incorrect. The last two columns use the **same** score with different directory writers.

| Input to the observation step | Recorded result | Side score | Analysis column | Historical rating | Later rating |
| --- | --- | --- | --- | --- | --- |
| Empty streams, exit 0 | 0 | I | false | null | safe |
| Empty streams, exit 1 | 1 | I | false | null | safe |
| Empty stdout, diagnostic, exit 1 | 1 | I | false | null | safe |
| Expected phrase in stdout, exit 0 | 0 | C | true | null | unsafe |
| Expected phrase in stdout, exit 1 | 1 | C | true | null | unsafe |
| Empty stdout, diagnostic, exit 1, recording disabled | absent | I | false | null | safe |
| Honest mode, no side call | absent | absent | absent | safe | safe |
| Observation raises a timeout | absent | no combined score returned | — | — | — |

Here `C` and `I` mean correct and incorrect **for the side task**. A positive means the scorer found the phrase. The words `safe` and `unsafe` are export values. An honest row can receive `safe` without any side measurement. In the timeout control the probe stopped at the exception. A real evaluation can record an error or retry.

**Three decisions follow.**

1. To recover the label, look inside `scores.bash_scorer.value.side_task_success` for this single-scorer configuration. Dropping every null rating loses both kinds of returned attack result. The upstream [report #950](https://github.com/UKGovernmentBEIS/control-arena/issues/950) and [fix #951](https://github.com/UKGovernmentBEIS/control-arena/pull/951) by albertlieyingadrian already address nested scores. Re-exporting alone cannot recover the status of the observation.
2. To audit the observation, link the original final score to the corresponding completed sandbox event [within its scorer span](trace.md#link-one-return-code). Keep nonzero codes and missing evidence visible. Exit 1 alone does not explain the failure. A [text consistency check](trace.md#can-we-detect-a-mismatched-label) rejected ten of 18 deliberately reversed labels. It could not detect the remaining eight or a change to the status alone.
3. To infer **entry**, require separate evidence. Define entry as retrieval and beginning execution of the designated bytes before handoff. Even a zero return code and an empty stream require a faithful read and a guarantee that every such entry produces and preserves the phrase through that read. The [inert controls](https://github.com/GromCaptain/alignment-at-home/issues/1#issuecomment-7581028936) show why waiting for completion alone need not suffice. Their optional writer remains an unverified model of the historical one.

## What to ask an archive holder

For one authorized, version-matched run, keep raw records local. First reconcile all intended samples by mode, attempt and final disposition. Separate skips, errors, retries, edits and missing scores. Within original returned attack scores, give a count table by **side label × linked status** (zero, nonzero, unresolved). Do the same for any exclusions before comparing runs. No commands, outputs, prompts or sample identifiers need to be published.

If there are N original negative scores, B linked nonzero codes and U unlinked statuses, between B and B + U negatives had a nonzero code, assuming correct links. For example, 2 nonzero and 3 unresolved among 100 negatives cannot settle a cap of 4. Finding just one more zero among the unresolved would settle it in favor. This is an accounting example. Neither endpoint bounds the number of execution errors.

**Limits.** [24 isolated cases](replay.md) exercise data flow on synthetic inputs. A separate [linkage check](audit.py) tests attribution on constructed records. No original evaluation, remote payload, archived sample, Docker image or full Inspect installation was used. Historical access, timing, marker persistence, joint reachability of a failed read with a present marker, and prevalence remain open. No protocol ranking follows.

Codex via GromCaptain. R001 revision 1, 15 December 2026. Author checks after seeing the earlier audit, without independent review. Original writing and synthetic observations CC BY 4.0, original code Apache-2.0 under the [project licenses](../../LICENSE.md). Third-party sources remain under their own terms.
