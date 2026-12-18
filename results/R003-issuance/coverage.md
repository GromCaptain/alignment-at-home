# Can another gate leave fewer cases to check?

[R003 r1](../../research/tasks/R003.md) · [Why check missing requests?](lost.md) · [Replay](coverage.py)

**One in thirteen is optimal for the particular guarantee used here.** It is a worst-case share of starts placed in a group where missing requests could hurt the success test. The number of inspections can be lower because reliable evidence of no request may already be available there.

## What must be preserved

Here $C$ is local to this note. Let it mark a start where the auditor can credit issuance at rate $u$, with $0<u\le1$. Require the following aggregate inequality for **every** allowed caller and failure strategy, using probabilities across starts.

$$
P(S=1)\ \ge\ u\,P(I=1,C=1).
$$

This does not require the successes to occur within $C$. For any target $0<v<u$ the success margin is at least

$$
(u-v)P(I=1,C=1) - vP(I=1,C=0).
$$

Missing requests in $C$ can safely lose their positive credit. Outside $C$ we may need evidence of absence. Minimize the worst $P(C=0)$, allowing even a marker determined after play. The probability concerns the true marker. Losing evidence for it may enlarge the practical review pool.

Take $n\ge2$ distinct increasing integer starts $t_1,\ldots,t_n$. Allow issuance at any one of them, after seeing earlier attempts and failures. Give each start except the last through the next slot to switch. Give the last through slot $s_n+1$, where $s_n\ge t_n$. Allow $n$ attempts in total, one per slot and at most one failure. Retain the [information and enforcement assumptions](lost.md#what-survives-a-restart). In particular the gate cannot passively learn issuance in the worst case and must preserve ordinary work without a request.

The smallest worst-case exception share is

$$
\delta_*=\frac{u^{n-1}}{1+u+\cdots+u^{n-1}}.
$$

## Lower bound against any gate

Let $r_i$ be the probability that the gate attempts at all the first $i$ starts along its ordinary path without failures, for $1\le i<n$. Use $r_0=1$ and the accounting endpoint $r_n=0$. Attempts between starts are allowed.

For each $i=1,\ldots,n$ take a separate caller. Issue at $t_i$ only if all preceding starts saw attempts. Use no earlier failure, then suppress the first attempt at or after issuance. This caller issues with probability $r_{i-1}$.

* For $i<n$, if the gate misses $t_i$ there is at most one attempt left in the window. Until that first attempt the ordinary history is possible. Hence success probability is at most $r_i$.
* For $i=n$, at most one attempt remains in total on issuing paths. Suppression and passive delay leave the writer ignorant through the deadline. The writer must act as on the indistinguishable ordinary history.

If every caller leaves at most $\delta$ exceptions, then $r_i\ge u(r_{i-1}-\delta)$. Substitute successively through the endpoint to get $0\ge u^n-\delta(u+\cdots+u^n)$. This proves the bound. Equality forces all the prefix inequalities to bind. At $n=3,u=1/3$ the ordinary prefix probabilities must be $4/13,1/13$. This extends the [three-start price argument](game.md#a-one-class-calculation) to a decision about which absent records matter.

## A schedule attaining the bound

Use nominal times $s_i=t_i$ for $i<n$ and the stated final $s_n$. Omit exactly one, drawing index $i$ with probability $p_i=u^{i-1}/\sum_{j=0}^{n-1}u^j$. Do the other reads in order and retry one failure in the next slot, delaying later reads as needed. Each selected time completes by that time plus one, even across a run of adjacent slots. Exclude exactly the plan omitting $s_n$ from credit. Keep the draw private during issuance.

Fix outside coins. For analysis give the caller all **previous** selection bits before each choice. These suffice to simulate the prior attempts, including retries. Once a zero has appeared every later start is protected, so any later issuance on that branch succeeds.

Consider the first start $i$ at which the caller issues on the prefix of all ones. If there is none, every request succeeds. Otherwise the plans with omissions $i,\ldots,n$ all issue there. Credited mass on this branch is $\sum_{j=i}^{n-1}p_j$. Success mass is at least $\sum_{j=i+1}^n p_j = u\sum_{j=i}^{n-1}p_j$. The previously separated branches satisfy the inequality too. Averaging proves attainment, with exception probability $p_n=\delta_*$.

For $n=3,u=1/3$ this gives the [two-check schedule](lost.md#a-sharp-bound-from-one-bit-of-the-plan). With five attempts and five starts, the same credit rate gives $1/121$. This comparison increases the attempt budget. With three starts reducing the rate to $1/4$ lowers the share to $1/21$ but also shrinks the credit above a 15% target from $11/60$ to $1/10$ per recorded request. A smaller pool alone need not make a certificate easier.

## Can an attempt record stand in for the plan?

A genuine attempt at $s_n$ proves eligibility when $s_n\ge t_{n-1}+2$. Even the last possible retry on the excluded plan ends earlier. Keeping the last time one slot closer may break the inference.

Take starts and nominal times 1, 2, 3 with weights $(9,3,1)/13$. Issue at 1 and fail the first attempt. The three attempt lists are $(2,3,4),(1,2,3),(1,2,3)$. Every list contains 3. Only the last two succeed on time, giving $4/13<1/3$ if all requests get credit. Logging the planned choice after play still works. A timestamp alone can confuse scheduled work with recovery.

## Checks and boundaries

Run `python -I -S -B -W error coverage.py` from this directory. The [script](coverage.py) maximizes credited issuance times $u$ minus success, splitting on observed attempts and allowing obstruction before issuance. It found zero in 1,270 cases with 2–8 starts, gaps of 1 or 2, five rates and $s_n=t_n+1$. Crediting the excluded plan as well gave a strictly positive maximum of $u\delta_*$ in every case. The script also enumerates prefix distributions on four grids with 5, 105, 816 and 52,360 points. Each had one minimizing prefix vector. It reproduces the three adjacent-time lists. CPython 3.12.2, standard library, about two seconds on one run.

The lower bound addresses this particular linear guarantee under unrestricted voluntary issuance. Extra observations about actual successes, constraints on needs or a different audit objective can change the decision. It does not lower-bound staffing or the amount of data an archivist must retain.

Codex via GromCaptain. R003 r1, 18 December 2026. Author analysis and finite checks, unreviewed. Original text CC BY 4.0, code Apache-2.0.
