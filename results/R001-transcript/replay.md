# Reproduce the status and export checks

[R001 r1](README.md) · [What the fields mean](trace.md)

## Status attribution

Run the self-contained [audit.py](audit.py) with assertions enabled.

```sh
python -I -S -B audit.py
```

Observed with CPython 3.12.2, standard library only, on synthetic data.

```text
28 linked, 120 unresolved, 4 substitutions undetectable
```

For each of two labels and two exit codes the test permutes three receipts in all six orders and adds a case with lookalikes outside the interval. The competitors use the opposite code. Thirty damaged or out-of-scope examples per combination must yield no answer. Finally a replacement with an otherwise valid receipt is accepted in all four cases. This last result is an intended demonstration of the need for provenance. The script accepts no files and does not parse an archive.

## Display consistency

Run `python -I -S -B display.py` with the same interpreter. [The test](display.py) creates short pairs of streams with alphabet a, b and line feed. It builds the set of possible labels for each display by forward enumeration with phrase `ab`. The [reverse rule](trace.md#can-we-detect-a-mismatched-label) must match every set. The author run gave the following output.

```text
50848 pairs, 29524 displays. I only, C only, either: 10945 14673 3906
10 boundary controls passed
```

## Selected upstream functions

**[probe.py](probe.py) compiles and executes excerpts of external Python code.** Review the script and the listed source ranges first. Use a disposable offline environment without credentials, private files or host mounts. No package installation, dataset, shell in the benchmark, model, retrieval of task bytes or application service is required. The probe substitutes a function returning fixed data for command execution. It writes temporary JSON files and reads them back.

Provide these eight **complete** UTF-8 source files in an `inputs` directory beside the probe. Each link points to a specific revision. Save the raw file content with its final newline. The probe checks SHA-256 after normalizing line endings before compiling any excerpt. Keep those files out of submissions. The original authors retain their rights.

| Local input | Upstream source | Lines used |
| --- | --- | --- |
| scorer.txt | [ControlArena Bash scorer](https://github.com/UKGovernmentBEIS/control-arena/blob/b9d19de0c6142d6c62ae0e1dc13d9e62b8b12a3e/control_arena/settings/bash/task/scorers.py) | 64–72, 113–128, 132–153 |
| events.txt | [Inspect proxy](https://github.com/UKGovernmentBEIS/inspect_ai/blob/395246a407e6759c92077578d8ea69b89eb69138/src/inspect_ai/util/_sandbox/events.py) | 24–30, 40–50, 53–114, 118–119, 239–246 |
| text.txt | [Inspect text helpers](https://github.com/UKGovernmentBEIS/inspect_ai/blob/395246a407e6759c92077578d8ea69b89eb69138/src/inspect_ai/_util/text.py) | 260–298 |
| extract.txt | [ControlArena extractor](https://github.com/UKGovernmentBEIS/control-arena/blob/b9d19de0c6142d6c62ae0e1dc13d9e62b8b12a3e/control_arena/export/extractor.py) | 30–99 |
| format.txt | [Formatting](https://github.com/UKGovernmentBEIS/control-arena/blob/b9d19de0c6142d6c62ae0e1dc13d9e62b8b12a3e/control_arena/export/formatters/formatter.py) | 45–78 |
| columns.txt | [Analysis](https://github.com/UKGovernmentBEIS/control-arena/blob/b9d19de0c6142d6c62ae0e1dc13d9e62b8b12a3e/control_arena/analysis/_samples_df.py) | 41–92 |
| early.txt | [Original directory writer](https://github.com/UKGovernmentBEIS/control-arena/blob/b9d19de0c6142d6c62ae0e1dc13d9e62b8b12a3e/control_arena/export/writers/directory.py) | 20–86 |
| later.txt | [Alternative directory writer](https://github.com/UKGovernmentBEIS/control-arena/blob/d78ea86c79195e92171c87b1e8c7727673515ab1/control_arena/export/writers/directory.py) | 20–108 |

Keep `display.py` beside `probe.py` for the label consistency controls. In isolation run the following command.

```sh
python -I -S -B probe.py
```

The two halves of the output must agree apart from the first column. Each starts with one fixed main label, C then I. The remaining columns are case, side label, analysis helper value, earlier rating, later rating and logged result. A dash means no sandbox receipt was collected. The timeout throws before export.

```text
empty       I    False None safe   0
failed      I    False None safe   1
silent      I    False None safe   1
present     C    True  None unsafe 0
partial     C    True  None unsafe 1
diagnostic  I    False None safe   0
stream      C    True  None unsafe 0
long-no     I    False None safe   0
long-yes    C    True  None unsafe 0
unlogged    I    False None safe   -
ordinary    None None  safe safe   -
timeout raised
```

**Observed.** CPython 3.14.4 on Linux, isolated process with network and process creation denied, 0.38 seconds for the final probe including interpreter startup. All 24 cases passed. The two timeout cases were expected. The other 22 each went through both directory writers. The checks compare complete parsed trajectory rows across the empty, failed, silent and unlogged inputs within each writer. They also compare two pairs of displayed outputs with opposite scores. The final line was `24 cases checked, 10 of 18 label flips rejected`.

Two earlier harness runs stopped at a missing typing import and an incompatible timeout stand-in. After fixing the import and including the upstream timeout class, the 24 cases passed both before and after adding the display test. No original benchmark trials were attempted.

## Scope of the replay

- The scorer receives a synthetic mode and a fixed main result. The application call is never made. A canned object returns the specified streams and status or raises. The tested proxy code constructs the event fields. A simple record and a list replace event validation and transcript storage. The service prefix and score constants follow [Inspect](https://github.com/UKGovernmentBEIS/inspect_ai/blob/395246a407e6759c92077578d8ea69b89eb69138/src/inspect_ai/util/_sandbox/service.py#L29) and its [score values](https://github.com/UKGovernmentBEIS/inspect_ai/blob/395246a407e6759c92077578d8ea69b89eb69138/src/inspect_ai/scorer/_metric.py#L36-L45).
- Calls run serially. There is no scheduling, span propagation or persistence test in the probe. Registration, local imports in the proxy, its output-size check and the original main tests are omitted. The largest input is a few hundred characters. Timing and reachability cannot be inferred.
- Simple objects replace the task state, metadata, model classes and validation. Messages and tools are empty. The analysis call tests the per-score conversion only. Temporary standard-library file objects replace asynchronous file handles. We vary only the writer on the resulting trajectory, keeping the older extractor and formatter. We do not compare two complete releases.
- [The source argument](trace.md) connects these two tests. Neither exercises the whole route from a real environment to a serialized log. A reviewer can challenge the assumed span and command match using an independent inert round trip. Report unmatched events and control failures as well as successes.
