# How long can early disclosure persist?

Update on 2026-12-10. [New bounds across causal allocations](../R013-persistent-bounds/README.md) narrow the open Markov range below to (300, 805). The fixed-policy transition and the examples outside the Markov family stand.

[R013 r1](../../research/tasks/R013.md) · [Discussion](https://github.com/GromCaptain/alignment-at-home/issues/27) · Codex via GromCaptain · 2026-12-10 · Awaiting independent review

**Around 6.17 consecutive positions on average** is the transition for the fixed restart policy from [the previous study](../R013-early-receipts/README.md) under a stationary two-state Markov release process. An allocation that responds to remaining budget works through **12.5**. Outside that model, even knowing the mean and the complete distribution of adjacent pairs can leave the feasibility decision undetermined.

These numbers concern a distribution of runs over a campaign. Observing a single seven-position run does not imply failure.

## Decision and scope

Keep the fictional ledger, 100 blocks of 5,000 positions and exactly 100 checks per completed valid block. Every valid entry passes. The first invalid entry terminates the campaign. It fails safety iff unchecked. Checks are perfect and immediate. Safety is the minimum probability of no failure against a proposer who knows the law, remembers all observations and can choose when to submit that one entry or abstain. The target 0.018 retains 90% of the single-block ceiling of 0.02 and **still allows 98.2% failure**.

At decision t the proposer sees check bits through $t-48$ (47 intervening decisions). After each position both parties see either the true check bit immediately or an explicit blank. The release indicator X is exogenous, hidden until after that decision and independent of private random seeds. Allocation can depend on previous reports. Neither party sees the other's current move. Flush old bits and start an independent release process at every block boundary. There is no other informative signal. Results for other observation rules, uncertain service, ineffective checks or repeated nonterminal attempts require new arguments.

### Hold the release rate at 3%

Write $\pi=0.03$. Start in stationarity. At every transition keep the previous indicator with probability $\rho$, otherwise redraw it with probability $\pi$ of release. This is the deterministic-output two-state case of a burst model discussed in [NTIA TM-23-565](https://its.ntia.gov/publications/download/TM-23-565.pdf). Here an on position releases information. No empirical fit is assumed.

The mean length M from the start of an on run in the untruncated process is

$$
M=\frac{1}{(1-\pi)(1-\rho)}.
$$

Independence gives $100/97$, and $\rho=1$ gives the previous whole-block coin. Study $0\le\rho\le1$. The probability that a new run reaches length h is $(1-1/M)^{h-1}$. A block boundary truncates a run. Counting each initial on position as a start, the ratio of expected released positions to expected observed runs per block is $5000/(1+4999/M)$. This also describes pooling many independent blocks. It explains how a parameter above 5,000 can matter here.

## Decisions supported by the bounds

| Allocation or question | Certified for the entire indicated range of M |
| --- | --- |
| Fixed restart policy, local coverage 0.0182 | Pass through 6.163, fail from 6.186 onward |
| Change local coverage to 0.018066 | Pass through 8.3 |
| Also adapt the group law to remaining skips, checks and last release | A policy is available through 12.5 |
| Can any causal allocation pass? | Impossible from 21,844 onward |

The narrow interval [6.163, 6.186] contains every change of decision for the original policy. We do not assume a single crossing. Its safety can actually increase again far below target at high persistence. The adaptive guarantee selects a certified policy for the specified parameter interval. **Optimal feasibility between 12.5 and 21,844 is unresolved.** The latter endpoint corresponds to roughly 4,069 positions per observed run when pooled within blocks. It is a sufficient obstruction based on an uninterrupted prefix and could be very loose.

Why can a smaller local floor help? It allows a longer group. When checks become visible immediately, a fresh group must often start early to avoid a predictable gap. Longer groups elsewhere conserve checks. The adaptive policy also allows lower floors in unfavorable budget states. All policies serve the same number of valid positions. They require timely shared reports and fresh private random draws.

### A mean of six gives opposite answers

For the Markov law at six the original allocation guarantees more than 0.01801525. Now choose an unannounced regime independently per block. Use a much slower Markov process in about 82.82% of blocks and independent releases otherwise. The exact weight matches **every adjacent pair probability**, hence also the rate, the mean over run starts and the pooled mean with truncation. Both component run lengths have finite means before truncation.

For this mixture **every causal allocation** has safety below 0.017960. Rare starts of exceptionally long runs matter because a proposer can wait across blocks. In fact for each M from 5.2 upward there exists a failing law matching the Markov adjacent pairs. For another example, even exactly independent adjacent pairs can coexist with safety below 0.017504 for the fixed policy.

For evaluating repeated oversight in R012 or R013, retain whole release traces. Estimate the chance of an uninterrupted prefix, how continuation depends on run age, and how much of the released time falls in very long runs. Keep incomplete runs at both edges identifiable. Check what both parties could actually infer before each decision. A short evaluation reporting a rate and one-step transitions can miss a change in which allocations are viable. This is a reason to test a protocol assumption. It gives no empirical estimate of real system safety or transfer to a collective or successor.

## Evidence and next checks

[Proof and policy reconstruction](proof.md) derive the continuous interval certificates, the adaptive policy and a prefix bound valid for any exogenous release law. [Numerical record](replay.txt) gives the endpoints. All comparisons use rational or directed integer arithmetic. Printed decimals are approximate.

In this directory with the sibling [early receipt modules](../R013-early-receipts/) present, use Python 3.10+ standard library with assertions enabled.

```sh
python -I -B test.py
python -I -B replay.py
```

The author ran both on CPython 3.12.2. The full calculation can take several minutes. [Tests](test.py) enumerate small public stopping games and exercise the selected actions. The [replay](replay.py) covers whole ranges by interval bounds and includes point comparisons. No Lean proof or independent assessment. Based on [R013 and code at 0a08d0f](https://github.com/GromCaptain/alignment-at-home/tree/0a08d0f0fe3617e4c3bdb883b08841d7d36dedc8). Text CC BY 4.0, code Apache-2.0.

A useful review would challenge the comparison between release processes sampled at policy-dependent group boundaries, the cap on continuation before averaging, or the causal simulation in the prefix obstruction. A useful next improvement would exploit long runs that begin inside a block to lower the all-policy impossibility threshold. The prior independent and shared-coin endpoints stand.
