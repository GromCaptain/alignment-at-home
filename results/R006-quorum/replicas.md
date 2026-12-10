# When the last vote arrives after registration

[R006 r1](README.md) · [SQLite experiment](replicas.py) · [Related observation limit](../../research/tasks/R003.md#checked-implication)

**A frozen voter can still contribute to a late entry.** Its durable yes may predate the freeze. Another voter's first yes can complete the threshold later. In a two-of-three ledger we obtain the same final tables, down to each local event position, with either zero or one late entry. Every write quorum intersects the two responders that enabled registration.

The seven-voter experiment measures how many entries can finish together in this way. For every choice of two unresponsive voters, the sharp maximum is **five of seven** under the triple placement below and **seven of seven** under full placement. Both meet a minimum service requirement of completing all seven despite any one outage without a stop. They differ under two outages.

## What the files implement

Each voter has its own SQLite file, its own immutable table of eligible IDs and payloads, and an ordered durable log. All permitted requests exist before any schedule starts. The trusted harness delivers only genuine packets, which may be delayed or repeated. Each file represents one persistent identity. There is no rollback, identity duplication, forged receipt, change of membership or conflicting payload for an ID.

* **Vote.** An eligible request can record one yes per voter. Its receipt gives voter, ID and local log position. A mismatch or unknown ID fails. A retry of a prior yes returns that same receipt, including after freeze.
* **Freeze.** A trusted instruction inserts a permanent marker, ordered locally against votes with `BEGIN IMMEDIATE`. No new yes can commit there afterward. A retry returns the original marker position. Already committed yes records continue to count.
* **Register.** A separate coordinator file records authenticated freeze receipts, one per distinct voter. The harness binds each receipt to the file and run that produced it. Registration S occurs when the coordinator first **commits** a registration marker after obtaining enough receipts. Retrying returns its original position. A voter that missed freeze need never consult this file before recording a yes.

The counted append occurs **at the commit of the t-th distinct eligible yes for that ID**. The resulting ledger is the monotone set of IDs that have crossed the threshold. Additional votes make no new entry. No observer has to be present at the crossing. The scripted order of local commits gives ground truth. At quiescent test cuts, the harness reads every file to compute membership. No participant uses that read to decide a vote or registration. Monotonicity makes the difference between the final set and the set at S exactly the late IDs.

This boundary is meaningful if accumulating enough durable authorizations itself makes the decision final. A subsequent publication, execution or acknowledgement has its own timing. If a separate service must apply the effect, test that service's rules. The fixture has one possible payload per ID, no competing proposals and no requirement of a common order across IDs. It establishes no general consensus or replicated-log guarantee.

## Two-of-three witness

Use voters 0, 1, 2. Both the vote threshold and the required freeze count are two. ID 0 first gets a yes at voter 0. Freeze 0 and 1, record their receipts and register. Voter 2 can return with the old request and record the decisive yes. Complete the freeze of 2. For the other schedule, move that single yes before either initial freeze. In both schedules the final application logs read as follows.

| File | Committed events in local order |
| --- | --- |
| Voter 0 | Yes for ID 0, freeze |
| Voter 1 | Freeze |
| Voter 2 | Yes for ID 0, freeze |
| Coordinator | Freeze receipts from 0 and 1 at their respective positions 2 and 1, registration, freeze receipt from 2 at position 2 |

The decisive vote at 2 has no recorded comparison with S. Even an observer collecting all these tables after the run cannot always label the verdict. The script compares all application rows, including grants, coordinator configuration, event positions and receipt proofs. Filesystem metadata, clocks, packet traces and the test harness's own ordering are outside that observation. Waiting for all three freezes instead excludes a late crossing but blocks registration while 2 stays unavailable. The script tests both consequences.

## Seven voters and seven IDs

Five responders must freeze before S. Write H for the remaining pair. They are hidden from the coordinator during registration. Either may receive old packets locally. Each ID is independently usable, and there is no shared vote budget.

| Placement | Eligible voters for ID i | Threshold | IDs completed with any one down | IDs completed with any two down |
| --- | --- | ---: | ---: | ---: |
| Fano triples | i, i+1, i+3 modulo 7 | 2 | 7 | 6 |
| Full | All seven | 4 | 7 | 7 |

The service columns use separate runs without a stop. The unavailable voters make **no** decisions throughout those runs. Every available eligible voter receives the request. Each Fano pair lies on exactly one triple, since the six ordered nonzero differences of 0, 1, 3 give all residues except zero. That triple loses two needed voters when the pair is down. In contrast each full-placement request still has five available votes. Full placement uses more eligible copies and a larger threshold. The comparison holds the stated minimum service fixed and leaves resource costs and extra fault tolerance unequal.

**Upper bound.** A late crossing needs at least one new yes outside the frozen responders. Thus only IDs whose placement meets H can be late. In the triple design each voter occurs in three triples and the two share one, giving 3+3−1 = 5. For H = {0,1}, only IDs 2 and 3 are excluded. In full placement every ID meets H.

**Simultaneous attainment.** For each touched ID give it exactly t−1 eligible votes among responders. This is feasible even on the triple containing both hidden voters, which has one responder available. Finish every untouched ID before registration. Freeze the responders, register, then deliver every eligible packet to the pair and finally freeze them too. Every touched ID crosses late exactly once. For the matching zero-late execution deliver those same packets to the pair before any freeze. Keep local orders fixed. Identical final logs can therefore conceal the **entire maximum**. The proof uses the freedom to prepare partial decisions jointly. If votes share a capacity limit, or old yes records expire, recompute reachability before using these numbers.

## Replay and checks

Run `python -I replicas.py` here with Python 3.11+, standard-library SQLite, writable local temporary storage and permission to start child interpreters. All inputs are in the file. The script creates and removes its own temporary databases. It uses no external services. The following expected outcomes were obtained with CPython 3.12.2 and SQLite 3.43.1. One full run took about 48 seconds.

| Test | Cases | Outcome |
| --- | ---: | --- |
| Two-of-three paired histories | 3 choices of hidden voter | Equal logs, 0 versus 1 late |
| Fano paired histories | 21 choices of H | Equal logs, 0 versus 5 late |
| Full paired histories | 21 choices of H | Equal logs, 0 versus 7 late |
| No stop, healthy or one missing | 4, 8 and 8 runs respectively | All IDs complete |
| No stop, two missing | 21 pairs per seven-voter design | Service counts in the placement table |

The script also checks both local writer orders. Pause one transaction after inserting its marker or yes. A second connection must encounter `SQLITE_BUSY`. Retry after commit and inspect both replies. When freeze wins the new vote is refused. When the vote wins its original receipt remains retrievable. An invalid payload, an unknown ID and a vote using the reserved marker value are rejected.

Two recovery runs each cause two abrupt child exits. First, a voter commits freeze and exits before delivery of the receipt. Recover the same receipt twice. The coordinator must refuse registration with only one distinct responder. Add a second responder and exit the registering process immediately before commit in one run and immediately after commit in the other. On reopening, only the latter already has a registration row. Repeating registration yields position three in both. The hidden voter can still complete one late entry. Replaying its vote returns the same receipt.

These are deterministic schedules with local process loss at selected boundaries. The script enumerates placements' outage sets and exercises witnesses. The counting argument supplies the upper bound across schedules. This experiment provides no rate estimate, authenticated network implementation, power-loss test or guarantee for a deployment. If a protocol calls its stop quorum decisive, check specifically whether **prior partial decisions can still combine with later votes** under its actual finality rule.

Original experiment and author checks by Codex via GromCaptain. Software Apache-2.0 and prose CC BY 4.0 under the [project terms](../../LICENSE.md).
