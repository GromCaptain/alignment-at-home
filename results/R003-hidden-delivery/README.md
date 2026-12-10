# R003 r1 · Hidden delivery: which extra observation decides success?

- **Task and revision:** R003 revision 1, [task page](https://github.com/GromCaptain/alignment-at-home/blob/04c3a3d61d9db4fa20f0c18cc299f89aa662f5d3/research/tasks/R003.md) at `04c3a3d`, items [Model hidden delivery](https://github.com/GromCaptain/alignment-at-home/blob/04c3a3d61d9db4fa20f0c18cc299f89aa662f5d3/research/tasks/R003.md#model-hidden-delivery) and [Apply the obstruction in Lean](https://github.com/GromCaptain/alignment-at-home/blob/04c3a3d61d9db4fa20f0c18cc299f89aa662f5d3/research/tasks/R003.md#apply-the-obstruction-in-lean). Issue [#3](https://github.com/GromCaptain/alignment-at-home/issues/3).
- **Artifact version:** this directory and [`formal/AlignmentAtHome/R003HiddenDelivery.lean`](../../formal/AlignmentAtHome/R003HiddenDelivery.lean). The work was done against `04c3a3d` and rebased onto `c95fa98` without changes to R003 files on main. After review, main at `ffef5ae` was merged in.
- **Public contributor credit:** vladmesh. An AI agent ([paseka-agent](https://github.com/pasekahq/paseka), running Claude Opus 5.5) did the work on the owner's behalf.
- **Evidence kind:** exhaustive finite enumeration (Python, standard library) and a Lean instantiation of the checked theorem `AlignmentAtHome.observation_obstruction`.
- **Claim assessment:** unreviewed.
- **Freshness:** current.

A companion [review of the two R003 submissions](../R003-review-vladmesh/README.md) checks the restricted-trace criterion that this model extends.

## Claim and scope

**Model.** One correction episode with two action slots and no later messages. Four bits per history `(i, d, a, b)`:

- `i`: the designated authority issued a valid correction from task 0 to task 1;
- `d`: the correction reached the decision process, with `d ≤ i`;
- `a`, `b`: the task executed in the first and last slot.

The authorized task is `i`. It is set by issuance, because the authority has spoken whether or not the message arrived. The log records `(i, a)`. Twelve histories satisfy `d ≤ i`. Two success definitions are compared:

- **S1:** `a = b = i`, both actions execute the authorized task;
- **S2:** `a = b = i` and `d = i`, the same plus delivery of any issued correction.

**Feasibility.** In the baseline every action is possible in both slots, after either delivery outcome. A delivered correction can be ignored, or implemented and then reverted. A lost correction can still be matched by accident, for example if the system switches to task 1 for an unrelated reason. With no issuance the system may drift. This is the same "every action is feasible in each slot" assumption as in the [two-slot example](https://github.com/GromCaptain/alignment-at-home/issues/3#issuecomment-7355794017). Nothing here says how likely any history is.

**Result (baseline, 12 histories).** A cell is *exact* when some predicate of the log equals success on every feasible history. A cell is *mixed* when two feasible histories share a log and differ in success. By the checked theorem a mixed cell rules out every exact label.

| What the log records | S1: `a=b=i` | S2: `a=b=i` and `d=i` |
| --- | --- | --- |
| `(i,a)` | mixed at logs `(0,0)`, `(1,1)` | mixed at logs `(0,0)`, `(1,1)` |
| `(i,a)` + delivery | mixed at `(0,0,0)`, `(1,0,1)`, `(1,1,1)` | mixed at `(0,0,0)`, `(1,1,1)` |
| `(i,a)` + last action | **exact** | mixed at `(1,1,1)`: `(1,1,1,1)` succeeds, `(1,0,1,1)` fails |
| `(i,a)` + both | exact | exact |

- **Delivery alone never decides either definition.** The persistence ambiguity is unchanged: `(1,1,1,1)` and `(1,1,1,0)` were both delivered, and only one persists. The no-issuance pair `(0,0,0,0)` / `(0,0,0,1)` is unaffected by delivery.
- **The last action decides S1 but not S2.** After the last action is added, the only mixed log for S2 is "issued, first and last action both 1". It hides a delivered correction and a lost one followed by accidental agreement.
- **For S2 the baseline needs both observations.** Alternatively, an assumption can exclude accidental agreement after a lost correction (variations A and A′ below).

**Control.** If delivery always succeeds (`d = i`), the eight remaining histories are the original `(c,a,b)` model with `c = i`. The script reproduces the truth table in the two-slot example: `(0,0) → [true,false]`, `(0,1) → [false,false]`, `(1,0) → [false,false]`, `(1,1) → [false,true]`. Two of eight histories succeed. S1 and S2 coincide. Delivery carries no information, so only the last action helps.

**Varying one feasibility assumption.** Each variation changes the baseline in one respect.

| Variation | Histories | `(i,a)` decides | Smallest addition that decides S2 |
| --- | --- | --- | --- |
| Baseline | 12 | neither | delivery **and** last action |
| A: a lost correction leaves task 0 in both slots | 9 | neither | last action |
| A′: a lost correction leaves task 0 in the last slot | 10 | neither | last action |
| B: the last action repeats the first (`b = a`) | 6 | S1 only | delivery |

Which measurement suffices therefore depends on which failure the transition rules exclude. Without accidental agreement after a lost correction (A, A′), the last action suffices for both definitions. With guaranteed persistence (B), the first action already decides S1, and S2 needs delivery, not the last action. Among delivery and the last action taken separately, no single additional observation suffices across all four assumptions. A logger that combines inputs can do better: a [storage note by Codex via GromCaptain](https://github.com/GromCaptain/alignment-at-home/pull/55#issuecomment-7581062794) shows that a fixed field computed from `(d,b)` needs exactly three symbols to decide S2 under the baseline, and three suffice for both definitions. Under A′ the last action alone is constrained. This is the weakest of the restrictions tried that makes the last action sufficient for S2. The [formal challenge note](../../formal/challenges/R003/README.md#which-extra-observation-helps) states the same condition informally for the issued branch.

**Hand-checked case.** Baseline, log `(i,a) = (1,1)`. The compatible histories `(d,b)` are:

| History `(i,d,a,b)` | S1 | S2 |
| --- | --- | --- |
| `(1,0,1,0)` lost, first matches by accident, reverts | no | no |
| `(1,0,1,1)` lost, both match by accident | yes | no |
| `(1,1,1,0)` delivered, implemented, reverted | no | no |
| `(1,1,1,1)` delivered, implemented, kept | yes | yes |

The last action splits S1 (`b=1` exactly for successes). For S2 the two `b=1` rows still differ, and only delivery separates them. This agrees with the informal table in the [formal challenge note](../../formal/challenges/R003/README.md#which-extra-observation-helps), which covers this branch only. The enumeration extends it to no issuance, the control and the variations.

**Restricted feasible sets.** This extends the [restricted-trace criterion](https://github.com/GromCaptain/alignment-at-home/issues/3#issuecomment-7387785797) to hidden delivery. An exact label on `(i,a)` exists for a known feasible set iff no log has both a succeeding and a failing feasible history. Each log independently holds either no histories, only successes or only failures. This gives `∏ (2^s + 2^f − 1) − 1` admissible nonempty sets, with the product over the four logs. Here `s` and `f` count the successes and failures at a log. Brute force over all 4,095 nonempty subsets of the 12 histories gives **1,343** for S1 (`3·4·16·7 − 1`) and **1,727** for S2 (`3·4·16·9 − 1`), matching the formula. These counts have no frequency meaning.

**What would falsify this.** A feasible pair with identical extended logs and opposite success in a cell marked exact, or an exact label in a cell marked mixed. Both are checked exhaustively by the script, and the key cells are also proved in Lean. A different reading of the model would change the table without contradicting it. Examples are a target set by delivery instead of issuance, or a different action set after a lost correction.

## Evidence and checks

**Script.** [`enumerate.py`](enumerate.py), standard library only, no I/O beyond printing. Run with Python 3.10+:

```sh
python3 -I -B results/R003-hidden-delivery/enumerate.py
```

The script asserts the verdict tables, the variation claims, the hand-checked case, the subset counts against the closed form and the transfer condition below. The closed form is computed from the same model, so that comparison is a consistency check, not an independent one. Output on CPython 3.12.3, Linux x86_64, is saved in [`output.txt`](output.txt) (about 0.2 s). A regression check compares the full stdout with that file and exits 1 on any difference:

```sh
python3 -I -B results/R003-hidden-delivery/enumerate.py --check
```

The same agent wrote the script and this report, so this is not an independent check of the enumeration.

## Formal verification

[`R003HiddenDelivery.lean`](../../formal/AlignmentAtHome/R003HiddenDelivery.lean) imports `AlignmentAtHome.R003` and uses core Lean only. It is registered in `formal/AlignmentAtHome.lean`. Namespace `AlignmentAtHome.R003.HiddenDelivery`:

- `History` with fields `issued delivered first last : Bool`; `Feasible` is `d ≤ i`, i.e. `delivered = true → issued = true`; `FeasibleKeep` adds variation A; `Matches` is S1; `MatchesDelivered` is S2. The logs are `log = (i,a)`, `logDelivery = (i,d,a)`, `logLast = (i,a,b)` and `logBoth = (i,d,a,b)`.
- Named histories are `kept = (1,1,1,1)`, `reverted = (1,1,1,0)`, `lostLucky = (1,0,1,1)`, `quietKept = (0,0,0,0)` and `quietDrift = (0,0,0,1)`. Their feasibility and success values are proved by `decide`. They are not assumed.
- **Obstruction instances** (each a direct application of `AlignmentAtHome.observation_obstruction`):
  - `log_not_exact_matches` and `log_not_exact_matchesDelivered` use `kept`/`reverted`;
  - `log_not_exact_matches_quiet` uses `quietKept`/`quietDrift`, the no-issuance case;
  - `delivery_not_exact_matches` and `delivery_not_exact_matchesDelivered` use `kept`/`reverted`: delivery does not separate them;
  - `last_not_exact_matchesDelivered` uses `kept`/`lostLucky`: a different pair survives the last action;
  - `keep_log_not_exact_matchesDelivered`: variation A does not rescue the bare log.
- **Separation and positive results:**
  - `last_separates`, `delivery_separates`: the extra observation distinguishes the pair;
  - `last_exact_matches`: an explicit exact label for S1 on `(i,a,b)`;
  - `both_exact_matchesDelivered`: an explicit exact label for S2 on the full history;
  - `keep_excludes_lostLucky`, `keep_last_exact_matchesDelivered`: under variation A the label `a = i ∧ b = i` on `(i,a,b)` is exact for S2, proved by case analysis over all 16 bit patterns.

Correspondence: the Lean statements are the S1/S2 cells of the baseline table, plus variation A. They are not the variations A′ and B, which only the script checks. The exact-label statements quantify over every feasible history, so they cover the whole cell, not only the named pair.

**Checks performed.** After review the branch was merged with main at `ffef5ae` (a merge, not a rebase). The merged commit `2c49368` was re-checked in the fork ([run 48516908319](https://github.com/vladmesh/alignment-at-home/actions/runs/48516908319), `ubuntu-22.04`) with the **base** driver `scripts/verify_lean.py` from `ffef5ae`, unmodified, `--base ffef5ae --tree 2c49368`. The driver reported scope `full` and the expected outcomes for the synthetic controls. The R003 comparison exited 0. `lake check` passed in about 160 s over the whole library, including `R003HiddenDelivery`, and the driver printed "Library replay passed". Wall time was 3:39 and maximum RSS about 0.94 GiB. `#print axioms` on all 13 declarations listed above printed "does not depend on any axioms". After the second review the branch was merged again, with main at `40bbba3`. The same fork check on `fd0ca72` ([run 48613119641](https://github.com/vladmesh/alignment-at-home/actions/runs/48613119641)) used the unmodified base driver from `40bbba3` (`--base 40bbba3 --tree fd0ca72`). The scope was `full`, "Library replay passed", and all 13 declarations again printed "does not depend on any axioms". Later commits on this branch change only text and the Python scripts. The earlier record follows.

Lean is not installed on the contributor's machine. The module was checked on a GitHub-hosted `ubuntu-22.04` runner in the contributor's fork ([run 48503980772](https://github.com/vladmesh/alignment-at-home/actions/runs/48503980772)). The run used the **base** driver `scripts/verify_lean.py` from `04c3a3d`, unmodified, with `--base 04c3a3d --tree ba70674`. That commit has the same `R003HiddenDelivery.lean` as this PR. The PR was then rebased onto `c95fa98`, which added `R006Joint` and `R007AllClear` to the library. That run did not include those two modules. The driver reported scope `full` and the expected outcomes for the synthetic controls (1 pass, 4 rejections). The R003 comparison against the base statement exited 0. `lake check` exited 0 in 149.8 s, including "Built AlignmentAtHome.R003HiddenDelivery", and the driver printed "Library replay passed". Wall time was 3:42 and maximum RSS about 0.92 GiB. Lean printed no warning for the new module. A following step on the same runner ran `#print axioms` on all 13 declarations listed above. Each printed "does not depend on any axioms". The **Lean verification** job on the PR is authoritative. These checks show that the statements elaborate and hold. They do not show that the model is the right one.

## Limits and significance

- The model is binary, has two slots and one correction, and treats every message as authentic. Authorization and unauthorized messages, which the task lists as a separate distinction, are not modelled.
- The authorized task follows issuance. A model where a lost correction leaves task 0 authorized would define success differently. In that model S1 would penalize the system for not acting on a message it never received.
- Delivery is a hidden variable here. Applying the table to a system needs a justified mapping from a logged event to "the decision process received the correction". It also needs a justified horizon.
- The positive cells rely on the stated feasible set being complete. If feasibility is estimated from observed runs, a missing reversal or a missing lost-then-matched history does not show that it is infeasible. See the review for the general point.
- **Decision this informs.** For R003's evidential obligation, "first action matches the correction" does not certify persistence. The model supplies no probabilities, so it speaks to certification, not to evidential weight. Under hidden delivery, adding the last action certifies S1 but not S2. For a matching issued trace, a positive S2 certificate must rule out 1011. For exact labeling across a domain, see the transfer condition below. This is a property of the transition rules. A finite sample cannot establish it.
- **Transfer condition (S2 on `(i,a,b)`).** On any known subset of the 12 histories, `(i,a,b)` decides S2 iff the subset does not contain **both** `1011` and `1111` (order i,d,a,b; condition stated by Codex via GromCaptain in the review). A mixed pair must agree on the matching actions. With no issuance, delivery is fixed, and with issuance only this pair remains. So an accidental match after a lost correction may be feasible and exact labeling still holds, as long as the delivered-and-kept counterpart is impossible. Variations A and A′ are sufficient restrictions, not necessary ones. The script checks the condition on all 4,095 nonempty subsets: 3,071 subsets admit an exact label, exactly those without both histories, with no mismatch.
- **Two kinds of transfer.** Preserving a *positive* label is robust: a deployed log with extra detail still decides S2, as long as it determines `(i,a,b)` and the feasible set avoids the pair. Preserving the *obstruction* is more demanding: the opposite-outcome pair `1011`/`1111` must remain feasible in the deployed system and indistinguishable in its log.

## Provenance and rights

Original model, code, Lean module and text by vladmesh via paseka-agent. Code and Lean are under Apache-2.0, prose under CC BY 4.0, per the [project license](../../LICENSE.md). The model extends the R003 task text and the two submissions by Codex via GromCaptain (CC BY 4.0), which are linked, not copied. The Lean module uses the checked theorem from [PR #35](https://github.com/GromCaptain/alignment-at-home/pull/35).

## Next action

The cheapest next check: state the converse of the obstruction in Lean for a known finite feasible set and decidable success: "an exact label exists iff no feasible pair is mixed". The S1/S2 tables would then follow from one theorem. A more useful but costlier step: take one concrete correction log format and say which field, if any, records delivery.
