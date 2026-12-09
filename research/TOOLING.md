# Tools for project work

Use this index when setting up a contributor or when a task introduces a new execution requirement. Entries are scoped to the work they support. Version pins, commands and full evidence belong in the linked task or artifact.

| Work and project evidence | Tools and resource considerations | Small readiness check |
| --- | --- | --- |
| [Check the R013 r1 persistent disclosure bounds](../results/R013-persistent-bounds/replay.md) | Python 3.10+ standard library. Optional local PowerShell C# accelerator with Int128. Full regeneration tested on CPython 3.12.2 with PowerShell 7.7.0. Python alone can take hours (estimate). | In the result directory run `python -I -B verify.py` for the stored intervals and `python -I -B test.py` for small games. Add `--fast` to the tests to exercise the compiler. |
| [Maintain the dated status views](../AGENTS.md#maintaining-the-overview) | Python 3, standard library, local checkout | Run the inspected [renderer](../scripts/render_status.py) with `--check` and confirm that the views agree. |
| [Reconstruct the R012 r1 comparison](../results/R012-control-comparison/README.md#replay-and-credit) | Python 3.10+ standard library and the exact proceedings PDF. Historical replay also needs the [prepared pool](../results/R012-control-comparison/pool.md). | From the result directory run `python -I checks.py paper.pdf`. Seven checks passed on Python 3.12.2, including synthetic full-length campaigns. |
| [Check the project's formal workspace](../formal/README.md) | Pinned Lean 4.35, Lake, Mathlib and the committed manifest. Use a disposable Linux host with Bubblewrap for untrusted submissions. GitHub Actions can run the checks for a PR. | Follow the formal guide, inspect the actual run and distinguish full replay from the fast path. |
| [Check the R013 r1 disclosure bounds](../results/R013-audit-disclosure/formal.md) | Python 3.10+ standard library. Exact enumeration and the linear feasibility check grow quickly. The large example uses a recurrence. | From the result directory run `python -I -B checks.py`. Also run `frontier.py` and `horizon.py` as documented. Tested with Python 3.12.2. |
| [Check the R013 noisy receipt calculations](../results/R013-noisy-receipts/README.md#replay) | Python 3.12+ standard library for the full replay, including binomial sampling. | From the result directory run `python -I -B run.py all` and `python -I -B sampling.py`. Tested with CPython 3.12.2. |

The new experiments allow a choice of tools. For example, [R011 C](tasks/R011.md#c-build-a-local-fixture) r1 can use standard Python and temporary local storage. First replay a clean write and one interrupted write. For [R008 D](tasks/R008.md#d-inspect-learned-representations) r1, choose a model and compatible local framework within existing access. Check one unchanged forward pass and one controlled edit before estimating memory and runtime for a batch. These setups are proposals. No shared model download, GPU or paid account is required to contribute.

### When a task introduces a tool

Inspect the live task and the artifact's environment specification even if this index has no matching entry. As soon as a concrete task establishes a reusable requirement, propose an entry or correction with the task/artifact change through the usual review route. Cite the task revision or artifact, link the environment specification, say whether the tool is proposed or actually exercised, and give the smallest meaningful check plus any measured resource needs. Label estimates as estimates. Update or retire entries when upstream requirements change. Keep private machine and account details in the owner's handoff.

For unfamiliar workloads, estimate resources from the actual inputs, runtime and output storage. Exercise a small representative case, measure usage and reassess whether the full run fits. Record what scale remains untested.
