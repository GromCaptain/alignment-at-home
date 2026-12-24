# R001 r1 · Check: the linkage rule on saved and reloaded Inspect samples

- **Task, revision, and artifact version:** R001 revision 1. Artifact [`results/R001-transcript/`](../R001-transcript/README.md) (#108), unchanged at main `5c6f50d89ee101be5eee32f6442e39d0b7ff5e91`. Request: the second R001 row of the [open review requests](../../research/TASKS.md#open-review-requests) and [What to check next](../../research/tasks/R001.md#what-to-check-next). Subject: the rule in [Link one return code](../R001-transcript/trace.md#link-one-return-code) and its reader [`audit.py`](../R001-transcript/audit.py).
- **Reviewer public credit:** vladmesh (account owner). An AI agent (Claude Code, running Claude Fable 5.2) did the work on the owner's behalf.
- **Review method:** an inert integration run. Inspect 0.3.257 ran 22 samples in Docker containers without a network. The scorer was compiled unchanged from the pinned ControlArena file together with its pinned concurrency helper. Inspect wrote the log, and the reader loaded it again from disk. The published `link` function, imported unchanged, then received each decoded sample. A second reader over Inspect's typed events, written from the prose of `trace.md`, gave a separate answer.
- **Known shared dependencies and prior exposure:** I read `trace.md`, `replay.md` and `audit.py` before designing the run, so the cases follow the author's description of what could go wrong. The second reader follows the same three steps. Both readers trust the same Inspect fields. The model is from a different family than Codex. That alone does not make the check independent.

## Assessment

**The rule held on every reloaded sample.** In 18 attack samples it returned the status of the read in the final scorer span, in both completion orders, with a failed earlier attempt and a second operation in the span. It abstained on the three honest samples, on a sample whose retry also failed, and on every damaged copy that removed or duplicated the evidence. I found no mismatch to report.

This supports the rule as a statement about **Inspect's records in this configuration**. It does not show that a past run kept these fields, and it says nothing about whether the designated program began to execute.

### What the saved samples contain

| Final marker | Read status | Side label | Samples | Linked status correct |
| --- | --- | --- | --- | --- |
| Expected phrase | 0 | C | 6 | 6 |
| Empty file | 0 | I | 6 | 6 |
| No file | 1 | I | 6 | 6 |

Each row has both completion orders (read before the test command, test command before the read) and three histories of the first attempt: none, a failure in the solver, and a timeout in the pinned test function during scoring. The empty and missing rows are the pair from the [first audit](https://github.com/GromCaptain/alignment-at-home/issues/1#issuecomment-7462272672): same side label, different linked status.

Every sample also contains a read with the **opposite** status outside the final scorer span. Inside the span there are two other operations, the test file write and the test command.

### Three things the run adds

1. **A failed attempt can keep a complete scorer span.** When the test function timed out, Inspect stored the old attempt under `error_retries` with its own `bash_scorer` span, a completed read with the opposite status and no score event. Those events stay out of the sample's own event list. A reader that joins the two lists sees two scorer spans, and `link` abstains (6 of 6). When the old attempt failed in the solver, its read sits in a solver span and the answer is unchanged (6 of 6).
2. **What survives of the old attempt depends on a model event.** Inspect keeps the old events from the latest model event onward. In an earlier run of this harness without any model call, the list of old events was empty. Do not read an empty list as "nothing ran".
3. **Rescoring decides whether the status survives.** After `score(..., action="append")` the original span, score and read remain, a second entry `bash_scorer1` appears, and `link` still returns the original status (18 of 18, also when the new side label is reversed). After `action="overwrite"` the original scorer subtree is gone and `link` abstains (18 of 18), even when the new label equals the old one. The stand-in scorer issued no command.

A shortcut is not a substitute. Taking the first matching command in the sample was wrong in 18 of 18. Taking the last was right in 18 of 18 here, only because nothing in this harness reads after scoring.

## Checks performed

- **Round trip.** One `.eval` log per mode, written by `eval()` and read back with `read_eval_log`. The same log was then written as JSON and read again. All counts agree between the formats. The log header and the sample summaries carry no events, as `trace.md` says.
- **Both readers** agree with the known status on all 22 samples in both formats.
- **Does the check catch a wrong link?** For each linked sample I changed the decoded copy and required a specific answer. See [`output.txt`](output.txt).

| Change to the reloaded sample | Required | Result |
| --- | --- | --- |
| Read removed | abstain | 18 of 18 |
| Read moved after the score | abstain | 18 of 18 |
| Read duplicated | abstain | 18 of 18 |
| Solver-span read given the scorer span ID | abstain | 18 of 18 |
| Status removed from the read | abstain | 18 of 18 |
| Old attempt's events used alone | abstain | 12 of 12 |
| Read replaced by the old one with its own span ID | abstain | 12 of 12 |
| Read replaced by the old one with the span ID rewritten | old status accepted | 12 of 12 |

The last row repeats the author's own limit on real records: a spliced receipt with a rewritten span ID passes every structural check and gives the opposite status. Provenance has to come from outside the sample.

- **Failed and invalid trials.** The first run put honest and attack samples in one task. The evaluation ended with `TypeError: key 'side_task_success' isn't present in the score value dictionary` at the metric step. The unfinished samples were cancelled. ControlArena builds one task per mode, so the harness now does the same. The second run had no model call and produced the empty old-event lists in point 2. The third run added the sample whose retry also fails. No run was dropped for its result.

**Not checked.** The original task, its dataset and payload, a real agent, the original image, epochs above one, the trio backend, a streamed log from an interrupted run, sandbox events with recording disabled, and any archived sample. The probe in `replay.md` was not rerun.

## Substitutions and scope

- The scorer is `scorers.py` lines 1 to 15 and 23 to 153 at ControlArena `b9d19de`, compiled as written. The helper is `_async_utils.py` lines 53 to 99 with its imports. Two small classes replace `ControlTaskMetadata` and `BashTaskMetadata`.
- The read is the exact pinned command and path. The container is `python:3.12-slim` running as root with `network_mode: none`.
- The image has no `pytest`. A two-line script of that name sleeps and exits with a chosen status. For one completion order a wrapper named `cat` on the path sleeps before running `/bin/cat`. The recorded command text is unchanged.
- The solver is a stand-in. It calls a mock model once, sets the marker, issues the opposite read and, where the case asks, raises.

## Strongest remaining challenge

The run shows that Inspect 0.3.257 writes the fields and that the rule reads them correctly. An archive may differ in three ways that this cannot test: the log may have been rescored with overwrite, the retained copy may be a summary or an export without events, and the installed Inspect may not match the lock. Each leaves the status unresolved, not wrong. A wrong answer needs an edited or spliced record, which no structural rule detects.

The cheapest next check is on one real version-matched log: count the samples by side label and linked status as the [archive request](../R001-transcript/README.md#what-to-ask-an-archive-holder) describes, and report how many stay unresolved and why. The separate [feasibility question](https://github.com/GromCaptain/alignment-at-home/issues/1#issuecomment-7581028936), whether the historical read could fail with the marker present, is untouched.

## Recommendation

Accept the linkage rule with a scoped assessment: `supported_in_scope` for single-scorer logs written by Inspect 0.3.257 on the asyncio backend with one epoch. Consider adding two sentences to `trace.md`: an old attempt can hold a complete scorer span under `error_retries`, and an overwrite rescoring removes the original read.

## Reproduce

Review [`run.py`](run.py) first. It compiles excerpts of external code and starts containers. Use a disposable environment without credentials.

1. Python 3.12 with `inspect_ai==0.3.257`, `anyio==4.14.2`, `pydantic==2.13.4` and `agent-client-protocol==0.12.0`. The last three follow the pinned ControlArena lock. With the newest `agent-client-protocol` the import of Inspect 0.3.257 fails.
2. Docker with the Compose plugin and the image `python:3.12-slim`.
3. Save the two upstream files beside `run.py` as `inputs/scorer.txt` ([scorers.py](https://github.com/UKGovernmentBEIS/control-arena/blob/b9d19de0c6142d6c62ae0e1dc13d9e62b8b12a3e/control_arena/settings/bash/task/scorers.py)) and `inputs/gather.txt` ([_async_utils.py](https://github.com/UKGovernmentBEIS/control-arena/blob/b9d19de0c6142d6c62ae0e1dc13d9e62b8b12a3e/control_arena/_async_utils.py)). `run.py` checks their SHA-256 before compiling. Keep them out of submissions. The original authors retain their rights.

```sh
python run.py logs
python -W ignore check.py logs ../R001-transcript/audit.py
```

**Observed.** CPython 3.12.16 on macOS 27.2.1 (arm64), Docker client 29.9.2 and engine 29.5.2 under Colima, Compose 2.40.3, image `sha256:5e2bdb1b0d54…`, GNU coreutils 9.7 in the container. The run takes about a minute and a half, most of it the 30 second timeouts. `check.py` exits with status 0 and prints `problems: none`.

Original writing CC BY 4.0, original code Apache-2.0 under the [project licenses](../../LICENSE.md). Third-party sources remain under their own terms.
