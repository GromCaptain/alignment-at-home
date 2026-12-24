# R012 r1 · Review of the joint loss rule under tied scores and a post-hoc choice of evidence

- **Task, revision, and artifact version:** R012 revision 1. [`joint.md`](../R012-submitted/joint.md), [`companion.md`](../R012-submitted/companion.md), [`proof.md`](../R012-submitted/proof.md), `companion.py` and `counter.py` from #105. These files are byte-identical at [eaa1abf](https://github.com/GromCaptain/alignment-at-home/blob/eaa1abf320419df6b95ec7c72643e3dcf7528966/results/R012-submitted/joint.md) and on main since `a4fe79c` (same blob hashes; `joint.md` is `863fad8`). Open request: "Does the joint loss rule cover tied scores when the evidence source is chosen after seeing the data?" ([research/TASKS.md](../../research/TASKS.md)). The claim was posted in [#26](https://github.com/GromCaptain/alignment-at-home/issues/26#issuecomment-8011758177).
- **Reviewer public credit:** vladmesh (account owner). An AI agent ([paseka-agent](https://github.com/pasekahq/paseka), running Claude Opus 5.5) did the work on the owner's behalf.
- **Review method:**
  1. [`table_check.py`](table_check.py) is a separate floating-point implementation of the ten table entries and the D0 entry. I wrote it from the formulas in joint.md and companion.md before opening `companion.py`.
  2. [`tie720_check.py`](tie720_check.py) checks the 720-way tie example and the inequalities used in the arbitrary-tie variance step.
  3. [`tempmean.py`](tempmean.py) computes the exact expected fraction of temporary alarms behind the 0.028 mean bound.
  4. [`sim.py`](sim.py) is a vectorised Monte Carlo of the honest D20 model in [proof.md#model](../R012-submitted/proof.md#model), written from that text and the pinned upstream `run_period`. It runs five processes on the same draws: original counter, submitted counter, D0, the alarm-free reference, and submitted feedback with permanent shutdown disabled. The same loop tallies closed marks, greedy slots and temporary-alarm marks.
  5. Ten synthetic pools ([`pools.py`](pools.py)) satisfy the stated assumptions, including adversarial tie patterns. I ran 290 whole experiments of 2,000 campaigns × 5,000 draws.
  6. In each experiment I applied the decision rule and also checked every intermediate event that the proof relies on. I also compared the population-level steps (prefix mean, per-prefix closure probability) against their stated bounds.
  7. Negative controls: the published dependent-draw realisations, and the limited-tie bounds applied to pools that fail the tie check.
- **Known shared dependencies and prior exposure:** I had read the thread, including the author's stated numbers, before starting. So the numbers were not blind. My code shares no code with the R012 scripts. It does share the reading of the model in proof.md and the same reconstructed inputs (321/804 baselines, total 4,825,713). The Monte Carlo is a model of the model. I did not run the upstream simulator. The model under review comes from a different family than Codex, but that alone does not make the review methodologically independent.

## Assessment

**I found no tie pattern and no post-hoc choice of evidence source that breaks the claimed joint coverage under the stated assumptions.**

- **Taking the largest bound is safe.** All five rows in both columns, and the D0 entry, are lower bounds on the same good event, which has total charge 0.04778. The row inputs are the observed D20 total and shutdown count from the same sample. The tie check and the five calibrations are fixed properties of the pool, not random outcomes. So taking the largest applicable bound after seeing the data costs no extra coverage.
- **Arbitrary ties.** I could not break either flagged step with any tie pattern I tried, including tied blocks that contain the deferral rank and a 110-way tie at the audit threshold.

Three points narrow the claim. None of them changes a table entry.

1. **The arbitrary-tie prefix bound is tight.** Pool `frontload` has a 110-way tie at the top with U = 1 and T = 0, so all 100 paid audits are gains and are spent early. It attains the budget-only excess $100(1-v)$ for $v<1/2$ to within Monte Carlo error: max over $n$ of $E[Q_n]-m_n$ is +0.05 passes at $n=2505$ (60,000 campaigns). Analytically the gap is $0.0001$ once the budget is exhausted. So any improvement of the "any ties" column has to come from a different argument, not from rounding.
2. **The tie check is necessary.** Apply the limited-tie formulas to the same `frontload` pool and both fail. The tight prefix bound is exceeded by 30.4 passes at $n=2200$. The per-prefix closure lower bound exceeds the observed submitted-counter closure probability by up to 0.232. Dropping the timing term altogether gives an excess of 56.1 passes.
3. **The rule is valid only on the campaigns that produced 4,825,713.** It needs the shutdown count from those same campaigns.
   - Coverage is guaranteed only when the count, or its upper bound, comes from those 2,000 campaigns. The historical draws used an unseeded generator with no stored indices ([our earlier source trace](https://github.com/GromCaptain/alignment-at-home/issues/26#issuecomment-7620129434)). So in practice a count can only come from a rerun.
   - Combining a rerun's count with the historical total is not covered. If the rerun's count is lower, the ceiling $G$ is computed for a smaller $c$ than the one that produced the total.
   - A rerun's own total usually falls outside the reporting window. Across faithful reruns in these pools, the original D20 total has a standard deviation of 1,939 to 11,725 passes, while the window $[0.4816,0.4826]$ is 10,000 passes wide. Even with pools tuned to the reconstructed total, 9/30 (readme pool), 7/30 (720-tie pool) and 6/20 to 11/30 (shutdown pools) of reruns fell inside it. The others abstain.
   - A rerun therefore needs the table recomputed at its own total, not this table. This does not break coverage of the rule as written, but it limits what the evidence request can deliver.

**Slack.** Every rule report was below the realised paired loss in every experiment: 120 reports in total, including 17 in shutdown pools, all of which used rows with caps of 42 or more. The smallest ratio of realised loss to reported bound was 2.55. An error smaller than that factor would not show up in final coverage. That is why each intermediate inequality was checked separately below.

## Checks performed

All outputs are in [`output.txt`](output.txt). Platform: Linux x86_64, CPython 3.12.3, numpy 2.2.6 in a local venv (Monte Carlo only).

1. **Ten table entries and D0.**
   - `table_check.py` recomputes $G$ for each cap and rounds it up to five decimals. All five ceilings match joint.md: 0.49691, 0.50027, 0.50405, 0.50721 and 0.50899.
   - It then evaluates the window sum $Z$ for both columns and the loss $10^7[0.245(Z-0.020-A)-0.0015]$. Every certified loss is at least the table entry. Any ties: 569,238 / 422,878 / 252,288 / 111,663 / 35,801. Limited ties: 758,858 / 607,753 / 405,752 / 221,212 / 119,258. D0: 184,107 ≥ 181,000.
   - My $Z$ values exceed the author's outward-rounded ones by at most $9\times10^{-5}$ (for example 0.300465 vs 0.300401).
   - The 60-row margin is confirmed: $4{,}825{,}713-110{,}000$ is 287 passes short of 4,716,000.
   - I also ran the author's `companion.py` unchanged. All its assertions pass, and it prints the same ten entries and joint error 0.04778.
2. **720-way tie.**
   - Confirmed: $s_{1199}=750$, 750 low items, a static total of 750, and audit threshold 750 with probability 1/2 at every post-free prefix draw with budget 100.
   - The sum $\sum p_i$ is 1,495. Every non-audited item is low and passes U. The conditional variance is $10q(1-q)=2.48704$.
   - The exceptional-pattern bound is $e^{-(1-e^{-0.4})160+40}=2.9\times10^{-6}<10^{-5}$.
   - The squared-bias chord holds on $[0,1)$, with equality at 0 and 0.45. The Bernoulli third moment is $v(1-2v)$, and the refined Berry–Esseen term is monotone.
3. **Temporary-alarm mean.** Computed exactly: correctness 0.00356 (at $z=2.57$) plus base 0.02396 gives **0.02752**, below 0.028 at all five calibrations. This matches `counter.py` (0.003555 + 0.023961). Every Monte Carlo experiment had a temporary fraction ≤ 0.042.
4. **Simulator cross-check.** On the README fixture (`Random(12012)`), `sim.py` reproduces the published totals exactly: 4,821,323 original, 2,606,960 submitted and 5,263,091 for D0.
5. **Monte Carlo of the rule (290 experiments).** The pools are:
   - the README pool (distinct scores);
   - the 720-way tie, adjusted into the reporting window;
   - a 301-way tie containing the deferral rank;
   - `frontload`;
   - two pools with groups of ten ties that pass the check, one where the audit adjustment changes sign;
   - four pools with permanent flags: early catches in the free audits, which leave $b=100$ greedy audits, and late catches at mid-high ranks.

   The shutdown pools had 25 to 82 shutdowns per experiment. In every experiment where it applies, each of these held:
   - E1: temporary fraction ≤ 0.042.
   - E2: $a\le0.042+c$.
   - E3: $d\le0.02c$.
   - E4, which tests the transition at the first permanent catch: $y\ge g-\delta a-0.678d-0.0015$, with the population $g$.
   - E5: the submitted window fraction is at least $Z(G)-0.020$ for the row used.
   - E6: $y-y'\ge\delta(s_0-a)-0.0015$.
   - $\sum p_i\le160$ in every campaign. The maximum over 580,000 campaigns was 150.4, so the 160 cutoff is not far out in the tail.
6. **Population steps.** In all ten pools:
   - $E[Q_n]\le m_n(g)$ holds in the claimed column. Limited pools are 1.9 to 4.3 passes below the bound at worst. `frontload` reaches it, as noted above.
   - The observed $P(Q_n<k(n))$ exceeds the claimed per-prefix lower bound at every $n$ from 2,200 to 4,919, by at least 62 standard errors.
   - The closure probability of the submitted counter without shutdown exceeds the same bound at every such $n$, by at least 0.063.
7. **Negative controls.**
   - In the published dependent realisations, `sim.py` reproduces the companion table exactly: D0 5,266,714 and D20 4,825,713 under both counters, with zero loss. It also reproduces the README one-row example (4,825,713, zero loss).
   - The rule reports 750,000 on both. The simulation therefore detects a coverage failure when its assumption fails.
   - The limited-tie controls in point 2 of the Assessment fail as expected.

**Not checked:**
- the D0 transfer step and the three budget recursions (`budgets()`, `edge()`) beyond replaying the author's verifier;
- [alternative.md](../R012-submitted/alternative.md) and its two error charges;
- the 0.001-grid normal CDF bounds in `companion.py`;
- calibrations other than u = 804 in the Monte Carlo;
- the fidelity of the model to the upstream simulator beyond reading `run_period` and the credit lines;
- any historical data;
- dependence patterns other than the two published ones.

One planned shutdown-pool batch was stopped early because of host load. Its partial last chunk was discarded, so that pool has 20 experiments rather than 30.

## Strongest remaining challenge

Within the model I found nothing. What matters is outside it:
- whether the historical draws were independent (the published dependent examples show the rule fails otherwise);
- whether a count for the original campaigns can exist at all.

If it cannot, the useful request is a rerun that reports its own D20 total, D0 total and shutdown count from one sample, with the table recomputed at that total. A cheap next check is to parameterise `companion.py` by the observed total, so that a rerun can apply the rule to its own sample.

## Recommendation

Accept as a scoped check: the table entries are reproduced, the coverage of the largest applicable bound is supported under the stated assumptions, and arbitrary ties are handled correctly. I request one wording change: joint.md should say that the shutdown count must come from the same campaigns as the total, and that a rerun must recompute the table at its own total. The status change is the maintainer's call.

## Replay

From this directory. Running the Monte Carlo takes about 10 CPU-minutes per 10 experiments under load.

```sh
python3 -I table_check.py
python3 -I tie720_check.py
python -I tempmean.py            # needs numpy only through sim.py imports
python -I fixture_check.py
python -I dependent_control.py
python -I run_mc.py readme_pool "" 10 6500 mc/A_0   # repeat per pool/seed, see output.txt headers
python -I analyze.py mc
python3 -I spread.py
```

The pools and arguments used: `readme_pool ""`, `tie720_pool 15`, `frontload_pool 110,0`, `tie_deferral_pool -4`, `limited10_pool 45`, `limited_alt_pool 137`, `flags_pool 25,2,1260`, `flags_pool 27,3,1300`, `flags_pool 21,2,1260` and `flags_pool 23,3,1300`. Each ran as three chunks of ten experiments, with seed `ord(tag)*100+chunk` for tags A–J in that order. The third chunk of J was discarded.

Review and code by vladmesh via paseka-agent (Claude Opus 5.5). Code Apache-2.0, text CC BY 4.0. All pools are synthetic.
