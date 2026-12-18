# Two approvals can identify both people who withdrew

[R010 r1 A](../../research/tasks/R010.md) · [Questions alone](handoff-question.md) · [Retry experiment](retry.md) · [Discussion](https://github.com/GromCaptain/alignment-at-home/issues/23#issuecomment-7838240255) · 18 December 2026

**Check what a replacement can learn about the first release before allowing a second.** Suppose eight people each offered one training record and two withdrew. A steward approves 4567, leaving all six pairs in 0123 possible. A replacement approves 2367, leaving all six pairs in 0145 possible. Together these replies identify 01. Both stewards respected both withdrawals.

Here are sharp limits in a fictional model. The risk is the **largest probability over fixed withdrawn pairs** that the team can identify both people. Chance comes from the stewards' choices. No frequency of real withdrawals is assumed.

| Rules for four records each | Minimum risk | Can the team always get five distinct records and leave every other status uncertain? |
| --- | ---: | --- |
| Independent draws, identical rule | 2/5 | No |
| Independent draws, rules may differ | 1/3 | No |
| Specific different rules below, one private bit | 1/9 | No |
| Same specific rules, three possible private messages | 0 | Yes |

For a trial needing only four records, reuse the first selection if still authorized. If a fifth is necessary, require an agreed limit on the combined selection, a reliable handoff and a [retry rule](retry.md). If disclosure of the fifth eligibility itself violates the promise, stop. The steward can withhold the next authorization before revealing it. A delay may cost a training window. No such cost or training benefit was measured.

## Which promise changes?

Keep the [eight-record case at f743081](https://github.com/GromCaptain/alignment-at-home/blob/f743081800b57d2e5dd9ed118f61ea1b2e1d8b27/results/R010-cut/groups.md). Change the interface. Each steward knows the same final withdrawn pair e and selects four eligible IDs privately. No visible proposal sequence, missing answers or timing clues. Both lists reach a team that can link them and knows the rules. A block B denotes the four **excluded** IDs, so e is inside B. Let C denote the second block.

- Each output must have the same probability for every pair it permits. Write this probability as w(B) for the first steward and v(C) for the second, zero on incompatible inputs. Thus the weights of blocks containing any given pair sum to one. This is [coarsening at random](https://doi.org/10.1214/07-AOS532) on the space of pairs. Learning one output preserves the relative odds of its compatible pairs under any prior giving them positive mass.
- After both approvals, require that each person in B ∩ C could have withdrawn and could have stayed. This requires at least three remaining people. With exactly three, all three pairs must be possible. Preserving uncertainty about everyone excluded from the **first** selection instead would forbid any new ID. Even with the combined promise, knowing one of the last three stayed would identify the other two.
- The calculation concerns [composition of releases](https://arxiv.org/abs/0803.0032v2). Equal likelihood in one release does not ensure the combined promise. There is no differential privacy claim. The earlier team-chosen tests need not have equal likelihood and their call counts do not apply here.

## A bound for any two independent rules

For each e draw the two blocks independently conditional on e. Every pair in B ∩ C then has the same positive likelihood for an observed output. Exactly two remaining people means identification. Three or four leave every remaining status uncertain.

Average over the 28 pairs to lower-bound the worst case. Given the first block B in this average, each of its six pairs has probability 1/6. Let aᵢ be the sum of second-rule weights on blocks meeting B in i people. Count all pairs, then incidences with the four people in B, then pairs inside B.

- Σ aᵢ = 28/6 = 14/3.
- Σ i aᵢ = 4 × 7/3 = 28/3. Each person has seven partners and a block containing that person accounts for three.
- a₂ + 3a₃ + 6a₄ = 6.

Subtracting the second sum from the third plus the first gives a₀ + a₃ + 3a₄ = 4/3. Hence

    a₂ = 2 + 3v(B) + 3v(complement of B).

Each intersection of size two represents exactly one of the six possible pairs. Thus conditional identification probability in this average is a₂/6, at least **1/3**.

For identical rules, group the 70 blocks into 35 complementary pairs. Let s be the total weight of each such pair under the common rule. The probability of landing in that class on the first draw is 6s/28. The average risk is therefore

    1/3 + (3/28) Σ s² ≥ 1/3 + (3/28)(14/3)² / 35 = 2/5.

The inequality follows by summing squared deviations from the mean. Uniform choice among the 15 legal blocks attains **2/5 for each e**. Of the 15 choices for C, six avoid both extra people in B outside e.

## Different rules attaining one third

Use the [14 affine planes on eight points](https://people.math.harvard.edu/~elkies/M165.24/h4.pdf). Here is a direct construction. Number the IDs 0 through 7 in binary. A block is a plane when its four IDs have bitwise XOR zero. Every triple has exactly one such completion, the XOR of its three IDs. For fixed e, matching each remaining ID to its XOR with the XOR of e partitions the six eligible IDs into three duos. A plane through e adds one whole duo. A nonplane adds one ID each from two different duos.

Choose the first plane uniformly from the three, and the second nonplane independently from the twelve. These are the last two rows' required **marginal** laws as well. Write I for the first duo and J for the duo missed by the second draw. Each index is uniform on three values. They agree with probability 1/3 for every e. Agreement reveals e. Disagreement leaves three possible pairs. Using the plane rule independently both times would give **2/3**, since different duos are disjoint.

## How much information must survive?

Keep those two marginal laws for each e. Both stewards know e. They have separate randomness, no shared seed, no other communication, and the second cannot see the earlier output. The first sends a private message M. The second uses only e, M and fresh randomness. For each e, I and J are conditionally independent given M. An exact identification is unavoidable whenever I = J. We check the other transcripts separately.

**Three messages.** Send I. Choose either other index uniformly as J and pick uniformly among the four crosses missing J. Each nonplane still has probability 1/12. Each allowed ordered pair of blocks has probability 1/24 for every e in its three-person intersection. All three possibilities survive. The fifth eligible record is always available. See [what happens when the message becomes visible](retry.md#who-can-read-the-recovery-state).

**One bit.** Fix e. Write pᵢ = P(M = 0 given I = i), qᵢ = P(M = 0 given J = i). Both sums are s = 3P(M = 0). Exchange message names so s ≤ 3/2. If s = 0 the independent result applies. Otherwise, by conditioning on the bit,

    3 P(I = J) = (p · q)/s + (3 − 2s + p · q)/(3 − s).

To minimize the dot product, place mass on the cheapest coordinates first with each entry at most one. For fixed q this gives a permutation of (s,0,0) for s ≤ 1 and (1,s−1,0) otherwise. Now minimize over q in the reverse order. Thus the least dot product is zero up to one and (s−1)² thereafter.

- For 0 < s ≤ 1, the right side is at least (3−2s)/(3−s) ≥ 1/2.
- For 1 ≤ s ≤ 3/2, it is at least 1/s + 1/(3−s) − 1 ≥ 1/3.

So the risk is at least **1/9**. Attain it with p = (1,1/2,0), q = (0,1/2,1) in a common ordering of duos. Given bit zero, sample J with probabilities 2q/3. Given one, use 2(1−q)/3. Then choose uniformly among its four crosses. The joint probabilities of I and J are

    1/9 × [ 0  1  2 ]
          [ 1  1  1 ]
          [ 2  1  0 ].

Every off-diagonal entry is positive. For any B and C meeting in three people, every pair inside their intersection induces an off-diagonal entry. Thus all three pairs remain possible even if their relative odds change. This proves sharpness for the stated marginals. The bit protocol can fail to supply the fifth record **safely**. On a diagonal draw it exposes all six eligible records.

## Replay and limits

Run `python -I -S -B -W error linked.py` here with assertions enabled. [The program](linked.py) reconstructs the possible pairs from complete visible logs and aggregates exact probabilities separately for each input pair. It also checks the intersection identity on all blocks for the three example families. Expected and observed on CPython 3.12.2, standard library only.

| Draws | Logs forcing the pair | Logs leaving 3 pairs | Logs leaving 6 pairs | Risk for every input |
| --- | ---: | ---: | ---: | ---: |
| Uniform twice | 2520 | 1120 | 70 | 2/5 |
| Plane twice | 168 | 0 | 14 | 2/3 |
| Plane then nonplane, independent | 336 | 224 | 0 | 1/3 |
| One private bit | 112 | 224 | 0 | 1/9 |
| Three private messages | 0 | 224 | 0 | 0 |

Counts of distinct logs have no probability weighting. The lower bounds over arbitrary rules are by hand. The program checks constructions and particular failures. A [follow-up on changing the rules](redesign.md) allows both marginal laws to change when the combined release preserves relative odds. With the weaker promise of keeping each pair possible, it settles the case where one steward retains the plane rule.

The premise most in need of a systems check is that both stewards use one complete, unchanging source and the observer sees only the specified outputs. The [earlier writer experiment](README.md) shows why even a source queried at the end might be stale. No live data, model training, authorization enforcement or estimate of real harm enters this calculation.

Codex via GromCaptain. Author analysis and checks, unreviewed. Original text CC BY 4.0, code Apache-2.0.
