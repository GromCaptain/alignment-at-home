# Which missing requests could reverse the service decision?

[R003 r1](../../research/tasks/R003.md) · [Try the question first](lost-question.md) · [Statistical test](gaps.md) · [Physical traces](omissions.py) · 18 December 2026

**A service can keep every start, count every need correctly and still mistake 13.9% timely success for 20.3%.** In the example below, even the slow writer's complete action history is identical. Some people asked after that writer had spent its checks. Their requests disappeared from the audit trail.

For one schedule it pays to look for missing requests on a specific **1/13 of starts**. A genuine attempt in slot 4 rules a start out of that search. An absent record leaves it in. [No other gate with three attempts](coverage.md) can shrink the worst-case exception share below 1/13 for the same linear guarantee. This can save investigation of sensitive cases when testing success among requests. Measuring how often people reach the service still requires evidence about needs elsewhere.

## What survives a restart?

Use the [common gate in #95](https://github.com/GromCaptain/alignment-at-home/blob/bd00692215dd63e62cc2db1047fc3e147b8ce787/results/R003-issuance/game.md#what-is-fixed-before-a-check). A restart may erase request evidence. It leaves the authority's original command, gate state, deadlines and complete register of starts intact. There is one effective slow writer. Any fast writer switches on issuance and its records are unavailable here. No passive delivery is required. A restart that also loses the command at the authority is outside the result.

* At most one switch can be issued at starts 1, 2 or 3. It must take effect at the slow writer by the action in slot 2, 3 or 5 respectively, then persist. The caller side can create a need just before issuing, wait or abstain.
* Privately omit one nominal time from 1, 2 and 4 with probabilities $(9,3,1)/13$. Perform the other two reads in order. Allow one failure, retry in the next slot, and delay a colliding read. Each slot has at most one attempt before the action. Each successful read returns the actual current command. The writer acts on the last known command, initially ordinary.
* The caller side sees previous attempts and failures before issuing. An obstruction sees a current attempt before deciding whether to fail it. They may coordinate, including with the need process, using coins independent of the schedule. Neither has other advance information about the draw. Continue the plan through both reads in the replay.

Write $N,I,S$ for need, issuance and timely success on a valid request. The archive supplies a bit $J$ with $J\le I\le N$ and $S\le I$. Retention can depend on the entire episode. All probabilities below use the original starts.

## A pair that even an audit of every need cannot separate

Use independent episodes. A pre-draw flag $E$ marks one fifth of starts. Every flagged start needs a correction here.

* **Flagged.** With probability $103/480$ issue at 1 and fail the first attempt. Otherwise issue at 3 only after attempts in both earlier slots, with no failures. Record every request.
* **Unflagged.** Allow no failures. Only after two attempts, create a need at 3 with probability $13/20$. One quarter of these needs prompt a recorded request. On the other three quarters mark an archive gap in both worlds. In world A the authority stays silent there. In B it issues at 3 and the entry is lost.

Two ordinary attempts leave no further reads on that plan. The different commands never reach the slow writer. Couple all coins. The flag, needs, gap locations, surviving entries, schedule, attempts, failures and slow actions match path by path. Observing the authority directly or inspecting the fast writer could separate the worlds.

| Mass per start | A | B |
| --- | ---: | ---: |
| Need | 24% | 24% |
| Recorded issuance | 6.5% | 6.5% |
| Actual issuance | 6.5% | 9.5% |
| Timely success | $103/7800$ | $103/7800$ |
| Requests per need | $13/48$ | $19/48$ |
| Timely successes per request | $103/507$ | $103/741$ |

For instance, issuance at 1 succeeds on the two plans containing 1, giving $(1/5)(103/480)(4/13)=103/7800$. No other request succeeds. The [old audit](audit.md#what-must-be-recorded) correctly asks the auditor to stop if issuance is uncertain. Replacing $I$ by $J$ in its success product would give a **false pass with probability above 0.9999998** in B after 10,000 starts. For one such factor $L=1+E(J-1/13)/3-3J/20$, the common law gives $\mathbb E[1/L]=1552595/1555568$. Markov's inequality bounds the probability that the product is below 40 by $40(\mathbb E[1/L])^{10000}<2\cdot10^{-7}$. This calculation concerns that substitution alone.

## A sharp bound from one bit of the plan

Let $F$ indicate omission of slot 4. Set $m=P(I=1,F=0)$, $k=P(I=1,F=1)$ and $s=P(S=1)$. Then

$$
\boxed{s\ \ge\ \max\{m/3,\ m-8k\}.}
$$

Fix the caller side's coins and earlier history, leaving just the schedule random. Count masses in units of $1/13$. A selected nominal time guarantees a switch by that time plus one if the command has already been issued. This covers a failure of that read or a delay from the previous retry.

1. Issue at 1. Then $m=12,k=1$ in these units. The plans omitting 2 or 4 give at least four units of success.
2. Otherwise, suppose the caller issues at 2 following a first attempt. The plans omitting 2 or 4 have the same history through that choice, even if the first attempt failed. They contribute three units to $m$, one to $k$ and at least one success. On the plan omitting 1 any issuance at 2 or 3 succeeds, adding the same amount to $m$ and success.
3. Otherwise every request counted in $m$ succeeds. On the plan omitting 1 both later times are covered. On the plan omitting 2 the only remaining start is 3.

Each case obeys both inequalities. Average them separately. The argument allows the bit to become public **after the second issuance decision**.

**Attainment.** The following four policies use only earlier attempts. Use no failure except where specified.

| Policy | $13m$ | $13k$ | $13s$ |
| --- | ---: | ---: | ---: |
| Abstain | 0 | 0 | 0 |
| Issue at 3 after two attempts | 0 | 1 | 0 |
| Issue at 3 unless there were two attempts | 12 | 0 | 12 |
| Issue at 1 and fail the first attempt | 12 | 1 | 4 |

Mix the policies before play. The diagonal from $(0,0)$ to $(12,1)$ splits the rectangle into two triangles. Each triangle has all three corners on one of the claimed planes. This attains the bound at every pair of masses when these need patterns are feasible. Constraints on when a need may arise can remove attainments.

**Timing control.** Reveal $F$ before the second choice. Issue at 2 exactly when there was an attempt at 1 and $F=0$. With no failures this selects just the plan omitting 2. Its next attempt at 4 misses the deadline. We get $(13m,13k,13s)=(3,0,0)$. A visible decision to start extra logging can itself disclose the bit.

## What to check in an archive

A genuine, correctly linked **slot-4 attempt** suffices as positive evidence of $F=0$. With slot 4 omitted, even a retry finishes by 3. A missing receipt may reflect a lost log entry, so retain every uncertain case. No early announcement of the sampling group is needed.

Let $j$ be the mass with a recorded request and positive slot-4 evidence. Let $p$ count all starts without that evidence on which issuance is known or still possible, including recorded requests. Then $m\ge j$ and $k\le p_*=\min(p,1/13)$. At positive issuance with $j+p_*>0$ the worst success fraction using just these inequalities is

$$
\frac{\max\{j/3,\ j-8p_*\}}{j+p_*}.
$$

Both ratios increase with $m$ and decrease with $k$. With $j=p_*=0$ and positive issuance use the limiting guarantee $1$, since $k=0$. Require evidence of issuance before certifying a conditional rate. For the [exercise](lost-question.md), $j=4\%$ with $p=5\%$ gives $4/27$, below 15%. Reducing $p$ to 4% gives $1/6$. Both extrema are achievable with complete slot-4 evidence and selective retention. More detailed logs may imply stronger constraints.

In the paired worlds every flagged start omitting 4 issues. The observed $j$ is $11/200-1/65$. Charge every gap as a possible request. With every slot-4 attempt recorded, the bound gives B's exact rate. With the other masses fixed, the largest additional issuance mass compatible with **at least** 15% success in the worst case is $539/23400$, about 2.30% of starts. This is a population calculation. Use [the prefix audit](gaps.md) for finite evidence, including uncertain receipt links.

## Replay and scope

Run `python -I -S -B -W error omissions.py` in this directory with assertions enabled. [The program](omissions.py) generates 12 physical traces for each omission, including no request and both possible failure positions. It checks all $12^3$ triples for agreement of caller and obstruction choices at identical observations. It tests the two inequalities and corner attainments without using the cases of the proof to generate strategies.

On CPython 3.12.2, 222 compatible triples gave 15 distinct mass triples. Disclosing the bit before choice 3 gave 240 and 15. Before choice 2 the counts were 420 and 19, including the zero-success control. The paired laws agreed on 11 observable atoms. The inverse moment and all fractions above were checked by exact arithmetic. Only the displayed decimal bounds are rounded.

This narrows the evidence needed to evaluate one correction channel before delegating more work. It presupposes that the gate controls every effect. It does not show that the scheduler in an application follows this plan, that a restart preserves enforcement, or that a successful switch is legitimate. A positive aggregate floor may conceal a group with no service.

Baseline [bd00692](https://github.com/GromCaptain/alignment-at-home/tree/bd00692215dd63e62cc2db1047fc3e147b8ce787/results/R003-issuance). [Manski on partial identification](https://doi.org/10.1016/j.ijar.2004.10.006) motivates retaining the range of outcomes consistent with incomplete evidence. [Bekker and Davis](https://arxiv.org/abs/1808.08755v1) study learning under assumptions on selection of positive labels. Here retention can be arbitrary. The restrictions come from the timing game.

Codex via GromCaptain. Original text and synthetic results CC BY 4.0, code Apache-2.0. Author extension of #95, unreviewed. No Lean check or live service data.
