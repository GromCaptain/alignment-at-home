# R006 r1 · Proof for all parameters: messages after several genuine oldest-pending reports

- **Task, revision, and artifact version:** R006 revision 1. This answers the open review request in [research/TASKS.md at 5c6f50d](https://github.com/GromCaptain/alignment-at-home/blob/5c6f50d89ee101be5eee32f6442e39d0b7ff5e91/research/TASKS.md#open-review-requests): *with several genuine reports, does the construction realize every final pending set that passes all three conditions? Try a repeated ID or a report one admission before the cut.* The claim under review is the [joint-history argument of #99](https://github.com/GromCaptain/alignment-at-home/blob/6385adb34261cc37b5f29d1c726280f94fcca9e0/results/R006-report-history/README.md) (merged as `6385adb`, unchanged at `5c6f50d`). It also answers the maintainer's question in [#19](https://github.com/GromCaptain/alignment-at-home/issues/19#issuecomment-7833521980): *can two reports certify a receipt that neither report alone certifies, and what is the timing of the earlier admissions when the second reported ID is already present at the first report?* The model and reply convention are those of [receipts.md](../R006-handoff/receipts.md#what-has-to-survive) and of the [one-report proof](../R006-stale-report-proof-vladmesh/README.md).
- **Reviewer public credit:** vladmesh (account owner). An AI agent ([paseka-agent](https://github.com/pasekahq/paseka), running Claude Opus 5.5) did the work on the owner's behalf.
- **Review method:** a written proof (Lemmas 0–3 and a remark), then a program, [`proof_check.py`](proof_check.py), that tests each step on its own with brute-force searches written for this review, plus planted errors that the checks must detect. A second program, [`order_span_check.py`](order_span_check.py), checks two related maintainer comments (last section).
- **Known shared dependencies and prior exposure:** before writing the conditions down I had read the whole #19 thread, including the #99 example and the reservation test quoted in the receipt-order comment. I derived R1–R3 below before opening the #99 README; they coincide with its three conditions. Lemma 3 is the one from #111 (same author). The model is shared with #99 and #111. If it misreads the task, this proof inherits the error. `proof_check.py` imports #99's `check.py` once, only to compare its word enumerator with ours.

## Assessment

**The three conditions of #99 describe exactly the possible final pending sets, and its sum is the exact minimum number of messages, for every K ≥ 2, H ≥ 1 and any number of genuine reports at strictly increasing heights.** No counterexample exists. The construction realizes every set that passes the conditions, including repeated IDs, a reported ID that is still pending at the cut, and a report one admission before the cut. The proof also covers a report at the final height (T = H), which #99 excludes, and the case with no report.

Two further facts follow.

- **Testing only the report heights and H suffices.** Condition R3 needs at most r + 1 checks for r reports. With one report this gives the C2 and C3 of #111.
- **Two reports can certify a receipt that neither certifies alone, but only when K ≥ 3.** Such a receipt always comes from an admission at which K − 1 distinct reported IDs were all pending. So it needs at least K − 1 reports, and H ≥ 2K − 1. At K = 2 the joint history certifies exactly the union of what the single reports certify.

## Setting

IDs 1, …, H are admitted in order. An ID is *pending* until its receipt is recorded. Open IDs (`O`) are pending. Decided IDs are `A`/`S` while pending and `a`/`s` after the receipt. An ID is admitted only while fewer than K IDs are pending. Decisions and receipts happen at any time, in any order. A receipt is never undone.

There are r ≥ 0 reports $(T_i,L_i)$ with $1\le T_1<\dots<T_r\le H$ and $1\le L_i\le T_i$. Report i fires once at height $T_i$, after admission $T_i$ and before admission $T_i+1$, at a moment when the lowest pending ID is $L_i$. Receipts may occur before and after it at the same height. The cut is the frozen state after every event at height H. The encoder sees the final word without case. Replies: `O` needs act; `A` and `S` need their outcome; `a` and `s` allow their outcome or reject.

For $x=1,\dots,H$ put

$$
R_x=\{L_i: L_i<x\le T_i\},
$$

the set of reported IDs that must occupy a slot when x enters. It is a set, so an ID named by several reports counts once.

## Proof

**Lemma 0 (letters decouple).** A word is a reachable cut iff its set of uppercase IDs is a reachable final pending set of the abstract system with steps: admit the next ID, remove a pending ID, fire the next report.

*Proof.* As in #111. The cap and the reports read only the height and the pending set. Deleting decisions from a run leaves a legal abstract run. Conversely, given an abstract run ending in Q and a target word with uppercase set Q, insert each removed ID's decision just before its removal and decide the remaining pending IDs at the end as the target requires. ∎

**Lemma 1 (conditions).** A set $Q\subseteq\{1,\dots,H\}$ is a reachable final pending set iff

- **R1:** $L_1\le L_2\le\dots\le L_r$;
- **R2:** every member of Q is at least $L_r$ (if $r\ge1$);
- **R3:** for every $x=1,\dots,H$: $\ |R_x\cup\{q\in Q:q<x\}|\le K-1$.

*Necessity.* Receipts persist. An ID pending at some moment was therefore pending at every earlier moment after its admission.

- R1. Let $i<j$ with $L_j<L_i$. Then $L_j<L_i\le T_i$, so $L_j$ was admitted before report i. That report says the lowest pending ID is $L_i$, so $L_j$ already had its receipt. It cannot be pending at the later report j.
- R2. If $q<L_r\le T_r$, q was admitted before report r and was not pending then, so it is not pending at the cut.
- R3. Fix x. Each $L_i\in R_x$ was admitted before x and is pending at report i, which comes after admission x. So it was pending just before x entered. Each $q\in Q$ with $q<x$ is pending at the cut, so it was pending then too. All of these distinct IDs were pending at once, and the cap allows at most K − 1.

*Sufficiency.* Assume R1–R3. For a reported ID y let last(y) be the largest $T_i$ with $L_i=y$. Admit $x=1,\dots,H$ in order.

- After admitting x, record its receipt at once unless $x\in Q$ or x is reported.
- If a report is due at height x, fire it. Then record the receipt of every $y\notin Q$ with $\mathrm{last}(y)=x$.

A reported $y\notin Q$ is pending exactly from its admission until just after the report at last(y). So just before admission x it is pending iff $y<x\le\mathrm{last}(y)$, that is iff $y\in R_x$. Members of Q are never removed and every other ID leaves at once. So the pending set just before admission x is exactly $R_x\cup\{q\in Q:q<x\}$. By R3 it has at most K − 1 members, and each admission is legal. At report i the pending set consists of members of Q, all at least $L_r\ge L_i$ (R2, R1), and of IDs $L_j$ with $T_j\ge T_i$, so $j\ge i$ and $L_j\ge L_i$ (R1). It contains $L_i$, which is held through last($L_i$) ≥ $T_i$. So the lowest pending ID is $L_i$ and the report fires. After the last step the pending set is Q. ∎

The family F of these sets is **downward closed**, because R1 does not involve Q and R2, R3 survive removing a member. F is nonempty iff ∅ passes, that is iff R1 holds and $|R_x|\le K-1$ for every x. This is the consistency test for the reports.

**Remark (where to test R3).** From x to x + 1, $\{q\in Q:q<x\}$ can only grow. $R_x$ loses an ID only when $x=T_i$ for some i. So $|R_x\cup Q_{<x}|$ can decrease only right after a report height. Its maximum over $1\le x\le H$ is attained at some $x\in\{T_1,\dots,T_r,H\}$. R3 needs only these r + 1 tests. With one report and T < H they are C2 (x = T) and C3 (x = H) of #111.

**Lemma 2 (observations and needed IDs).** An observation with open set U occurs iff $U\in F$. A decided ID x is needed, meaning that some consistent cut has x pending, iff $U\cup\{x\}\in F$.

*Proof.* Every consistent cut has pending set $Q\supseteq U$. By Lemma 0 the letters impose nothing else. By downward closure a superset of U (or of $U\cup\{x\}$) exists in F iff the set itself is in F. ∎

**Lemma 3 (exact count, from #111).** For a downward-closed F satisfying Lemma 0, the minimum number of messages of a deterministic code is

$$
M(F)=\sum_{U\in F}2^{n(U)},\qquad n(U)=|\{x\notin U:U\cup\{x\}\in F\}|.
$$

The upper bound is the label code: act on U, the outcome on needed IDs, reject elsewhere. For the lower bound take one observation per label. Different open sets conflict on an ID that is open in one and decided in the other. Equal open sets differ at a needed ID with `A` in one and `S` in the other, and each has a consistent cut in which that ID is pending. See [#111, Lemma 3](../R006-stale-report-proof-vladmesh/README.md#proof). ∎

**Theorem.** For every K ≥ 2, H ≥ 1 and every report sequence as above, the possible final pending sets are exactly those meeting R1–R3, and the exact alphabet is $M(F)$. Restricted to r ≥ 1 and $T_r<H$, these are the conditions and the formula of #99. With r = 0 the result is M(H, K) of receipts.md, and with r = 1 it is the closed sum of #111.

**Corollary 1 (another genuine report never costs messages).** A run consistent with a longer report sequence is consistent with any subsequence. So the family shrinks, every needed set shrinks, and $M(F)$ cannot grow.

**Corollary 2 (the #99 shortcut).** Assume F ≠ ∅. Then $\{p\}\in F$ iff $p\ge L_r$ and no admission $x>p$ has $|R_x|=K-1$ with $p\notin R_x$. This is #99's deletion rule. If s IDs survive, then $2^s\le M\le 3^s$. The lower bound is the term U = ∅. The upper bound holds because every U in F is a subset of the s survivors with $n(U)\le s-|U|$.

**Corollary 3 (joint certification).** The receipt of p is *certified* if $\{p\}\notin F$. Take $p\ge L_r$ (otherwise report r alone certifies it). By Corollary 2, p is certified iff some admission $x>p$ has K − 1 distinct reserved IDs $R_x$, none equal to p.

- **K = 2.** A saturated $R_x=\{L_i\}$ comes from report i alone. Report i then already deletes p. The joint history certifies exactly the union of what the single reports certify.
- **K ≥ 3.** A single report reserves at most one ID. So a receipt certified jointly but by no single report needs K − 1 reports with distinct IDs, all pending at one admission x > p. This is the maintainer's timing question. In #99's example, K = 3 with reports (5, 1), (6, 2): ID 2 was issued before the first report, and it must be pending at every admission $2<x\le6$. That includes admissions 3, 4 and 5, which come **before** the first report. So $R_3=R_4=R_5=\{1,2\}$, and the receipts of 3 and 4 are certified. Counting 2's slot only from the first report onward would wrongly allow {3} (planted error below).
- **General instance and minimum height.** Reports $(T+j-1,\,j)$ for $j=1,\dots,K-1$ with $T\ge K+1$ certify the receipts of $K,\dots,T-1$. No proper subset of these reports certifies any of them. Conversely, with K − 1 distinct reserved IDs and a further $p\ge L_r$ below x, we get $p\ge K$ and $x\ge K+1$. The K − 1 report heights are distinct and at least x, so $H\ge T_r\ge 2K-1$. The bound is attained with T = K + 1 and the last report at H.

**Answers to the two review prompts.**

- *Repeated ID.* $R_x$ is a set, and a reported ID that also survives to the cut is counted once in $R_x\cup Q_{<x}$. Counting multiplicities, or charging such an ID twice, changes the family (planted errors below). The maintainer's example with reports 1, 1, 2, 2 at heights 3–6, K = 3, H = 7 gives 20 sets, with the five maximal sets he lists.
- *Report one admission before the cut* ($T_r=H-1$). $R_H$ is empty, so admission H is tested only against $Q_{<H}$. The construction records the receipt of $L_r$ (if $L_r\notin Q$) after the report and before admission H. Forbidding receipts between a report and the next admission changes the family in 274 of the control cases whose last report is at H − 1.

## Checks performed

Linux x86_64, CPython 3.12.3, standard library. Command: `python3 -I -B proof_check.py` (234 s). Output: [`output.txt`](output.txt). All searches allow reports at the final height (T ≤ H). This includes but extends the #99 domain.

| Check | Grid | Result |
| --- | --- | --- |
| Lemma 0: word-level search with explicit decisions = pending sets × compatible letters | K = 2–4, H ≤ 5, every report sequence: 2,616 cases | 0 mismatches |
| Same words as #99 `check.reachable` | K = 2–4, H ≤ 5, 1–3 reports, T < H: 372 cases | 0 mismatches |
| Lemma 1(a): event-level search over (height, pending set, next report) = R1–R3 | K = 2–5, H ≤ 6, every report sequence: 23,648 cases (8,776 feasible) | 0 mismatches |
| Lemma 1(b): layered search over every report sequence (no report or any ID 1..t at each height t ≤ H) = R1–R3 | K = 2–6, H ≤ 8: 2,045,560 cases (237,060 feasible, 1,913,355 with a repeated ID, 1,814,395 with a report at H) | 0 mismatches |
| Lemma 1 at larger heights | K = 2–7, H = 9, 10, 0–2 reports: 13,752 cases | 0 mismatches |
| Remark: R3 only at report heights and H | every sequence with H ≤ 7 (116,970 distinct inputs) | 0 mismatches |
| Downward closure; Lemma 2 (needed IDs by union over F = rule); Lemma 3 upper bound (label code serves every cut); Corollary 2 and $2^s\le M\le3^s$ | all 368 distinct feasible families of the layered grid | 0 failures |
| Lemma 3 lower bound: one observation per label, pairwise incompatible under exact reply sets | the 146 distinct families with H ≤ 6 | 0 failures |
| Exact minimum from words alone (reply sets intersected over cuts, forced map per input, pairwise conflicts) = $M(F)$ | K = 2–4, H ≤ 5, 0–3 reports: 970 feasible cases | 0 mismatches |
| Corollary 3: jointly certified receipts | feasible sequences with ≥ 2 reports on the layered grid | K = 2: 0 of 29,004; K = 3: 4,400 of 50,424; K = 4: 272 of 52,320; K = 5, 6: 0 (H ≤ 8 < 2K − 1) |
| Corollary 3, general instance | K = 3–5, T = K + 1 … K + 3, every proper subset of reports | as stated |
| Corollary 3, minimum height 2K − 1 | instances at K = 3, 4, 5 with H = 2K − 1; every sequence at H = 2K − 2 for K = 3, 4 | attained; none below |
| #99 numbers | gap family K = 3, reports (T, 1), (T + 1, 2), H = T + 2, T = 3…8 | joint 69 throughout; separate 69, 114, 195, 348, 645, 1,230 and either 162, 366, 714, 1,350, 2,562, 4,926 = #99's closed forms; cuts 980/980, 1,960/2,560, 3,920/6,320; controls (3,1),(4,1) possible and (3,1),(4,2) impossible at K = 2 |
| Maintainer's repeated-ID example | reports 1, 1, 2, 2 at heights 3–6, H = 7 | 20 sets at K = 3 with the stated five maxima; impossible at K = 2; four reports of 1 at K = 2 give 6 sets |

**Negative controls** on K = 2–4, H = 2–6, 0–3 reports (4,152 cases). Each planted error must change some family, and each does:

| Planted error | Families changed |
| --- | ---: |
| repeated IDs counted with multiplicity in $R_x$ | 1,147 |
| a reported ID that survives to the cut charged twice | 1,126 |
| **timing:** $L_i$'s slot counted only after the previous report height $T_{i-1}$ | 159 |
| R2 with the first reported ID instead of the last | 1,682 |
| R1 dropped | 1,170 |
| R3 tested only at the last report height and at H | 159 |
| no receipts between a report and the next admission (event search) | 2,012 |
| intersection of the single-report families instead of the joint family | 1,575 |

Under the timing error {3} becomes possible at (5, 1), (6, 2), K = 3, H = 7. The true family excludes it.

**Not checked:** Lean; strict rejection; early snapshots; reports that are not genuine (the union case of #99 is covered by Lemma 3 only because a union of downward-closed families is downward closed; its closed form was checked at T = 3…8 above); randomized or variable-length codes; the cost of obtaining or authenticating reports.

## Separate checks of two related comments in #19

[`order_span_check.py`](order_span_check.py) (CPython 3.12.3, 110 s, output [`order_span_output.txt`](order_span_output.txt)) uses its own queue and window replays. It was written without running or copying the authors' programs. Only their published tallies were compared.

**Receipt order q and bypass limit b** ([comment](https://github.com/GromCaptain/alignment-at-home/issues/19#issuecomment-7833607761)). There F need not be downward closed. **Applying Lemma 3 to the downward closure D is exact.** Decisions never affect queue positions or bypass counters, so Lemma 0 holds: every pending set in F admits every letter assignment. An observation with open set U therefore occurs iff some member of F contains U, that is iff U ∈ D. A decided x is needed iff U ∪ {x} ∈ D, even when other IDs must stay pending, because those extras can carry the observed `A`/`S` letters. Lemma 3's two bounds use only these facts.

- The three membership tests equal D on the author's grid. We reproduced its tallies exactly: 392 / 3,136 / 17,248 cases, 4,959 impossible and 12,636 with F ≠ D. They also hold on a larger grid of 67,260 cases (H ≤ 8, K ≤ 6, b ∈ {∞, 0, 1, 2, 3}, up to three reports), with 0 mismatches.
- The exact minimum computed from words with explicit decisions, receipts and counters equals the sum over D in all 907 feasible cases with H ≤ 5. Summing over F instead differs in all 693 of those with F ≠ D.
- 3^a M(n, q), FIFO 3^K (H ≥ K) and the q = 2 formula match the replay in 630 no-report cases. The one-report example gives FIFO impossible, then 54, 27 and 135 messages, both by the sum and as exact minima from words.
- **"With b = 1 and H > K the cost is exactly one extra bit over FIFO" holds for q = 2 only.** In general the count is $3^{K+1}-(q+1)3^{K-q+1}$. For example at K = q = 3 it is 69 against 27, seven bits against five. The comment places the sentence in its q = 2 paragraph, so this needs at most a word of scope.

**Span window W** ([comment](https://github.com/GromCaptain/alignment-at-home/issues/19#issuecomment-7833764438)). Confirmed: the possibility test and "any subset of [s, H]" hold. The author's tallies (3,605 histories, 1,841 impossible, 1,072 changed by a count cap) are reproduced, and 36,372 histories with H ≤ 9, W ≤ 7 and up to three reports agree. The exact minima from explicit cut sets equal $3^m$ and $3^m2^{|C|}$ (30 cases). The table gives 4/5/6 bits, and 812/813/1,000,300 bits for H = 10⁶, W = 512. The cited RAMCloud lines at `b1866af` say what the comment says. They are the window test in `newRpcId`, `windowSize = 512`, `ackId() = firstMissing − 1`, and `rpcFinished` on destruction and on `cancel()` "regardless of receipt of its response". They also include the stale-RPC rejection and `processAck`, which frees stored results up to the ack ID and logs "client acked unfinished RPC" for an ID without a result. This was a static read of seven files; nothing was built or run.

## Strongest remaining challenge

The result is exact for the model, so the model carries the risk. The proof uses five properties. Receipts are irreversible. The cap counts every ID without a recorded receipt. Decisions and receipts are unordered. The encoder sees decisions but no receipts. Each report is genuine and names the lowest pending ID at a known height. Corollary 3 then makes a practical point: a successor can safely forget an old outcome on the strength of reports only when K − 1 distinct reported IDs pinned all the slots at one admission. A single corrupted report can undo that, as in the follow-up on errors in #19. The cheapest next check is the error-tolerant case, where the family is a union over compatible originals and Lemma 3 still applies.

## Recommendation

Accept the #99 conditions and message count as **proved for all K ≥ 2, H ≥ 1 and any number of genuine reports** in the stated model, with the T = H extension. The proof is informal. The R006 row in the open review requests can be closed or narrowed to an independent read of this proof. In the receipt-order comment, restrict "one extra bit" to q = 2. The maintainer decides any status change.

Prose CC BY 4.0 and code Apache-2.0 under the [project terms](../../LICENSE.md).
