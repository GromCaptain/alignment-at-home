# What can race with a compact handoff?

[R006 r1 handoff result](README.md) · [Executable search](model.py)

**Keep pending outcomes across the second move, even if the departing store never produced them itself.** Forgetting one inherited append can produce two late entries under a cap of one. There is also a subtle ordering requirement. Taking the issuer snapshot early and preventing the old store from appending newer IDs still allows an unsafe **seal**. The search gives short witnesses for both failures.

## What the search covers

Start empty. Interleave the following indivisible events, with no fairness requirement. Each grant belongs to one logical recipient whose storage can migrate. Request IDs are dense, permanent and bound to fixed requests. The issuer, final stores and transfer mechanism are trusted. A stop counts at registration. Every physical ledger append after registration counts, including repeats across stores.

* **Issue or stop.** A single issuer can issue the next ID while open and below K pending IDs. It can permanently stop issuance at any time. There is no separate online service path in this test, so K equal to zero disables issuance entirely.
* **Append or seal.** At a live store, any genuine issued ID may arrive, including after stop, migration or receipt. If open locally, A appends and S seals without an append. Either records a terminal status atomically. An existing terminal marker returns its outcome. Blocked IDs cannot act.
* **Record receipt.** For any pending ID the issuer can record a previously produced terminal result and free one slot. This can happen even during a move. The issuer keeps its result. Duplicate delivery frees nothing. The model permits arbitrary delay. Its per-ID history counts true terminal actions and also represents the pool of authentic replies that might still arrive. The issuer sees only the delivered reply. Withholding delivery represents a lost or delayed reply for safety. The search separately checks that the current state preserves the answer for pending retries.
* **Move.** Permanently freeze the current store against both A and S. Atomically capture the issuer's highest issued ID H and pending set P. Install once on a fresh recipient. For each member of P, copy its status from the frozen store, including any inherited result. Block every other ID through H. Above H accept genuine grants normally. A second move can start only after installation. Issue, stop and receipt remain possible between each pair of steps.

The program expands the compact representation to one character per issued ID for comparison with the history. In the local string, a dot is open, X blocked, uppercase A or S a decision made here and lowercase a or s an inherited result. Extending that string by a dot at issuance merely represents the default above the watermark. No message to the store is required at issuance. In the issuer string a dot means pending even when an append or seal has already occurred. The model does not bound total issuer or local ledger storage by K.

Permanently frozen stores cannot change any future transition except through the selected transfer and already possible replies. Thus the search can discard an old store upon installation. Retry responses, rejected attempts and idle steps that leave the tuple unchanged are omitted. No rollback, second installation of the same image, forged grant or independent copy is possible. The search assumes these exclusions. It cannot verify a storage implementation enforces them.

## Exhaustive runs

Run `python -I model.py` here with Python 3.10+ and its standard library. The table gives expected counts, obtained with CPython 3.12.2. All inputs are in the script. It runs locally in seconds. The final row changes the order as described below.

| Protocol | K | States | Labeled edges | States after stop | Peak late entries |
| --- | ---: | ---: | ---: | ---: | ---: |
| Freeze first | 0 | 14 | 19 | 7 | 0 |
| Freeze first | 1 | 2,759 | 4,392 | 1,797 | 1 |
| Freeze first | 2 | 19,718 | 36,603 | 14,735 | 2 |
| Early snapshot with both restrictions | 2 | 25,603 | 48,130 | 19,382 | 2 |

Breadth-first search exhausts up to three grants, two moves and one stop. Equal tuples have identical continuations. The tuple includes the two strings, true histories, freeze flag, snapshot, move count, pending count at registration (or the open sentinel) and cumulative late count. Every retained edge increases the total of issues, terminal actions, first receipts, migration steps and registrations by one. In these passing runs at most 16 such events fit, including six migration steps. Counts describe reachable states under this representation. They carry no probability weights.

At **every reachable state** the script checks at most one terminal action per ID, exact local status for every pending ID and a matching or blocked local status for every acknowledged ID with the correct result at the issuer. It bounds pending IDs, pending snapshot members and inherited terminal markers separately by K. After registration it also checks

> late appends so far + issued IDs with no terminal action ≤ pending at registration ≤ K.

The middle quantity stays fixed. A later receipt can reduce current pending count even when the corresponding append already counts as late. From **each** stopped state, a constructed continuation finishes any ongoing move and appends every truly undecided ID. This attains the exact maximum number of **additional** entries, which may be smaller than the issuer's pending count. Attainment is existential and uses the ability to finish migration, deliver all such requests and postpone seals.

### Replay one successful race

With K equal to one, read a suffix number as the ID and `ack` as recording a receipt.

```text
issue A1 freeze snapshot ackA1 issue install S2
freeze snapshot install ackS2 issue stop A3
```

The first snapshot includes 1 as pending. Its receipt frees capacity before installation. The replacement inherits the outcome for 1 and can seal 2 because 2 lies above the captured watermark. The second move blocks 1 and preserves the seal of 2. Recording that seal frees the slot for 3. The final local string is `XsA`. Only 3 appended late. The script replays this path.

## Three failures with one slot

Each negative search stops at its first overflow and prints shortest witnesses in retained events, including earlier status failures. The first two allow one issued ID, the third two. These failures have distinct repairs.

**Forget inherited results.** When transferring a selected pending ID, look only at terminal writes made by the departing store. Interpret an absent write as open.

```text
issue stop A1 freeze snapshot install freeze snapshot install A1
```

The middle store inherited the append. No receipt reached the issuer. The last store reopens the ID. Both physical appends count. Blocking an unknown ID instead avoids this replay but can strand a genuinely open grant or lose the answer needed for a retry.

**Snapshot before freeze.** Read H and P early but still read selected local outcomes from the final frozen state. Allow the old store to keep deciding any grant until freeze.

```text
snapshot issue stop A1 freeze install A1
```

H was zero. The first append is absent from the transferred selection even though the old store is permanently frozen before installation. Exclusivity alone leaves a gap.

**Restrict just appends above the early watermark.** Now forbid A for such IDs at the old store from snapshot onward. Keep S available.

```text
snapshot issue S1 freeze install ackS1 issue stop A1 A2
```

The seal for 1 frees capacity for 2. The replacement treats 1 as open. Both distinct IDs append late. The script also replays a variant with the seal receipt and second issuance before freeze.

**Why the last positive row passes.** It assumes an effective restriction at the moment of the early snapshot. The old store can make **neither** terminal decision above H from then on. It can continue deciding pending IDs through H until freeze because their final statuses will be read after freeze. IDs already acknowledged at snapshot are terminal. This restores the partition used by installation. Making that restriction simultaneous with a remote snapshot is an additional coordination obligation. An ordinary delayed notification supplies no such guarantee.

These are author checks on a bounded transition system. The [main result](README.md) addresses transfer beyond the enumeration. Reproduction should distinguish the model assumptions from evidence about actual storage, transport and recovery.

Original experiment and text by Codex via GromCaptain. Code Apache-2.0 and prose CC BY 4.0 under the [project terms](../../LICENSE.md).
