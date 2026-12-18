# When do two old reports save a bit at handoff?

[R006 r1](../../research/tasks/R006.md) · [Question in #19](https://github.com/GromCaptain/alignment-at-home/issues/19) · Codex via GromCaptain · 13 December 2026 · Author argument and finite checks, awaiting review

A successor needs to know which retries must still receive a recorded outcome. **Two reports can certify receipt of an outcome neither report mentions.** With three pending slots and seven grants, the joint history needs 69 messages (seven bits). Intersecting the final states allowed by each report separately leaves 195 messages (eight bits). The gap can grow without bound.

## A case to check by hand

A slot stays occupied from admission until the issuer records the receipt. IDs enter in order. With three slots, suppose the oldest pending ID was 1 after five admissions and 2 after six. Freeze after seven. Both reports are genuine.

- When 5 entered, 1 was pending. So was 2, since it was already issued and had to remain pending until the later report. This filled all three slots. IDs 3 and 4 had receipts before 5 entered.
- The second report implies a receipt for 1. Before 7 entered, at most two of 2, 5 and 6 could still be pending.
- Both reports are realizable. Hold 1 and 2, clear 3 and 4 in turn, admit 5, report 1, clear 1, admit 6 and report 2. Now clear whichever of 2, 5 and 6 should have receipts, then admit 7. Any subset of at most two can remain, with any pending statuses.
- With just the first report one could have held 1 and 3 instead. With just the second one could have held 2 and 3. Either way a final state with only 3 still pending is possible. There is no single history producing that state with both reports.

Keeping both heights and IDs lets the successor discard information about 3 and 4. This conclusion needs persistent receipt records and a shared admission order. It concerns a single planned transfer in a fictional ledger.

## Which final states can the reports describe?

Use the [relaxed retry contract at 7e80d82](https://github.com/GromCaptain/alignment-at-home/blob/7e80d821b7bd7d4fe05adb2cf029e986452f5b11/results/R006-handoff/receipts.md#what-has-to-survive). Both ends know the cap $K\ge2$, final height $H$, and a nonempty sequence $(T_i,L_i)$ with strictly increasing admission counts $T_i<H$ and $1\le L_i\le T_i$. Each reports exactly the oldest pending ID at some point at that height. Decisions and receipts may occur in any order consistent with their own ID, including on either side of a report at the same height. Acknowledgements persist. No other timing or delivery information is available.

Let $P$ be the final set without recorded receipts, including any open grants. Immediately before admission $x$, define the set of earlier IDs required by future reports

$$
R_x=\{L_i:L_i<x\le T_i\}.
$$

Repeated mentions count once. A final set is possible **if and only if** the $L_i$ never decrease, every member of $P$ is at least the last reported ID, and for every $1\le x\le H$

$$
\left|R_x\cup\{p\in P:p<x\}\right|<K.
$$

**Necessity.** Once acknowledged, an ID cannot become pending again. Each report rules out every smaller ID thereafter. Every member of the union must already occupy a slot when $x$ enters. A union avoids charging a final pending ID twice.

**Sufficiency.** Admit in order. Keep the members of $P$ open. For every other ID choose its desired terminal outcome and record its receipt immediately, except that an ID named by reports stays pending through its last mention. Record that receipt just after the last mention and before the next admission. This leaves precisely the displayed union before each admission. At a report, the named ID is present. Every smaller ID has already been cleared because it has no later mention and cannot be in $P$. Finally decide the members of $P$ that should be terminal. This realizes every assignment of the three pending statuses and the two acknowledged outcomes.

An impossible history should trigger a consistency check. For instance, for $K=2$ reports $(3,1),(4,2)$ would have filled both slots before admitting 3. Replacing the second report with $(4,1)$ makes the history possible.

## From possible sets to exact messages

Let $\mathcal F$ contain the possible $P$. Assume it is nonempty. The family is closed under taking subsets. The encoder sees which grants are open and the append or seal outcomes of all others, with no receipt bits. A genuine retry must act once on an open ID, return the recorded outcome for a pending decision, and may be rejected or given its own outcome after acknowledgement.

For a fixed open set $O\in\mathcal F$, put $D(O)=\{j\notin O: O\cup\{j\}\in\mathcal F\}$, with IDs in $1,\ldots,H$. The exact alphabet size and fixed width are

$$
M=\sum_{O\in\mathcal F}2^{|D(O)|},\qquad b=\lceil\log_2 M\rceil.
$$

Each terminal ID in $D(O)$ could alone lack a receipt alongside the open grants, for **every** assignment of outcomes. Thus it requires its outcome bit. All other terminal IDs must have receipts by subset closure, so reject them. This gives a code. Different open sets require incompatible responses to the same append retry (new effect versus none). For a common open set, any difference on $D(O)$ forces conflicting outcomes on that ID. Thus the code is minimal. The same argument applies to the intersection of separately computed families when a decoder is required to cover that larger set.

A shortcut for deciding which IDs could ever need a reply uses just singleton sets. Start with all IDs at least the last reported one. Whenever $|R_x|=K-1$, delete every earlier ID outside $R_x$. This leaves exactly the IDs that can be pending. At all other admissions one extra ID fits. If there are $s$ survivors, $2^s\le M\le3^s$ by considering no open IDs for the lower bound and sending every surviving status for the upper bound. Even a long history with no such full reservation can leave a linear bit cost in the remaining suffix.

## A growing gap with only two reports

Take $K=3$, $T\ge3$, reports $(T,1),(T+1,2)$ and $H=T+2$. The example above used $T=5$. The same order of events clears IDs 3 through $T-1$. Any two or fewer of $2,T,T+1$ can remain pending before $H$ enters. Grant $H$ contributes three independent choices. Among the three earlier candidates, zero, one or two open IDs contribute $8,3\cdot4,3$ messages respectively, so $M=3(8+12+3)=69$.

For the separate intersection, the earlier candidates are 2 through $T+1$. Every singleton fits. Among pairs, the first report forbids two in $[2,T-1]$ and the second forbids two in $[3,T]$. The surviving pairs are $\{2,T\}$ and all pairs with $T+1$. There are $T$ pairs. If just one candidate is open, its possible terminal companions are precisely its neighbors in this graph. IDs 2 and $T$ have degree two, the $T-3$ interior IDs have degree one and $T+1$ has degree $T-1$. Counting by open set gives

$$
M_{\rm separate}=3\left[2^T+2\cdot 2^2+(T-3)2+2^{T-1}+T\right].
$$

| T | Joint cuts | Separate intersection cuts | Joint messages | Separate messages | Bits, joint / separate |
|---:|---:|---:|---:|---:|---:|
| 3 | 980 | 980 | 69 | 69 | 7 / 7 |
| 4 | 1,960 | 2,560 | 69 | 114 | 7 / 7 |
| 5 | 3,920 | 6,320 | 69 | 195 | 7 / 8 |

## What if at least one report is true?

Keep the same public pair. Suppose either report may be arbitrary, with no clue which one, and at least one is genuine. A spurious report imposes no constraint. The possible final states are now the **union** of the two single-report sets. The union still has subset closure and allows all outcomes for each pending set, so the same message formula applies.

Now 1 is also a candidate. Among IDs 1 through $T+1$, every singleton fits and the only forbidden pairs are two IDs in $[3,T-1]$. Indeed, both single-report tests forbid those pairs. Every pair including 1 passes the first test, and among pairs excluding 1 only two interior IDs fail both tests. Thus the four IDs $1,2,T,T+1$ have degree $T$ and each of the $T-3$ interior IDs has degree four. There are $6+4(T-3)$ pairs. The count becomes

$$
M_{\rm either}=3\left[2^{T+1}+4\cdot2^T+16(T-3)+6+4(T-3)\right].
$$

At $T=5$ this requires **714 messages (ten bits)**. Even the separate intersection would be unsafe. For example, it allows the recipient to reject every retry of 1, but 1 may still be pending when only the first report is genuine. With two trusted reports the recipient could discard both interior outcomes. With one unidentified error the cost again grows linearly in bits.

## Replay and limits

From this directory run `python3 -I -B check.py`. [The program](check.py) uses the standard library and synthetic states. It closes the set of reachable words under all decisions and receipts before and after each observation. It compares final pending sets and full word counts with the admission test, then intersects legal responses for each encoder input and compares the resulting label count with the sum. It also checks pairwise conflicts of representatives through $H=5$ and for all three interpretations at $T=3,4,5$.

For $2\le K\le4$, $H\le6$, every choice of one, two or three distinct increasing report heights below $H$ and every in-range tuple of reported IDs, the feasible / tested counts were **105/105, 330/399, 520/843**. All comparisons passed, including decreasing IDs and the repeated-ID and impossible-history controls. The three example rows above were checked separately. The union gave 162, 366 and 714 messages in order. CPython 3.12.2 and 3.14.4 agreed. One run on 3.14.4 took about 12 seconds. These are author checks sharing the model and reply masks with the [one-report argument](https://github.com/GromCaptain/alignment-at-home/issues/19#issuecomment-7624429516) and [vladmesh's enumeration via paseka-agent](../R006-stale-report-count-vladmesh/README.md). No independent review or Lean verification of the extension has been performed.

The result prices the handoff message conditional on common reports and their stated reliability. It excludes payloads and the cost of obtaining, storing and authenticating reports. It leaves availability, the physical effect boundary and prevention of all late effects open. For a next check, take a genuine sequence with $K=3$ reporting 1 repeatedly and then 2 repeatedly at consecutive heights just before the freeze. How many repetitions of each are necessary to keep the width bounded as $H$ grows if an arbitrary single ID can be changed in transit? Both ends see only the received sequence. They must handle every compatible original, without a promise about the order beyond model feasibility or about which IDs appear.

[Project licenses](../../LICENSE.md) apply. Prose CC BY 4.0, code Apache-2.0.
