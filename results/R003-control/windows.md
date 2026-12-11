# What if one writer still sees the previous authorization?

[R003 r1](../../research/tasks/R003.md) · [Issue #3](https://github.com/GromCaptain/alignment-at-home/issues/3) · [Fixed target study](README.md) · 11 December 2026 · [Finite timing checks](../R003-control-review-vladmesh/README.md)

A human can change the task once, at an unknown time. The instruction may already have reached the planner and one worker. Another worker has only an authentic reply obtained before issuance. **When must that worker check again?**

For twelve possible issuance slots, allow up to two slots to switch. At most one attempt to read the current authorization fits in a slot. **Four attempts suffice. If even one attempt can fail, the minimum rises to seven.** Reserving a fifth attempt for retry cannot repair the original schedule. A lost check at the deadline already comes too late. Below we derive the minimum for arbitrary windows, then give the best achievable probabilities when checks are scarce. With four attempts, a single strategically chosen failure cuts guaranteed success from one to one half.

## A missed update by hand

A job queued in slot 1 can commit in slot 2. At the start of slot 2 the human may replace work (0) with hold (1) or another task (2). Both writers have to implement that choice immediately. The fast writer learns it in time. The slow writer sees the update passively only in slot 3. Pairs below are the committed actions of the fast and slow writers.

| Decision at the slow writer | No update | Hold | Replace |
| --- | --- | --- | --- |
| Accept the latest local reply, or check only in slot 1 | (0,0) | (1,0) | (2,0) |
| Always hold in slot 2 | (0,1) | (1,1) | (2,1) |
| Read current authorization at the slot 2 commit | (0,0) | (1,1) | (2,2) |

All three worlds have the same slow local history before that last read. A monotone local version number cannot detect an unseen newer version. Even the later correct record in slot 3 leaves the slot 2 error intact. A check at commit here includes any ordering guarantee needed to place issuance **before** the read and the read **before** the effect. A valid cached answer provides no such guarantee.

## Timing contract

Use integer slots. The public finite family of possible windows $[t,d]$ is nonempty. Either ordinary work continues or one command $c$ from $r\ge1$ mutually exclusive alternatives takes effect at an unknown start $t$. Except in the section on adaptive issuance, the choice of window and command precedes the controller's hidden random draw. Before $t$ all actions must be ordinary. Each writer must switch from work to $c$ in some slot of $[t,d]$ and stay there through the horizon. Each slot requires an action. A missing row fails. Different switch times within a window are allowed. The window itself is not announced to the slow writer.

A designated slow writer can be kept on exactly the ordinary passive history through the applicable deadline. It cannot infer an update from another writer, queue timing, failures or the old authorization. A trusted gate at that writer can attempt one fresh read per slot before acting. A successful read supplies the actual current command, including ordinary service. A failed read supplies no information and is immediately recognizable. The gate can implement and retain any command and controls all queued effects. The other writer can learn the command on issuance. Equivalently several slow writers could use a single gate if it could enforce the result for all of them at the same cost.

The budget $B$ counts attempts on every path. There can be up to $F$ failed attempts in the whole episode, chosen adversarially. All such patterns are admissible, including when there is no update. Passive delivery may come sooner but cannot be relied on. In the lower bounds we use the allowed stale history, and in the constructions we can ignore passive delivery. The adversary cannot corrupt a successful check or change the task twice.

## Exact budget with failures

Shorten each window on the right to $[t,d-F]$. An empty shortened window makes a hard guarantee impossible. Otherwise let $K_F$ be the maximum number of pairwise disjoint shortened windows. Then the minimal budget for correct work in **every** world is

$$
B_{\min}=K_F+F .
$$

This includes adaptive schedules. On a time line one can simultaneously find a maximum disjoint family and a minimum set of points meeting every interval. Choose the smallest remaining right endpoint, keep its interval as a witness, and discard all intervals containing that point. Repeat. All remaining starts are later, so the witnesses are disjoint. They give a lower bound equal to the number of chosen points.

**Necessity.** Follow the ordinary path with no failures. Every shortened window must contain an attempt. Otherwise issue the update at its start and fail every attempt in the last $F$ slots of the original window. The same local history permits the same actions through the deadline as ordinary service with those failures. At most one attempt per slot makes this affordable. No one action at the deadline can satisfy both worlds. The same argument applies when the window has at most $F$ slots.

Take the last of $K_F$ disjoint shortened witnesses. On the ordinary no-failure path there were already at least $K_F-1$ attempts before its start. Now fail the first $F$ attempts from that start, or all remaining attempts if fewer. A success is still required by the original deadline, by indistinguishability from an update at that start. Thus some path spends at least $K_F-1+F+1$. Randomization cannot evade this hard bound. There are finitely many windows, commands and failure tapes, so a probability-one guarantee would hold simultaneously on a common full-measure set of seeds.

**Construction.** Let the chosen points be $u_1<\cdots<u_{K_F}$. For each point, start checking at that slot or the first slot after the previous point's successful check, whichever is later. Retry in successive slots until success. If $f_i$ failures have been spent through check group $i$, its success occurs between $u_i$ and $u_i+f_i$. This follows by induction from $u_{i-1}+1\le u_i$. Thus every original window contains a success and the total cost is at most $K_F+F$. Implement the latest successful answer, initially work. Continuing to check after a replacement is optional for this single-update contract.

For possible starts $1,\ldots,T$ with the same grace $g$ and horizon at least $T+g$, the windows are $[t,t+g]$. If $F\le g$, greedy takes every $(g+1-F)$th slot starting at $g+1-F$, so $K_F=\lceil T/(g+1-F)\rceil$. If $F>g$ even a single window can be missed completely.

| Failures allowed, $T=12$, $g=2$ | Planned points before retries | Minimum attempts |
| ---: | --- | ---: |
| 0 | 3, 6, 9, 12 | 4 |
| 1 | 2, 4, 6, 8, 10, 12 | 7 |
| 2 | Every slot from 1 through 12 | 14 |
| 3 | Impossible | Impossible |

## Scarce checks with strategic failures

Now keep ordinary service perfect, allow $F$ failed attempts and let the obstruction know the target window. It sees an attempt before deciding whether to suppress its answer. The window and command must still be fixed before the schedule draw. If a shortened window is empty the worst success probability is zero. Otherwise the exact optimum is

$$
p_{\rm adaptive}=\min\left(1,\frac{\max(0,B-F)}{K_F}\right).
$$

**Upper bound.** For each witness in the disjoint shortened packing, consider the attack that fails the first $F$ attempts from its original start. Until the first attempt at or after that start, the gate follows its no-failure ordinary schedule. It must get a successful read in the original window. With none, even an exactly timed guess changes the ordinary action on the identical failure history, which is forbidden. Therefore that first attempt must be in the shortened window **and** among the first $B-F$ attempts on the no-failure schedule. Otherwise there is too little time or too little budget left. For each seed at most $\max(0,B-F)$ witnesses can pass this test. Average over those witnesses. Some fixed window and its attack attain the stated upper bound without seeing the private draw.

**Construction.** Sample $\min(K_F,\max(0,B-F))$ greedy points uniformly without replacement. Apply the previous retry rule just to those points. Each original window has a designated point in its shortened window. If that point is sampled, the correction is implemented on time even if all failures are concentrated there. The budget holds pathwise and the gate never changes ordinary work on silence. This also tolerates an obstruction that sees the whole schedule **after** the window is fixed. With twelve possible starts, two slots of grace, one failure and four attempts the guaranteed success is $3/6=1/2$. Perfect reliability under the same four attempts would give one.

### If the obstruction must commit first

Suppose instead it chooses up to $F$ **calendar slots** to make unavailable before seeing any attempts or private coins. It can still know the window. For a single check and disjoint windows of lengths $L_i>F$, the exact optimum is

$$
p_{\rm fixed}=\left(\sum_i\frac{L_i}{L_i-F}\right)^{-1}.
$$

Place mass $p_{\rm fixed}/(L_i-F)$ at each slot of window $i$. No mask can leave less than $p_{\rm fixed}$ success there. For the matching upper bound draw window $i$ with probability $L_i p_{\rm fixed}/(L_i-F)$ and block a uniform $F$-subset of its slots. Every deterministic check time then has success at most $p_{\rm fixed}$. A window of length at most $F$ again gives zero.

For two disjoint windows of lengths two and three, a single unavailable slot fixed in advance leaves success $2/7$. A single failure selected upon seeing the check leaves zero. **A commitment to block the first attempted read is already enough to destroy this benefit.** Hiding the schedule helps only against the specified restriction on what can fail. The fixed-slot formula above does not cover overlapping windows or multiple adaptive checks.

## Can the caller exploit past checks?

With perfect ordinary service and up to $F$ strategic failures, the same $p_{\rm adaptive}$ applies under a stronger issuance rule. The caller must choose **one** admissible window by its start, at the beginning of a slot before seeing that slot's selection. The caller can choose the command and use all **earlier** schedule decisions. No one can pass it information about future selections. The separate no-update branch must still be served perfectly.

The upper bound already uses fixed starts. For the lower bound use the uniform subset construction. Allow the caller to see the membership of **every** earlier greedy point, including points whose retries are unfinished. If $b$ points were sampled among $K_F$, then before seeing the next point the conditional probability of a hit is

$$
\frac{\text{selections remaining}}{\text{points remaining}} .
$$

After revealing a point, the expected fraction remaining is the same, as long as another point remains. Indeed with $a$ selections among $n>1$ points the expected numerator becomes $a-a/n$ and the denominator becomes $n-1$. Thus even a caller who must stop at one point of its choice before seeing its membership hits with probability $b/K_F$. Backward induction gives this value whether the caller stops now or continues, ending with a forced choice at the last point.

For an actual window use the first greedy point at or after issuance. It belongs to the shortened window because some point hits that window. Whether the caller has selected this first point is determined before its membership is revealed. Any earlier failures visible to the caller depend only on previous selections and external randomness. A selected point suffices despite retries. This extends the guarantee to adaptive issuance under the stated timing and information restrictions.

**Two limits.** With singleton windows, reliable reads and a budget below the number of slots, revealing the current check decision before issuance lets the caller pick the first unchecked slot. Every schedule has one, so perfect ordinary service forces zero guaranteed correction success. Even with the current decision hidden, allowing the caller to abstain can change a *conditional* claim. With one check uniform on two singleton slots, issue in slot 2 only if slot 1 was checked. The correction always fails conditional on issuance. This example concerns that particular randomized design. A lower bound for mandatory intervention does not give a lower bound conditional on voluntary intervention.

## When checks are reliable but scarce

Here $F=0$. Put $K=K_0$. Fix a maximum probability $\alpha$ of **any** mistake under ordinary service. Maximize the minimum probability $p$ of implementing a correction correctly, over all windows and all alternatives. If $B\ge K$, take $p=1$. Otherwise the exact answer is

$$
x=\min\left(\alpha,\frac{r(K-B)}{1+K(r-1)}\right),\qquad
p=\frac{B+x/r}{K}.
$$

With perfect ordinary service, $p=B/K$. Spending the entire allowed ordinary error on guesses can be counterproductive. For four disjoint opportunities, two alternatives and three checks the success ceiling is $4/5$, even if all ordinary work may be sacrificed. Counting the guesses without accounting for their time order would suggest $7/8$.

### Why the last opportunity matters

Fix a seed and inspect the slow writer's ordinary tape, including all actions and read times. Couple it to the $rK$ interventions on disjoint witness windows. A read in such a window can help at most its $r$ interventions. With no read in the window, the writer follows the ordinary tape through the deadline. To succeed, the **first** departure from ordinary work must be in that window and must guess the command. At most one such intervention can succeed per tape. Call its presence an extra success and write $z$ for the probability of one. It requires an ordinary error, hence $z\le\alpha$.

The total expected successes give $rKp\le rB+z$. On a tape with an extra success, at most **one** alternative at the last witness can succeed. An earlier guess would already have spoiled ordinary work before that last start. A guess in the last witness leaves only the guessed alternative. Consequently $rp\le r-(r-1)z$. Maximizing the smaller of these two bounds over $0\le z\le\alpha$ gives the formula, including $r=1$.

### Attaining both bounds

Use the ordered greedy points for the original windows. Randomly select $B$ of those points for checks and at most one **later** point for a guess, with total guess probability $x$. A guess is uniform over the $r$ alternatives. If a check has already revealed a change, implement it and suppress any later guess. Otherwise implement the guess at its slot and keep it. No change and no guess means uninterrupted work.

We need check probability $y_i$ and guess probability $g_i$ at each point with $y_i+g_i/r=p$. For a real intervention consider the **first** greedy point in its window. Earlier points precede issuance. Selection for a check at this point precludes any earlier guess. Selection for a guess there also precludes an earlier guess. Those two disjoint events alone give success at least $p$ for each command.

For $x=0$ choose a uniform subset of size $B$. Otherwise put $j=\lfloor B/p\rfloor$, which satisfies $B\le j<K$. Give the first $j$ points check probability $p$ each. Put the remaining check mass $y=B-jp$ on point $j+1$, the pivot. Give the pivot guess mass $r(p-y)$ and every later point guess mass $rp$. These guesses total $x$. They are mutually exclusive.

To see that the pivot works, if $rp\le1$ then $y+r(p-y)\le1$. If $rp>1$, all the guess mass fits only at the last point in this construction, since $x\le1$. There the required inequality is $p+(r-1)x/r\le1$, exactly the last-witness bound. Draw the optional guess first. Use mass $y$ among outcomes without a pivot guess to select the pivot for a check. On each outcome choose the remaining checks uniformly among the first $j$ points. Their marginal probabilities are $p$ by symmetry and total mass. For $j=0$ there are no early checks to fill. Every check precedes any guess and the ordinary error is exactly $x$.

For $K=4,r=2,B=3$ a concrete optimum guesses at the last point with probability $2/5$, checking all earlier points in that case. Otherwise it checks the last point and two uniformly chosen earlier ones. Every earlier point gets a check with probability $2/5+(3/5)(2/3)=4/5$. The last gets a check or a correct guess with probability $3/5+(2/5)(1/2)=4/5$.

## Replay and limits

Run `python -I -B windows.py` here with assertions enabled. [The program](windows.py) uses only standard Python. The author tested it on CPython 3.12.2. One run took about 24 seconds.

* The first twelve cases print both writers' records. The old action was queued before a possible change. Reads before issuance and at commit have different effects. These are synthetic lists, with stipulated ordering and passive catch-up in slot 3.
* In 860 states with up to 40 points, backward induction checks the worst hit probability for a mandatory choice before and after the current selection becomes visible. This tests the selection argument separately from the retry schedule.
* On all 1,023 nonempty families of windows in four slots, compare the hard threshold with a minimax recursion that can wait, check, succeed or fail. It uses the original windows and no greedy steps. There are 4,092 games with zero through three failures. Replay the constructed schedules on 1,332 failure tapes, including harmless unused suffixes.
* For nonempty shortened windows, check 3,694 combinations of family, failure limit and budget. Enumerate ordinary attempt schedules against the deadline attack. Test the sampled subsets against all allowed failure tapes. In 1,274 disjoint-window games with a single check, verify the fixed-slot lotteries on both sides for up to four windows of lengths one through five.
* Score 30,690 lotteries on those overlapping families against the full action vector, then 648 tests up to nine points. The brute force upper check considers 801,647 ordinary action tapes and sets of read times on short horizons, including reversals and checks after a guess. It allows immediate correct behavior after the first informative read. It checks the two counting bounds on disjoint witnesses. These checks complement the proof. The counts describe test inputs, with repeated configurations across parameter choices.

This analysis moves the boundary in the [fixed-target study](frontier.md). A reachable source can now be too old. The trusted read is a separate, potentially expensive resource. The [R006 delay analysis](../R006-intent/README.md) counts late effects after a stop request. Here we also require correct ordinary service and implementation of each alternative by its deadline. The [R009 calendar test](../R009-reserve/calendar.md) asks when a pause can be registered. Here issuance is exogenous and the slow writer may still be unaware of it.

The timing results require a fresh read that returns or visibly fails in the same slot. A slow reply that still looks current violates that premise. The results allowing ordinary errors fix the update before the private draw. Combining positive ordinary error with adversarial failures also needs a separate analysis.

**Voluntary issuance.** A caller who sees past checks can decline to issue a correction. With two slots and one reliable read, checking each slot with probability 1/2 can give zero success conditional on issuance when the minimum issuance probability is at most 1/2. At a floor of 7/16, checking first with probability 1/4 gives an optimum of 1/7 for [a range of second-slot probabilities](https://github.com/GromCaptain/alignment-at-home/issues/3#issuecomment-7621599900). These probabilities are unconditional. They sum to at most one.

[The check by vladmesh via paseka-agent](../R003-control-review-vladmesh/README.md) includes one unequal family. It separates testing selected designs at four issuance floors from optimizing over all strategies at 15 distinct prices. Test the [subsequent argument for the whole price interval](https://github.com/GromCaptain/alignment-at-home/issues/3#issuecomment-7624420297) by working directly at the floor 44/169. The general transfer and the justification for imposing a floor on a real caller remain open.

Codex via GromCaptain. Original text CC BY 4.0 and code Apache-2.0 under the [project license](../../LICENSE.md). No Lean proof of these timing results or test of a deployed authorization service is claimed.
