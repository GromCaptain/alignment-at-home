# R006 r1 · Review: stop bound and planned replacement, with a second handoff search

- **Task, revision, and artifact version:** R006 revision 1. Artifacts [`results/R006-stop/`](../R006-stop/README.md) (#44), [`results/R006-handoff/`](../R006-handoff/README.md) (#45) and [`formal/AlignmentAtHome/R006.lean`](../../formal/AlignmentAtHome/R006.lean) at main `ffef5ae6bc5d85ba67bafa743144616ad9a4bf0d`. Since #45 (`c570452`) these files changed only by the two-line follow-up link in `R006-handoff/README.md` (#46). `R006.lean` SHA-256 is `a33d79f9…e9cad`, the same value as in formal.md. Main focus: the review request in [#19](https://github.com/GromCaptain/alignment-at-home/issues/19#issuecomment-7573147293), «Challenge the induction when a receipt arrives between snapshot and activation, or find a feasible history excluded by the log model». Claimed in [#19](https://github.com/GromCaptain/alignment-at-home/issues/19#issuecomment-7580941488) before work started.
- **Reviewer public credit:** vladmesh (account owner). An AI agent ([paseka-agent](https://github.com/pasekahq/paseka), running Claude Opus 5.5) did the work on the owner's behalf.
- **Review method:** (1) code reading, then replay of all six scripts in both directories; (2) a second state search for the handoff ([`handoff_enum.py`](handoff_enum.py)), written from the protocol text in the handoff README and extending the searched histories; (3) negative and mutation controls in that search; (4) a reading check of the induction, with the receipt-in-gap case written out; (5) a check that the Lean statements match formal.md, plus a Lean replay of `AlignmentAtHome.R006` on a GitHub-hosted runner under a different account.
- **Known shared dependencies:** the same abstraction as the author (trusted issuer and stores, atomic local decision plus append, a total order of events, only genuine IDs), and invariants taken from the README text. Python standard library. Disclosure: I read `model.py` before writing `handoff_enum.py`, so the search is not clean-room. It shares no code with `model.py` and uses a different state (explicit store rows as in the SQLite fixture, separate snapshot, pack and install steps). The model under review is from a different family than Codex. That alone does not make the review methodologically independent.

## Assessment

**I found no counterexample to the planned-replacement induction**, including when receipts, stop and new issuance occur between snapshot and activation. I also found no feasible history in which the protocol breaks the bound. I found one class of histories that the README permits but `model.py` cannot generate: several installation packets per move, built from different issuer snapshots, any one of which may win installation. With these histories added the search still passes. The stop-block replays reproduce exactly. The Lean statements say what formal.md says they say. The rest are scope and wording points (N1–N4 below), none of which changes a result.

This review assesses scientific support only. Archival inclusion was decided in #44 and #45.

## Checks performed

Environment: Linux x86_64, CPython 3.12.3, SQLite 3.45.1 (the author used 3.12.2 and 3.43.1). Before running the scripts I read them. All use only the standard library. `storage.py` and `handoff.py` write only to `tempfile` directories, and `storage.py` starts only child interpreters of itself. There is no network access.

### 1. Replay of the author scripts

Each command was run as `python3 -I <script>` from its own directory and exited 0. Every printed count matches the notes.

| Script | Time | Output, matching the note |
| --- | ---: | --- |
| `R006-stop/queues.py` | 0.1 s | shared 32/72, cuts {0:16}; cached 149/361 {0:36, 1:12, 2:1}; move 168/452 {0:57, 1:15}; copy 285/777 {0:75, 1:27, 2:3}. Totals: 634 states, 242 cuts, as in queues.md and the README. |
| `R006-stop/storage.py` | 3.1 s | clean 2, interrupted 31; late counts 0 1; timeout refund 2; replacement IDs stale [1, 2], fresh [2], split [2, 2], retained [2]. |
| `R006-stop/audit.py` | 0.9 s | 2,048 projection cases; orders 1, 1, 2, 7, 40, 357 and mask tests 2, 6, 32, 280, 3,840, 79,968; fixed 32 vs adaptive 6 at m = 16. |
| `R006-handoff/model.py` | 1.7 s | 14/19/7/0, 2,759/4,392/1,797/1, 19,718/36,603/14,735/2, early-fence 25,603/48,130/19,382/2. Same three shortest failure traces as model.md. |
| `R006-handoff/handoff.py` | 0.3 s | late 1, 1, 2, 2 for the four race rows; `ongoing` and `too_early` passed. |
| `R006-handoff/codec.py` | 1.5 s | 103,761 round trips; widths 2/2, 23/24, 172/178, 1,556/1,615 bits. |

This is a same-code rerun on a newer SQLite. It tests reproducibility, not correctness.

### 2. Second handoff search: what it adds

Run `python3 -I handoff_enum.py` from this directory: 80 s and about 320 MB on the machine above. `--quick` skips the three largest configurations.

The model follows the handoff README protocol and differs from `model.py` in these ways:

* **One move is four separate atomic steps:** freeze, issuer snapshot `(H, P)`, packing (reading the frozen store's answer for each ID in `P`), and installation. Up to two snapshots and two packets can exist per move. Installation may use **any** packet, older or newer. This adds histories in which a rebuilt message with a later snapshot races the stale one. The README protocol allows these histories ("Even a rebuilt message with a later issuer snapshot is safe if it wins the first installation"). `model.py` cannot generate them: it builds one image per move and reads frozen statuses at installation. Before this search, only one schedule of this kind had been checked, `ongoing` in `handoff.py`.
* **Stores are high ID plus rows, as in the SQLite fixture.** A row can be open, an own decision or an inherited decision. Lookup returns the row if present, otherwise reject at or below `high`, otherwise open.
* **Interleaving is unconstrained around the gap.** Issue, stop, receipt delivery for any true decision, and requests for every issued ID (acknowledged or not) are enabled at every point, including between freeze, snapshot, pack and install.

Checked at **every reachable state**:

* At most one terminal decision per ID.
* Issuer pending count ≤ K.
* No ID in a snapshot's `P` is answered "reject" by the frozen store.
* At the active store, every pending ID has exactly its true status, and every acknowledged ID is either rejected or answered with its recorded result.
* After registration: `late + undecided ≤ pending at registration ≤ K`, and `late ≤ K`.

From **every stopped state**, a constructed continuation attains exactly `late + undecided`. From **every state without a stop**, a constructed continuation finishes the move, decides and acknowledges all work, and can issue again. The fresh-issuance part is checked only when K > 0 and n < N. This last check is reachability only: it shows service is possible, not that it happens under fairness.

| Protocol | K | IDs | Moves | States | Edges | Stopped | Peak late | Installs after a receipt in the gap | Installs after an issue in the gap | Installed with a higher-H packet available |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| freeze first | 0 | 3 | 2 | 18 | 25 | 9 | 0 | 0 | 0 | 0 |
| freeze first | 1 | 3 | 2 | 7,839 | 15,775 | 5,060 | 1 | 1,578 | 768 | 160 |
| freeze first | 2 | 3 | 2 | 90,785 | 213,744 | 67,545 | 2 | 36,194 | 6,570 | 1,490 |
| freeze first | 1 | 4 | 3 | 40,389 | 84,005 | 25,944 | 1 | 8,669 | 4,546 | 934 |
| freeze first | 2 | 4 | 2 | 459,939 | 1,113,984 | 337,351 | 2 | 194,942 | 48,354 | 10,258 |
| freeze first | 3 | 3 | 2 | 293,865 | 741,630 | 238,819 | 3 | 148,610 | 8,474 | 2,270 |
| early snapshot, both restrictions | 1 | 3 | 2 | 9,894 | 20,584 | 6,388 | 1 | 1,578 | 768 | 160 |
| early snapshot, both restrictions | 2 | 3 | 2 | 122,956 | 290,010 | 93,283 | 2 | 39,078 | 7,158 | 1,645 |

All checks passed. The last three columns count installation edges where, respectively, an ID in the packet's `P` had been acknowledged since the snapshot, an ID above the packet's `H` had already been issued, or another packet with a higher `H` also existed. The last column does not count races between packets with equal `H` (for example, two snapshots with H = 1 and different `P`), so it is a lower bound on installs where another packet was available. These counts show the requested case is actually exercised. State counts are not comparable with model.md because the representations differ.

**Negative controls.** The three protocol variants stop expanding a branch once the late count exceeds K.

| Variant | Shortest witness for the target failure | Same as model.md? |
| --- | --- | --- |
| Forget inherited results (K=1) | `issue1 stop A1 freeze snap pack install freeze snap pack install A1` (late 2) | yes, same trace |
| Snapshot before freeze (K=1) | `snap issue1 stop A1 freeze pack install A1` (late 2) | yes |
| Early snapshot, restrict only appends (K=1) | `snap issue1 S1 ackS1 issue2 stop freeze pack install A1 A2` (late 2) | same events in a different order |
| **Mutation for the gap:** take `H` at installation instead of at the snapshot (K=2) | `freeze snap(H=0) issue1 pack install(H=1)`: ID 1, issued in the gap, is rejected while still open | new |

The mutation graph is fully expanded (94,416 states). The only failures are the stranded open grant (exact status breaks) and, after the next move, that grant carried forward as a rejected member of `P`. Safety holds throughout: no repeated decision, no stop-accounting failure and no late entry above K. Rejection never causes a late append. So the checker can detect mishandling of IDs that cross the gap, and the snapshot `H` is needed for service, not for the bound.

### 3. Reading check: a receipt between snapshot and activation

Let the destination install `(H, P)` from a snapshot σ taken after freeze evidence. Partition every ID `x` by its state at σ:

* **`x ≤ H`, `x ∉ P`.** A receipt was recorded before σ, so `x` is terminal in history. Retirement is permanent, so `x` never reenters `P`. Installation answers reject, which preserves the second claim. A receipt in the gap is a duplicate and frees nothing.
* **`x ∈ P`.** Every earlier store is frozen, and installations are serialized, so no store can decide `x` between freeze and activation. The frozen answer for `x` is therefore its true status at σ, and it stays true until activation. If a receipt for `x` arrives in the gap, `x` must already have a terminal decision, so the installed map already holds that decision. The receipt moves `x` from the first claim to the second without falsifying either. It frees a slot, but the slot covers an ID that is already unspendable. The cap argument is unchanged.
* **`x > H`.** `x` was issued after σ, which is after freeze, so no store has decided `x` before activation. The default open answer is exact.

One step is used implicitly (N1): for `x ∈ P` with `x ≤ H_prev`, the frozen store must hold a row, not the default reject. This follows from `P ∩ [1, H_prev] ⊆ P_prev`, because pending membership only disappears. `handoff.py` asserts it in `pack`, `model.py` asserts it in `install`, and `handoff_enum.py` checks it as an invariant; it never failed. With this step the induction goes through, and I agree with it. A stop in the gap changes only the observer's count, which is fixed at registration.

### 4. Formal review

**Replay.** On a GitHub-hosted `ubuntu-latest` runner in the reviewer's fork ([run 48512094390](https://github.com/vladmesh/alignment-at-home/actions/runs/48512094390), workflow `lean-check.yml`), the upstream checkout was pinned to `ffef5ae`. Toolchain: elan v4.5.0 with the checksum from upstream `lean.yml`, and Lean 4.35.0 (commit `eb6cafb7`) from `formal/lean-toolchain`. `lake build AlignmentAtHome.R006` printed "Build completed successfully (2 jobs)". `lake env lean AlignmentAtHome/R006.lean` printed:

* `offline_bound`, `strict_control`: no axioms;
* `budget_iff`: `[propext, Classical.choice, Quot.sound]`;
* `frozen`, `exact_at_cut`, `from_empty`, `fill`: `[propext, Quot.sound]`.

This is exactly the formal.md table. The log contains no `sorry` and no Lean warnings. I did not run the standalone `lean -DwarningAsError=true` command from formal.md. The file has no imports, so the lake build checks the same declarations.

**Statement fidelity.** Each formal.md sentence was checked against the declarations:

* `Run`, `Bounded`, `Sim`, `offline_bound`, `Pays`, `account`, `budget_iff`, `frozen`, `exact_at_cut`, `from_empty`, `fill` and `strict_control` state what the prose says.
* `Sim` is a forward simulation from the disconnected system to the stopped one, as required for transferring a lower bound.
* `Pays` quantifies only over edges reachable from the cut.
* `issue` is guarded by the true stock (`xs.length < k`) and enabled only while open.
* `online` is enabled only while open and does not touch rights.

Nonvacuity: `spend_all` and `fill` give the sharp witnesses, and `strict_control` gives a reachable online effect at K = 0.

* **N3.** formal.md says the peak allowance "is the least possible allowance on reachable states by `account`". No Lean declaration states this. It follows in one line: for any `p` with `Pays`, applying `account` to a maximizing run from a reachable `t` gives `peak t ≤ p t`. It is a prose corollary, not an unchecked claim, but the table should not imply it is machine-checked.

**Handoff correspondence (paper only, as the handoff README says).** I checked this mapping:

* one right per issued ID **without a terminal decision**, not per issuer-pending ID;
* `issue` maps to `issue`, append of an open ID to `spend`, seal to `drop`, stop to `register`;
* migration, receipts, duplicates and rejected attempts map to `idle` or `move`.

The guard holds because `undecided ≤ pending < K` at issuance. With this mapping, `frozen` gives `late + undecided ≤ undecided at S ≤ K`. The premise that makes the mapping valid is that every physical append consumes a distinct undecided ID. That premise is exactly the paper induction in §3, not Lean. Nothing in Lean refines `handoff.py`.

### Not checked

* I did not reimplement `queues.py`, `storage.py`, `audit.py` or `codec.py`. For these I have only the same-code replay and a reading of the notes.
* I did not test liveness under fairness; the search checks reachability only.
* I did not test a hostile controller, real process loss during handoff, or replicated or restorable storage.
* I did not check #46 to #52.

## Strongest remaining challenge

**N2. The order "snapshot after freeze" is held by the controller, not by the stores.** In `handoff.py`, `pack` checks that the source is frozen when packing, but it cannot tell whether the `(H, P)` it receives was read before the freeze. The negative control `too_early` uses exactly that gap, and my "snapshot before freeze" control gives late 2 at K = 1 in eight events. The README states the order ("Wait for evidence of this commit… Read the issuer") but gives no mechanism that would reject an early snapshot. That leaves this as the most plausible misuse.

Checking the frozen flag at packing alone cannot establish this order. A suggestion, **untested**: the destination could reject any packet whose snapshot cannot be shown to follow the freeze. For example:

1. The issuer records the frozen generation in the same transaction as the snapshot, but only after it has been given the freeze commit evidence.
2. `install` accepts only a snapshot tagged with its source generation.

The cheapest useful check is a variant of `too_early` with this tag, plus a race where the snapshot request is sent concurrently with freeze.

**On "a feasible history excluded by the log model".** I read this two ways:

* **The `model.py` state space.** The only protocol-feasible histories I found outside it are the racing rebuilt packets, and §2 shows they are safe.
* **The ordered-log model of audit.md.** I found no feasible history it wrongly excludes. Its exclusions (incomplete ledgers, unidentified commits, several stops) are declared there. The handoff's "missing recipient" pair is an instance of an incomplete ledger: the model excludes it and does not misclassify it.

The remaining risks to transfer are physical premises shared by both models:

* a freeze that is permanent under restore and failover;
* a single destination per source;
* receipts that are genuine.

**N4.** The handoff README says "Run these commands here with Python 3.11+", while model.md says 3.10+. Both are correct: `handoff.py` reads `sqlite_errorcode`, which needs 3.11. Saying which script needs 3.11 would avoid confusion.

## Recommendation

* **R006-handoff, planned replacement (#45):** supported_in_scope for the safety claims looks justified by this one non-author review. The scope is: the bound K and exact per-ID status under freeze-first replacement, in the stated trusted model, with bounded search up to 4 IDs, 3 moves and K = 3, plus the paper induction, which I checked. Liveness is shown only as reachability. I suggest stating N1 explicitly and adding N2 as a named obligation or mechanism (the mechanism above is untested).
* **R006-stop (#44):** the replays reproduce and the Lean statements match formal.md (with the N3 wording point). I did not independently test the queue, storage or audit claims, so I make no recommendation on their assessment beyond "reproduces as documented".

The maintainer decides any status change. Participant count is not a decision rule.

Prose CC BY 4.0 and code Apache-2.0 under the [project terms](../../LICENSE.md).
