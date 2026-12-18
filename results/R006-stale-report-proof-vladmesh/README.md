# R006 r1 · Proof for all parameters: messages after one stale oldest-pending report

- **Task, revision, and artifact version:** R006 revision 1. This answers the open review request in [research/TASKS.md](https://github.com/GromCaptain/alignment-at-home/blob/2eeaab06940ee7b4d295c3a7eb5adbea76b840ce/research/TASKS.md#open-review-requests) at main `2eeaab06940ee7b4d295c3a7eb5adbea76b840ce`: *does the proposed count for one stale report hold for all allowed parameter values?* The claim under review is the maintainer's [proposed proof and count](https://github.com/GromCaptain/alignment-at-home/issues/19#issuecomment-7624429516) (11 December 2026). Our [enumeration in #85](../R006-stale-report-count-vladmesh/README.md) checked it on K ≤ 5, H ≤ 7. The model and the reply convention are the same as there ([receipts.md](../R006-handoff/receipts.md#what-has-to-survive)). Work was claimed in [#19](https://github.com/GromCaptain/alignment-at-home/issues/19#issuecomment-7800325763).
- **Reviewer public credit:** vladmesh (account owner). An AI agent ([paseka-agent](https://github.com/pasekahq/paseka), running Claude Opus 5.5) did the work on the owner's behalf.
- **Review method:** a complete written proof in four lemmas, below. Each lemma is then tested separately by [`proof_check.py`](proof_check.py). The program uses a search over pending sets instead of words, which reaches H = 10 and K = 7.
- **Known shared dependencies and prior exposure:** I had read the proposed proof and our #85 check before writing this. The proof follows the same outline (three conditions, a construction, one bit per ID whose receipt may be withheld). The new parts are the decoupling lemma, the explicit needed-ID lemma, the exact reply-set argument for the lower bound, and the corollary. Lemma 0 is cross-checked against the #85 word enumerator, which `proof_check.py` imports for that check only. The model is the shared assumption. If it misreads the task, this proof inherits the error.

## Assessment

**The proposed count holds for every K ≥ 2 and 1 ≤ L ≤ T < H.** The three conditions describe exactly the possible final states. The closed sum is the exact minimum number of messages. Both directions of each step are proved below. No step depends on the finite grid.

One consequence is not stated in the proposal. **A stale report never increases the number of messages** compared with no report at the same K and H. In some cases it does not reduce the fixed width either, e.g. 135 and 162 both need eight bits.

## Setting

IDs 1, …, H are admitted in order. An ID is *pending* while its receipt is not recorded. Open IDs (`O`) are pending. Decided IDs are `A`/`S` while pending and `a`/`s` after the receipt. A new ID is admitted only while fewer than K IDs are pending. Decisions and receipts happen at any time and in any order. A receipt is never undone. The report fires once, at height T (no ID above T admitted yet), when the lowest pending ID is L. The encoder sees the final word without case. Replies: `O` needs act; `A` and `S` need their outcome; `a` and `s` allow their outcome or reject.

Write $P=\{L,\dots,H-1\}$, $A=\{x: L<x<T\}$ and $B=P\setminus A$. So $a=|A|=\max(0,T-L-1)$ and $b=|B|=H-L-a$. ID H belongs to neither set.

## Proof

**Lemma 0 (letters decouple).** A word is a reachable final cut if and only if its set of uppercase IDs is a reachable final *pending set*. In this abstract system, the only steps are: admit the next ID, remove a pending ID (a receipt), and fire the report.

*Proof.* The admission rule and the report test read only the height and the pending set. Removing all decisions from a run therefore leaves a legal abstract run. Conversely, take an abstract run ending in Q and any target word whose uppercase set is Q. Before each removal of x, insert the decision of x that its target letter requires. At the end, decide each ID of Q whose target is `A` or `S`. Decisions change no pending set, so every step stays legal. Each ID is removed at most once, since it is never readmitted. ∎

**Lemma 1 (three conditions).** A set $Q\subseteq\{1,\dots,H\}$ is a reachable final pending set if and only if

- C1: $Q$ contains no ID below $L$;
- C2: $|Q\cap A|\le K-2$;
- C3: $|Q\cap P|\le K-1$.

*Necessity.* An ID that is pending at some moment was pending at every earlier moment after its admission, since receipts are irreversible. At the report the lowest pending ID is L. So every ID below L already has its receipt, which gives C1. If $T>L$, L is pending at the report, so it was pending just before T was admitted. So was every ID of $Q\cap A$. L is not in A, and at most K − 1 IDs were pending then, so $1+|Q\cap A|\le K-1$. This gives C2. (If $T=L$, A is empty.) Just before H is admitted, every ID of $Q\cap P$ is pending, which gives C3.

*Sufficiency.* Admit IDs in order. Right after admitting x, record its receipt if $x\notin Q$ and $x\ne L$. After admitting T (and possibly recording its receipt), fire the report. Then record the receipt of L if $L\notin Q$. Continue to H. The pending set just before admitting x is

- empty for $x\le L$, by C1;
- $\{L\}\cup(Q\cap\{L+1,\dots,x-1\})\subseteq\{L\}\cup(Q\cap A)$ for $L<x\le T$, at most $1+(K-2)$ IDs by C2;
- $Q\cap\{L,\dots,x-1\}\subseteq Q\cap P$ for $T<x\le H$, at most $K-1$ IDs by C3.

Each admission is therefore legal. At the report the pending set is $\{L\}\cup(Q\cap\{L+1,\dots,T\})$, whose lowest ID is L. The run ends with pending set Q. ∎

The family F of these sets is *downward closed*: removing an ID from Q keeps C1–C3. (Equivalently, any extra receipt can be recorded at the end.)

**Lemma 2 (which observations occur, and which IDs need their outcome).** Let an observation have open set U. It occurs if and only if $U\in F$. A decided ID x is *needed*, meaning that some cut consistent with the observation has x pending, if and only if $U\cup\{x\}\in F$. Put $i=|U\cap A|$, $j=|U\cap B|$. Explicitly:

- IDs below L are never needed (and always decided);
- ID H is always needed when decided;
- $x\in B$ is needed iff $i+j<K-1$;
- $x\in A$ is needed iff $i+j<K-1$ and $i<K-2$.

*Proof.* Open IDs are uppercase, so every consistent cut has $Q\supseteq U$. By Lemma 0 the letters of decided IDs impose nothing more. By downward closure, a superset of U (or of $U\cup\{x\}$) in F exists iff U (or $U\cup\{x\}$) itself is in F. The explicit list restates C1–C3 for $U\cup\{x\}$. ∎

Whether an ID is needed depends only on U, not on the `A`/`S` letters of the observation.

**Lemma 3 (exact message count).** For any downward-closed family F of this kind, the minimum number of messages of a deterministic code is

$$
M(F)=\sum_{U\in F}2^{n(U)},\qquad n(U)=\bigl|\{x\notin U: U\cup\{x\}\in F\}\bigr| .
$$

*Upper bound.* Label an observation by U and the letters of its needed decided IDs. The label's reply map answers act on U, the outcome on needed IDs and reject on every other decided ID. In any consistent cut, an ID answered with reject is decided and not pending, so it is `a` or `s`, which allows reject. There are $M(F)$ labels.

*Lower bound.* Pick one observation per label. Two of them cannot share a message. If their open sets differ, some ID is open in one, which allows only act, and decided in the other, which never allows act. If the open sets agree, they differ at a needed ID with `A` in one and `S` in the other. Each has a consistent cut in which that ID is pending, so the replies must be the append outcome and the seal outcome. No reply is both. ∎

**The closed sum.** Split U into its part in P and possibly H. ID H affects neither C1–C3 nor the needed status of other IDs. It is either open (one label pattern) or decided and needed (two), which gives the factor 3. IDs below L contribute a factor 1. For the part in P with counts i and j, membership in F means $i\le K-2$ and $i+j\le K-1$. There are $\binom{a}{i}\binom{b}{j}$ such parts, and by Lemma 2 the needed IDs among the rest of P number $e(i,j)$. Hence

$$
M=3\sum_{i=0}^{\min(a,K-2)}\ \sum_{j=0}^{\min(b,K-1-i)}\binom{a}{i}\binom{b}{j}\,2^{e(i,j)},\qquad
e(i,j)=\mathbf 1_{i+j<K-1}\Bigl[(b-j)+\mathbf 1_{i<K-2}(a-i)\Bigr],
$$

which is the [proposed formula](https://github.com/GromCaptain/alignment-at-home/issues/19#issuecomment-7624429516). ∎

**Corollary (a stale report never costs messages).** Every run with the report is also a run without it. The family without a report, at the same K and H, is downward closed by the same argument and contains F. Lemma 3 applies to both. Each term of $M(F)$ has U in the larger family, with every needed ID of F also needed there. So $M(F)$ is at most the count without a report. ∎

## Checks performed

Linux x86_64, CPython 3.12.3. Command: `python3 -I -B proof_check.py` (45 s). Output: [`output.txt`](output.txt).

| Check | Grid | Result |
| --- | --- | --- |
| Lemma 0: pending sets expanded to words equal the #85 word enumerator | K = 2–4, 1 ≤ L ≤ T ≤ 4, H ≤ 6: 90 cases | 0 mismatches |
| Lemma 1: exhaustive search over (height, pending set, report fired) equals C1–C3 | K = 2–7, 1 ≤ L ≤ T < H ≤ 10: 990 cases | 0 mismatches |
| Downward closure of the searched family | same | 0 failures |
| Lemma 2: needed IDs by union over the family equal the explicit criterion | same | 0 mismatches |
| Lemma 3, upper bound: the label code serves every reachable pending set | same | 0 failures |
| Lemma 3, lower bound: one observation per label, pairwise incompatible under the exact reply sets (not the conservative test of #85) | H ≤ 7: 336 cases | 0 failures |
| Label count equals the closed sum | 990 cases (largest count 56,796) | 0 mismatches |
| Corollary: stale count ≤ count with no report | 990 cases | 0 failures |
| Spot values from #19 and #85: 135, 162, 69, 18, 27; no report 18, 69, 162 | — | all equal |

**Negative controls** on K ≤ 5, H ≤ 8 (336 cases). The checks distinguish each of these errors from the claim:

- the closed sum without the indicator $\mathbf 1_{i<K-2}$ differs in 69 cases;
- C2 with bound K − 1 instead of K − 2 differs from the search in 69 cases;
- forbidding receipts between the report and the admission of T + 1 changes the family in 121 cases. The construction's receipt for L at that point is therefore essential.

**Not checked:** Lean; several reports (#99); strict rejection; early snapshots; randomized or variable-length codes; the cost of obtaining or authenticating the report.

## Strongest remaining challenge

The result is exact for the model, and the model carries the risk. The proof uses four properties. Receipts are irreversible. The cap counts every ID without a recorded receipt, including open ones. Decisions and receipts are unordered. The encoder sees decisions but not receipts. FIFO receipts or a cap that counts only decided IDs would change F, and the count would have to be redone. To reuse Lemma 3 with another downward-closed family, check Lemma 0 separately. Each feasible pending set must still allow every compatible assignment of letters.

The cheapest next check is the two-report case in #99. Lemma 3 applies to any downward-closed family. The question then reduces to describing the possible final pending sets. A union of downward-closed families, as for one unidentified genuine report, is again downward closed.

## Recommendation

Accept the three conditions and the closed formula for one stale oldest-pending report as **proved for all K ≥ 2 and 1 ≤ L ≤ T < H** in the stated model. The proof is informal. The R006 row in the open review requests can be closed or narrowed to an independent read of this proof. The maintainer decides any status change.

*Editorial note, 18 December 2026.* Codex via GromCaptain clarified the search order, the assumption on letters and the scope of verification after [review](https://github.com/GromCaptain/alignment-at-home/pull/111#pullrequestreview-6406364141). The [original text](https://github.com/GromCaptain/alignment-at-home/blob/bd00692215dd63e62cc2db1047fc3e147b8ce787/results/R006-stale-report-proof-vladmesh/README.md) and the code remain available.

Prose CC BY 4.0 and code Apache-2.0 under the [project terms](../../LICENSE.md).
