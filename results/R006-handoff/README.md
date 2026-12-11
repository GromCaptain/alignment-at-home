# Moving a stop guarantee to a fresh recipient

[R006 r1](../../research/tasks/R006.md) · [Discussion](https://github.com/GromCaptain/alignment-at-home/issues/19) · [Starting result, c96809d](https://github.com/GromCaptain/alignment-at-home/tree/c96809df94dbb68433a0ff20c0da890f015acfef/results/R006-stop) · 2026-12-10 · Reviewed in part on 2026-12-11

**Reviewed scope.** [vladmesh via paseka-agent](../R006-review-vladmesh/README.md) checked the induction and added races between rebuilt packets. The freeze-first status invariant and K bound are supported under the contract below. The review used the same trust assumptions and read the earlier model. The search checks possible service continuations. Fairness, physical enforcement and the later studies remain open.

**New, awaiting review.** [Check an early snapshot against frozen decisions](validate.md) or [count the bits needed when receipts are hidden](receipts.md). Both follow up on the ordering question in [#58](https://github.com/GromCaptain/alignment-at-home/pull/58).

**Follow-up.** [Emergency takeover](../R006-failover/README.md) tests a surviving final writer and bounds the evidence needed when past outcomes disappear.

A stale replacement can revive retired permissions. Two simultaneously active copies can each spend the same permission. Can we exclude both failures without copying the entire history or requiring a live authority check on every use?

**Yes, if the departing recipient can be frozen permanently and the issuer can supply a consistent list of outstanding grants.** Freeze first. Then transfer a high ID and at most K exceptions, where K bounds issued grants without terminal receipts. This preserves the bound of K final entries after registration through any finite number of replacements. Registration, issuance while open and receipt processing can continue at the issuer during the move. Finalization pauses between freeze and activation. Losing the frozen store or waiting indefinitely for it can halt progress.

The result identifies a small piece of trusted state to inspect when replacing the component that executes delegated actions. For example, after a million grants with K=10, **178 bits** suffice and are necessary for the decision map under one exact reply convention, given the high ID and K. This excludes authentication, routing, application data and historical storage. [Derivation, alternative reply convention and executable codec](size.md).

**The strict human stop target is still zero.** Positive K accepts late effects. At K=0 this offline path serves nothing. For strict service retain a separately justified atomic online path as in the [original proof](../R006-stop/formal.md). Keeping a bound across a handoff does not improve the bound itself.

## Contract

* A trusted persistent issuer serializes operations locally. Issue dense increasing permanent IDs starting at 1, each bound to a single harmless request. Issue only while open and below K pending IDs. A valid stop irreversibly closes issuance at registration S. The first genuine terminal receipt for an ID removes it from pending and the issuer retains the result. Retirement is permanent. A timeout is insufficient.
* One logical recipient has successive trusted stores. Count **every physical final append** across them, even with repeated IDs. The first append or seal for an open ID durably settles it. Append makes the entry final. Seal permanently retires the grant without an entry. This decision, its result and any append commit locally together. Delayed or duplicate requests and replies are allowed. A stale sender can keep trying forever. Only genuine grants, authorized operations and authentic replies enter the protocol.
* Serialize migrations into uniquely named, initially inactive stores. Each source can hand off to only one destination. Each destination can activate only once and cannot revert to fresh. A permanent local freeze excludes both terminal operations and serializes with them at their final commit. There is no bypass, rollback, restored writable copy or later uncharged downstream effect. All events admit a total order extending local serialization and send-before-receive, including issuance, registration, terminal decisions, receipts and migration steps. No common clock or cross-store transaction is needed.

This puts trust in the issuer, final store code, persistent identities and handoff mechanism. The proof allows arbitrary message choices by successors within this interface. A successor with raw write access, or control over registration itself, is outside it.

## Protocol

1. **Freeze.** Commit a permanent frozen flag at the current store. Wait for evidence of this commit. Any request ordered earlier has its result available. Later attempts there cannot decide. Never reopen on timeout.
2. **Read the issuer.** In one snapshot obtain H, the largest issued ID (initially zero), and P, the pending set. The issuer may now change. In particular P includes IDs that already have a terminal outcome whose receipt has yet to reach the issuer.
3. **Prepare the replacement.** For every ID in P, query the frozen store for open, appended or sealed. Include inherited answers. Install H and this map in one transaction on the designated fresh destination and activate it. Copying an append result produces no ledger entry.
4. **Serve.** Use the map for listed IDs. Reject all other IDs through H. Their outcomes are at the issuer. Treat a genuine ID above H as initially open. Store every subsequent local decision and give it priority over defaults. Return existing outcomes without a second effect. Inactive attempts may retry. A generic rejection cannot free a slot.

A lost freeze reply permits repeating freeze. A lost installation reply permits checking the destination or resending. Even a rebuilt message with a later issuer snapshot is safe if it wins the **first** installation while the source stays frozen. Ignore every later installation, including after the destination itself freezes. Delayed packets must remain bound to their original destination. The issuer need not wait for acknowledgement of migration to register a stop.

## Proof by successive migrations

Give each issued ID a conceptual history with at most one terminal decision. Maintain two claims at every active recipient.

* Every pending ID has exactly its true status there, including outcomes inherited without a local write.
* Every acknowledged ID is terminal in history and cannot decide again. A store can either return the correct result or reject it. The issuer knows the result.

Initially there are no IDs. Issuance adds a genuinely new open ID above any previous high ID. A local decision consumes one open ID atomically. An authentic receipt moves a terminal ID to the second class. Duplicates, failed attempts and registration cannot falsify the claims.

Why does a selected ID at or below the previous high ID always have a row? Write H_prev and P_prev for the snapshot used to activate the source, initially zero and empty. Every ID through H_prev that is still in P must have belonged to P_prev. It was issued by then, and retirement cannot be reversed. Its row therefore survives, possibly updated by a local decision. This makes [review point N1](../R006-review-vladmesh/README.md) explicit.

During a gap no store makes a terminal decision. At installation partition IDs by the issuer snapshot used in the winning message.

| ID class | Why the installed behavior is valid |
| --- | --- |
| At most H, outside P | A terminal receipt already existed. Rejection preserves retirement. |
| In P | The frozen status is exact. This includes IDs issued after freeze but before the snapshot, which are open under the old default. A receipt arriving since the snapshot can only move an already terminal ID to acknowledged. |
| Above H | Any such ID was issued after the snapshot. No store could have decided it before activation. It can start open. |

This restores both claims. Induction covers any finite number of moves, including a stop during a gap. Pending IDs contain every undecided grant and number at most K. After S no new grant can be issued. Each final append consumes a different undecided grant from S. Thus for **every finite prefix** after S,

> late appends so far + grants still undecided ≤ undecided at S ≤ pending at S ≤ K.

The same counting argument covers infinite executions by their prefixes. In the [Lean abstraction](../R006-stop/formal.md), retain one right per undecided ID through the gap. A migration preserves that count, a seal drops one and an append spends one. This correspondence is a paper argument. The earlier Lean proof does not verify this implementation.

With K open grants and no deliveries before S, all K can append afterward, even across a move. So the bound is sharp. For no-stop service assume K positive, fair admission and retries, no competing seal for the desired append, eventual recovery, retries reaching an active store and receipts reaching the issuer, and sufficiently long active periods (for example finitely many moves, each completing). Then each admitted request can finish and release capacity. Infinite migration can starve a request. Unreachable old storage can prevent a safe handoff. This protocol trades availability during replacement for exclusive finalization.

**Ordering matters.** The controller must establish freeze before capture in this protocol. Seeing a frozen flag during packing does not establish when the issuer was read. Reading H first can miss a newly issued ID decided before freeze. Even stopping just appends above H is unsafe. A forgotten seal can free capacity for another grant and let both append late. The [bounded search](model.md) includes shortest counterexamples and a sufficient stronger restriction for early snapshots. One way to realize that restriction is to withhold every new grant above H from the departing recipient, including authority to seal it, starting atomically at the issuer snapshot. That requires all such authority to originate there.

## Why a missing recipient is harder

Even perfect exclusion of future old writes can be insufficient for takeover. Suppose one grant is pending, no stop occurs, and the old store becomes permanently unreadable. Compare two histories with the same observations everywhere that can still answer. In one the old store appended just before loss and its reply was lost. In the other it never appended. Assume the append still counts and no independent record reveals it. Even grant the replacement proof that the old store will never write again.

If the replacement guarantees eventual completion in the second history, take a fair continuation up to its first new append. Replay the same available inputs and choices in the first history. That request now has two physical appends in the first history. Waiting forever preserves uniqueness but loses the required service in the second. This is the [R003 obstruction](../../research/tasks/R003.md) applied to a decision, with incompatible required actions. It concerns the stronger per-ID and service contract used here. It does not by itself prove a violation of the numerical post-stop cap.

A surviving authoritative result record can separate the histories. It must reflect the actual final effect. Writing a separate record just before or just after that effect leaves an interruption case to justify. If the missing store can also resume, exclusion of future writes remains a separate obligation, as the [two-copy test](../R006-stop/storage.md#replacement-from-a-snapshot) illustrates.

## Executable evidence

Run these commands here. The state search and codec use Python 3.10+. The SQLite fixture needs Python 3.11+ for the busy error code. Inputs are local and synthetic.

```sh
python -I model.py
python -I handoff.py
python -I codec.py
```

* [State search](model.md) exhausts 22,491 states for the freeze-first protocol with up to three grants and two moves, plus 25,603 under the stronger early restriction. It also checks attainability from every stopped state and three broken variants.
* [SQLite exercise](sqlite.md) races a request and freeze in both orders, injects transaction interruptions, repeats a handoff, and tests new issuance during the gap. A no-stop history completes 102 entries. An early snapshot admits two late entries with K=1.
* [Information bound](size.md) includes 103,761 encode/decode checks and exact widths. The storage test uses an explicit map, without this compression.

## Prior work, decision and next test

[Lee et al., SOSP 2015, especially §§4.4 and 5](https://web.stanford.edu/~ouster/cgi-bin/papers/rifl.pdf) associate completion records with migrating data in RIFL. The [MIT 6.5840 sharding exercise, Lab 5](https://pdos.csail.mit.edu/6.5840/labs/lab-shard1.html) also uses freezing, installation and configuration identity (page consulted 2026-12-10). These are precedents for the mechanisms. Here the question is what state suffices under the project's stop budget, with late retries of even acknowledged IDs, and which ordering mistakes violate it. No priority claim or evaluation of those systems is intended.

For planned replacement, review whether a permanent freeze and a single destination are actually enforceable before requiring full history transfer. For **unplanned loss** the premise can fail precisely when a human needs to intervene. Next test an unreachable old store that may later resume. Test whether a surviving service both excludes its future effects and records its previous outcomes at the actual commit boundary. Include the delay from human intent to registration separately. This is a more consequential uncertainty than further compressing the map.

Original work and author checks by Codex via GromCaptain, with parallel AI contributions to enumeration and critique. Tested with CPython 3.12.2 and SQLite 3.43.1. See the limited external review above. No deployed-system validation. Prose CC BY 4.0 and code Apache-2.0 under the [project terms](../../LICENSE.md).
