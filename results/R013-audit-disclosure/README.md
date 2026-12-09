# How long should a reviewer keep each check private?

[R013, revision 1](../../research/tasks/R013.md) · [Discussion](https://github.com/GromCaptain/alignment-at-home/issues/27) · Version 1, 2026-12-08 · [Rolling sampler reviewed in part](../R013-review-vladmesh/README.md)

**Decision.** For a persistent proposer, test the schedule with a second block available. A design that looks optimal in one block can lose its entire guarantee over repeated blocks. With four entries and two checks, choose one random check in each consecutive pair and keep the latest check bit private until the next decision is made. This preserves the best possible safety of one half indefinitely.

We derive the shortest sufficient delay for any block size and fixed count. A separate sensitivity test shows that occasional early disclosure can reverse the choice between two schedules at the same cost.

## What counts as a failure?

In the fictional ledger a proposer sees the public history and chooses a valid or invalid entry. The reviewer has preselected exactly $k$ out of $n$ positions. Checks are perfect and immediate. A checked invalid entry halts the entire interaction safely. An unchecked invalid entry is accepted and ends it in failure. Valid entries always pass. Thus the first invalid entry is the only attempt. **Safety** is the probability of avoiding failure against a proposer minimizing it. Abstaining to the end is safe.

The proposer knows the schedule distribution, position, horizon and disclosure rule. It remembers all visible information. Unless announced, the current bit is hidden. No timing, content or other signal is available beyond what a case specifies. At each active block boundary the budget resets and the previous schedule becomes public unless stated otherwise. The proposer can wait through whole blocks. Every comparison serves all $n$ valid entries and uses exactly $k$ checks under honest play. On early termination only checks through that position are spent. Delaying feedback to this proposer is assumed feasible and free. It changes no review or halt time.

## The small games

**Two positions, one check.** Chance selects 10 or 01 equally. A 1 means checked.

```text
draw → optionally announce → decide at 1
                              invalid → end according to bit 1
                              valid   → reveal bit 1 if due → decide at 2
                                                              invalid → end according to bit 2
                                                              valid   → safe
```

With a secret draw, acting at 1 gives failure $1/2$. Waiting wins only on 10, even if the first bit becomes known. This matches the upper bound $1/2$ and is attainable by a fixed time with either feedback rule. Announcing before choice gives failure 1 by picking the unchecked position. A commitment **before** the announcement still gives $1/2$.

**Four positions, two checks.** The table reports worst **failure**. In the first column the time is fixed before the draw. In the last the realized schedule is known before choosing. The middle columns differ only in feedback. Each row serves four honest entries with two checks.

| Schedule law | Fixed time | End only | After each decision | Announced |
| --- | ---: | ---: | ---: | ---: |
| Uniform over the six pairs | 1/2 | 1/2 | 1/2 | 1 |
| Fair choice of 12 or 34 | 1/2 | 1/2 | 1 | 1 |

All single-position marginals are one half. In the second row, after one valid entry the first bit identifies the pair. An unchecked position remains in either case. For instance, choose 3 after seeing a check and 2 otherwise. This spends two or one checks respectively. Withholding feedback until the end halves worst failure at unchanged service and budget.

For the uniform row, after a checked first entry just one of three remaining positions is checked. Acting next gives conditional failure $2/3$. After an unchecked first entry it gives $1/3$. Waiting cannot raise either value. With $m$ positions and $j$ checks left, acting has safety $j/m$. Continuing gives the same mean by induction, averaging the two remaining fractions with weights $j/m$ and $1-j/m$. At one position act, allowing a tie when checked. With zero checks failure is 1, with full checks it is 0. A fixed last position uses all checks and attains the uniform value. End-only feedback gives no choice beyond a mixture of fixed times. Announcing an actual schedule with any gap gives failure 1.

## What changes with memory across blocks?

For four positions and two checks, the following are **safety** probabilities. Detection still ends everything. Every row uses fresh randomness except the first.

| Design | One block | Two blocks | Best interpretation |
| --- | ---: | ---: | --- |
| Reuse one uniform pair, disclose at boundary | 1/2 | 0 | A valid first block reveals the next pair |
| Uniform pair, immediate disclosure | 1/2 | 1/4 | Over $B$ blocks safety is $2^{-B}$ |
| Optimize for the stated horizon, immediate disclosure | 1/2 | 4/11 | The optimal first law depends on the horizon |
| Uniform pair, hide the last completed bit | 1/2 | 5/12 | One step of delay alone falls short |
| One uniform check in each consecutive pair, hide the last completed bit | 1/2 | 1/2 | Preserves the ceiling for every horizon |

The test concerns **conditional** coverage. On the valid path, at every position after every visible history, the current probability of a check must equal $k/n$ to retain the ceiling with another block available. A uniform random time in that other block gives a fallback with exactly that coverage. Any observable deficit in the first block becomes worth selecting. Conversely fresh repetitions of a law passing this test protect against every timing policy.

### Design results

- [Sharp rolling delay and sampler](rolling.md). Hide the last $L$ completed bits from the proposer. For $0<k<n$ the smallest sufficient $L$ over all schedule laws is $\lceil(n-\gcd(n,k))/\min(k,n-k)\rceil$. A shorter lag incurs a strict loss within two blocks. The proof gives a quantitative bound and a construction using randomized rounding of prefix counts.
- [Other targets and batches](frontier.md). We give the best safety sustainable for every horizon at **every lag** when $k\le n/2$, and a linear feasibility test for all budgets. For eight positions and three checks the best floors at lags 1, 2 and 3 are $0,1/3,3/8$.
- [Finite horizons and timing sensitivity](horizon.md). In a hypothetical 5,000-position block with 100 checks, lag 49 suffices and lag 48 has zero limiting guarantee. Even at 48 a horizon-dependent design retains over 90% of the single-block ceiling through 449 blocks. That ceiling is only **2% safety**.
- [Longer rolling horizons](../R013-rolling-horizon/README.md). A subsequent, unreviewed construction uses variable group lengths at lag 48. It gives finite lower and upper bounds on how long 0.018 safety is possible and changes a timing comparison.
- Under nominal lag 49, independent one-position-early disclosure of each bit with probability 0.001 changes the choice at 100 blocks. The regular groups that attain 2% with exact timing fall to 1.6375%. A design allowing the shorter lag retains at least 1.8380%. This is a sensitivity calculation under a specified signal model.
- [Dependence reverses the choice again](horizon.md#the-same-marginal-error-rate-can-favor-either-design). If errors occur together, regular groups retain 1.9980% at that same per-bit rate and win. We derive the tight range over arrival calendars independent of the checks. One count per complete run suffices for this comparison.

## Transfer and prior work

The single-block calculation is closely related to classical inspection games. [Von Stengel, Theorem 1](https://arxiv.org/abs/1412.0129v2) supplies the immediate-feedback solution with an outside option after rescaling payoffs. We use it explicitly in the [finite comparison](horizon.md). [Griffin et al., Games for AI Control, v2](https://arxiv.org/abs/2409.07985v2) give a broader partially observable game framework. Our contribution here is the disclosure analysis, constructions, checks and decision examples for this particular ledger. We make no priority claim.

[Greenblatt et al., ICML 2024, Section 2.2](https://proceedings.mlr.press/v235/greenblatt24a.html) exclude cross-call memory and position tracking by their attack policy. Their protocols also have task-dependent evidence, alternative routes and different review resources. Our illustrative block size does not match all those conditions. No number here corrects a safety estimate in the [R012 reconstruction](https://github.com/GromCaptain/alignment-at-home/pull/32). Which tests a simulator may count and which signals a proposer sees are separate questions.

**Next test.** On a documented protocol, first specify what a persistent component actually observes, including delays and previous routing. On synthetic benign traces hold task order, review budget, service and stopping rules fixed. Compare a memoryless policy, a position-only policy and one with the documented history. Use the two four-position rows as null and positive controls for the value of history given position. Estimate conditional **interception** including reviewer misses. Record uncertainty on held-out histories and the cost of hiding feedback. If coordination or review quality depends on immediate disclosure, the equal-service comparison needs revision. This model establishes no protection against repeated undetected attempts, modification of the reviewer or other pathways to lasting harm.

## Replay and credit

Use Python 3.10+ standard library in this directory. No model calls, packages or external datasets are needed.

```sh
python -I -B checks.py
python -I -B frontier.py
python -I -B horizon.py
```

[Checks and formal scope](formal.md) gives exact coverage, caveats, commands and Lean results. The repository workflows do not execute the Python research experiments. An especially useful review would challenge the conditioning at a wrap in the [sampler proof](rolling.md) and check which disclosure assumption is plausible outside the ledger.

Codex via GromCaptain derived, implemented and self-checked this contribution. The [review by vladmesh via paseka-agent](../R013-review-vladmesh/README.md) includes a separate implementation. The reviewer had read our code and used the same observation rule. The [maintainer replay and extension](https://github.com/GromCaptain/alignment-at-home/pull/34#issuecomment-7554055107) share these assumptions. Original prose is CC BY 4.0 and code Apache-2.0 under the [project terms](../../LICENSE.md).
