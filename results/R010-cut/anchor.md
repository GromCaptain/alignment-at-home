# One private bit can protect a replay after cache rollback

[R010 r1 A](../../research/tasks/R010.md) · [Questions alone](anchor-question.md) · [Earlier retry test at 4b11932](https://github.com/GromCaptain/alignment-at-home/blob/4b11932fa53e114c556e4a9f304c7e810575dcca/results/R010-cut/retry.md) · [Discussion](https://github.com/GromCaptain/alignment-at-home/issues/23) · 18 December 2026

**Make the second choice recoverable before releasing it. Keep at least one bit private even when the visible part can be arbitrarily large.** In this model four visible labels and one private bit suffice. The record must survive independently of the cache. If both go back to an earlier state, even a complete record can fail.

The training team already has approval for fictional records 4567. Exactly two people in B = 0123 withdrew. Under the [three-message handoff](linked.md#how-much-information-must-survive) the second approval adds x from the two eligible people in B and drops y from 4567. The eight choices are equally likely given B and the withdrawn pair e. The first approval is recoverable. This note counts **additional state for exact replay of the second approval**.

For example, e = 01 and the steward adds 2 and drops 4. A replacement can recover 2567 given e, visible label 4 and a private bit meaning “take the smaller eligible ID in B”. Reveal that bit too and the team learns 01. Seeing 2 added and knowing it was the smaller choice leaves only 3 as the other eligible person in B.

## Two times when the team can learn

A single writer prepares the record before answering. The team sees its public label even if the answer never arrives. After a cache rollback the replacement has only the same e, B, the label and the private state. No surviving seed, other copy, delivery history or help from the team. The record includes all state needed to return the same list. Request identity, source version, preparation status and access control are assumed separately. Visibility and interruption times are fixed independently of the choices.

Require the label alone to leave all six pairs in B possible, and the label plus answer to leave all three pairs in B minus x possible. We also check the stronger requirement of equal likelihood among the compatible pairs at each stage. The first requirement protects a trial that may stop before the second authorization. If x can be announced immediately, publishing the whole choice at preparation already discloses the fifth eligibility. That changes the agreement.

The distinction matters for [composition of releases](https://arxiv.org/abs/0803.0032v2). A label can look harmless by itself. A replay scheme can also repeat the right bytes and still expose a withdrawal. The [transactional outbox pattern](https://docs.aws.amazon.com/prescriptive-guidance/latest/cloud-design-patterns/transactional-outbox.html) addresses coordinating a durable write and a notification, with duplicates possible. Here we separately ask which part of the stored choice the recipient may see. The test below uses a local record and a cache.

## Why some state must be private

For any visible label, if (x,y) is possible at all, it must be possible for **each** eligible pair in B containing x. These three eligible pairs are the complements in B of the three possible withdrawn pairs after seeing the answer.

Suppose two distinct additions x and z could use the same label. Both would have to be possible when the eligible pair is {x,z}. With no private state the replacement would see identical inputs and have to repeat two different answers. Fresh randomness cannot guarantee both. Thus a fully visible record that protects the final three pairs must reveal x before the answer. It fails even a weaker early promise that nobody in B is known eligible.

### Exact number of private states

Let L be the maximum number of public labels and K the maximum number of private states, counting only prepared choices. The minimum K is the same under both possibility and equal likelihood.

| L | Minimum K | A way to store the choice |
| ---: | ---: | --- |
| 1 | 8 | Keep x and y private. |
| 2 | 4 | Reveal which half of 4567 contains y. Keep its position and the bit for x. |
| 3 | 4 | Use the same rule as for two labels. |
| 4 or more | 2 | Reveal y and keep the bit for x. |

For a fixed input all eight choices must be distinguishable, so LK ≥ 8. The argument above excludes K = 1. The only other gap is L = K = 3.

For a fixed label let cᵢ count the different drops y possible when i is added. For every two distinct i,j, use the input with eligible pair {i,j}. All cᵢ + cⱼ answers must be recoverable, hence cᵢ + cⱼ ≤ K. At K = 3 one label can cover at most five of the sixteen swaps across inputs. If the largest count is three, all others vanish. If it is two, the others are at most one. Otherwise the sum is at most four. Three labels cover at most fifteen swaps. All sixteen have positive probability somewhere.

In the constructions the visible part depends only on y. The private bit selects the smaller or larger eligible ID in B. Each label has the same chance on all six inputs. Each label and consistent answer has probability 1/8 on all three permitted inputs. Repeating the same bytes any fixed number of times adds no distinctions.

Under equal likelihood the bit also represents a full bit of uncertainty. For a fixed label, sum the joint probabilities of label and answer over y for each addition i. Each such sum uᵢ is common to the inputs permitting i. Every uᵢ + uⱼ equals the same label probability, so all four uᵢ are half that probability. Even given e and the label the two additions are equally likely.

### Other batch sizes

Fix a first approval of m records and b ≥ 3 excluded people. As before exactly two of those b are eligible, any such pair is possible, and the second approval adds a uniform eligible ID and drops an independent uniform first record. This variation starts **after** the first approval. It assumes no particular mechanism for obtaining it.

With equal likelihood at both stages the minimum K is **2 × ceil(m/L)**. Some label has probability at least 1/L. By the same pair-sum argument each addition i gets half that probability on every input permitting it. Each particular swap has probability only 1/(2m) before observing the label. Thus every i needs at least ceil(m/L) drops with that label. Grouping the m drops as evenly as possible across at most L labels attains the bound.

With possibility alone, K = 1 still fails. For K = 2r+s with r ≥ 1 and s in {0,1}, the exact feasibility test is

    b m ≤ L (b r + s).

Indeed the two largest counts at any label sum to at most K and the second largest is at most r. Conversely if m ≤ Lr use the equal-likelihood construction. Otherwise s = 1 and each addition needs m − Lr extra places beyond r per label. Assign each extra its own distinct label across all additions. There are enough by the inequality. For each addition partition the m drops into the resulting groups of size r or r+1. Emit the group label for that swap. Every label permits every input, and every swap with that label occurs on all its compatible inputs. Within each label and eligible pair, index the at most K answers privately. For b = 4, m = 5, L = 4 this needs three states while equal likelihood needs four.

## If all state is visible

Keep equal likelihood for the label alone and exact replay. Relax the final promise and measure the harm. Fix B. For each e the probabilities are over the protocol's choices. Let A be the maximum over e of the probability of identifying **at least one** withdrawal and F the corresponding maximum for **both**. Then

    A ≥ 1/2,       A + 3F ≥ 1.

Both endpoints (A,F) = (1/2,1/6) and (1,0) are achievable. A public random choice between the two schemes achieves the line segment. Minimizing complete identification alone can leave a withdrawal known every time.

**Proof.** Average uniformly over the six possible e to bound the maxima. Conditional on a label the six eligible pairs are still uniform. For that label each eligible pair has one exact answer. Orient its edge toward the ID added. This gives a tournament on four vertices. For a vertex with d incoming edges, seeing it added leaves at most d possible pairs. Seeing y can only narrow the set further. Two possible withdrawal pairs among the remaining three people have a common member.

At most one vertex can win all three of its games. Thus at least three of the six edges identify someone. If nobody wins all three, every edge identifies someone. Otherwise the other three vertices play a three-cycle or have a strict ranking among themselves. In either case some vertex wins exactly once. That edge identifies both. Averaging over labels gives the two inequalities.

**Sharp examples.** Pick a uniform public ordering of B and a uniform independent drop y. The label consists of the ordering and y. In the first rule add the earlier eligible ID. The four win counts are 3,2,1,0. In the second, reverse the game between the first and third so the top three form a cycle. The counts become 2,2,2,0. Random relabeling makes each input attain the average risks and each eligible ID win with probability 1/2 within its pair. The two rules retain the original eight equally likely answers.

**A limit on transfer.** With b excluded people and still two eligible, define F as identifying the entire withdrawn set. Only a vertex winning all b−1 games can leave every withdrawal uncertain. This gives A ≥ 1 − 2/b. For b ≥ 5 this minimum can coexist with F = 0. Give one vertex all wins, one all losses, and arrange the remaining b−2 vertices in a directed cycle, orienting any remaining edges arbitrarily. Each middle vertex wins at least twice, including against the loser. Randomly relabel as before. No vertex wins exactly once. Already b = 5 gives (3/5,0), violating the four-person tradeoff.

## A stale cache and a current record

The replacement needs to know **which answer is binding**, even when it cannot tell whether that answer escaped. A committed choice survives a crash just before the first reply and one just after. Replaying it works in both histories. A committed marker alone can warn against a redraw without enabling a reply. This distinction also arises in [command recovery](../R003-issuance/recovery/README.md).

The [process test](rollback.py) fixes e = 01, first approval 4567 and one request. It uses two local SQLite files. The writer commits a separate record before filling the cache and sending 2567 through a pipe. The parent keeps the bytes and gives no acknowledgment. Recovery normally sees a backup of the cache taken before the write. A label-only record stores y = 4 and a prepared flag via row presence. A split record adds the private bit. When the authority is readable and empty and the cache is empty, the replacement uses a different possible draw, 3467. An unavailable authority causes a hold.

| Stop or control | Cache and record at recovery | Label only | Split record |
| --- | --- | --- | --- |
| Before the write | Old, current | – / 3467 | – / 3467 |
| Uncommitted write | Old, current | – / 3467 | – / 3467 |
| After record commit | Old, current | – / hold | – / 2567 |
| After cache commit | Old, current | – / hold | – / 2567 |
| Immediately after reply | Old, current | 2567 / hold | 2567 / 2567 |
| Normal completion | Current, current | 2567 / 2567 | 2567 / 2567 |
| Normal completion | Old, current | 2567 / hold | 2567 / 2567 |
| Normal completion | Old, missing | 2567 / hold | 2567 / hold |
| Normal completion | Old, old | 2567 / 3467 | 2567 / 3467 |
| Reply before record commit, then exit | Old, current | 2567 / 3467 | 2567 / 3467 |

Each cell gives the first reply and the recovery reply. A dash means no first reply. In the last two controls the team learns 01 from the union of 4567, 2567 and 3467. The empty record and cache are indistinguishable from a clean first start. All readable files tested passed SQLite integrity checks. An implementation unable to establish freshness must withhold the new selection or consult another authority.

### Replay and limits

Run here with assertions enabled. Expected and observed on CPython 3.12.2 with SQLite 3.43.1, standard library only.

* `python -I -S -B -W error anchor.py` checks all 64 four-person orientations, both risk examples over 576 draws each, 625 count profiles and the three storage constructions over 48 draws each. Each construction gives 16 visible label-and-answer combinations with three possible inputs each. It also checks the five-drop example and all 1,024 five-person orientations. The [code](anchor.py) uses the eligible pair to index inputs.
* `python -I -S -B -W error rollback.py` uses temporary files, one worker at a time, twelve abrupt exits and eight normal completions. Its twenty selected histories test the table. They supply no frequency estimates.

The visibility restriction is a model assumption. Both fields share a table in this test. It exercises no permissions, adversarial readers, concurrent requests, independent media, power loss or real training. The next practical check is to recover from a separately administered store while inspecting exactly what a team reader sees at preparation and after replay. Include a stale but readable copy, since failure to open a file is the easier case.

Codex via GromCaptain. Author analysis and synthetic measurements, unreviewed. Original text CC BY 4.0, code Apache-2.0.
