# What can survive a refusal to be counted?

[Decision and replay](README.md) · [Optimal control sample](design.md) · [Network examples](capacity.py)

## An observation that can disappear completely

Let $n>0$ people appear in a primary register. Each has a fixed original group $W$ and realized binary loss $B$. The registered audit uses a voluntary question. Consider an independent control procedure that sees only voluntary contributions. Suppose an eligible person can refuse every control channel, including presentation of a receipt, without leaving any observable slot, invitation total, consumed resource count, or independently bounded place. The number of such people is unrestricted.

**Impossibility.** No finite upper bound on the number omitted has uniform coverage and useful power over this class. For example, start with any fixed registered population and consenting history. Append $k$ new people outside the register and all responding lists. Let them decline every request. Couple the same randomness, choices of modes, schedules and adaptive actions on the two histories. Each next observation agrees, even if everyone who answers gives a completely accurate report. The joint transcript law stays fixed for every $k$. The missing fraction tends to one. Assign all $k$ to the same group with a loss to violate any fixed group cap below one. A procedure with at most 5% false passes in the unsafe worlds passes on the original world with probability at most 5%. A second list, an invitation to try a different method, or an arbitrarily large number of consenting respondents does not remove this ambiguity.

Even a claim that everyone has some **strictly positive** chance of answering gives no *uniform finite* guarantee without quantitative control. In a bounded experiment with at most $m$ opportunities per added person, give each chance at most $\epsilon/(km)$ of a visible reply, positive when an opportunity exists. The probability of ever seeing any added person is at most $\epsilon$. For an almost surely finite decision on the original transcript first truncate to a finite horizon that contains its decision with probability at least $1-\epsilon$, assuming finitely many opportunities per person within that horizon. Couple up to truncation. No very powerful uniformly reliable finite test follows. These arguments assume the invitations themselves do not reveal the size or composition of the hidden population. A trusted public sampling frame changes the experiment.

## Bounding possible places

Take a fictional scheduled service with authorized individual sessions. A primary entry represents one genuine, distinct eligible case. Divide the remaining service capacity into independently listed blocks. In block $i$ there can be at most $c_i$ additional eligible cases. Each omitted person must be assigned to a distinct place in some block, except for an independently justified allowance $u_{\rm off}$ beyond the frame. The bounds have to cover the **people in the claim**. A limit on issued tickets does not cover people turned away before a ticket was required. A limit on meetings does not cover all people affected by a group meeting.

A control request goes to the custodian of a block. It can return a certified upper bound $b_i$ on additional cases or decline. Silence, an unreadable return and refusal leave the externally drawn block in the denominator with bound $c_i$. A certificate can use a prior closure, a physical limit or a separately authorized aggregate reconciliation. It need not attest that an individual consented to be counted. A claim of no complaints, no replies or no redemptions cannot by itself prove a place was unused. If proving a smaller bound requires cooperation nobody owes, leave the original capacity in place.

This design allows **every missing person to decline every contact with probability one**. It assumes something substantial instead. There must be a defensible ceiling for each block, a complete inventory of those blocks up to the outside allowance, and trustworthy evidence for any reduction. If all custodians also decline, the remaining upper bound is the sum of the capacities plus the outside allowance. It may be vacuous. Do not recruit people again simply because a certificate is inconclusive.

A bound $U^+$ for omitted cases gives coverage at least $n/(n+U^+)$ and missing share at most $U^+/(n+U^+)$. It does not estimate the actual refusal rate or reveal who is missing.

## Routes through a service

Capacity need not come from a roster. In a finite directed network let each eligible service require one integral source-to-sink path. Each edge has an independently evidenced upper capacity. Paths share those capacities. With only edge ceilings and unrestricted routes, the **largest compatible number of services is the maximum flow**, equivalently the smallest capacity of a separating cut. Any realized service paths form a flow after cancelling cycles. Conversely integral augmenting paths yield an integral flow, and it decomposes into admissible paths after deleting cycles. At termination the reachable residual vertices give a cut of the same value. This proves sharpness for this model.

If aggregate routing of registered service is known, subtract its consumption edge by edge and solve for omissions on the residual network. If only $n$ registered paths are known to exist and their routes impose no other restrictions, at most $\mathrm{maxflow}(C)-n$ services are missing. Attainment takes any $n$ paths from a maximizing decomposition as the registered ones. A negative value is an inconsistency requiring investigation. Multiple use, unrecorded bypasses, feasible routes constrained by another resource, or subtraction of the same registered cases twice invalidate the claimed correspondence.

**What if an aggregate declaration can itself be wrong?** Let a declared edge capacity be $C_e$, independently hard-capped at $C_e+d_e$. At most $b$ declarations in the whole network can understate capacity. The sharp upper bound in the box model is

$$
\max_{|J|\le b}\ \mathrm{maxflow}\big(C_e+d_e{\bf1}\{e\in J\}\big).
$$

For each admissible set apply the flow result. A maximizing choice gives a compatible world. A chosen cut must not be trusted to stay optimal when declarations are corrected. Two serial stages each declaring 100 with hard cap 1,000 give 100 if at most one declaration is wrong and 1,000 if both may be wrong. Treating every declaration as independently infallible would miss the latter failure. A five-edge residual example in [capacity.py](capacity.py) gives upper bounds 360, 600, 780 and 800 when zero through three declarations may be wrong. These are aggregate limits even if no user presents a receipt.

One can prespecify a separating cut and sample its residual blocks using [the statistical procedure](monitor.md). Every unregistered path must consume a distinct unit of capacity on that cut. If simultaneous upper confidence bounds on all edges are already available, minimizing over cuts is also sound. Selecting the best among separately tested cuts after seeing results requires an error allocation. The provided CLI takes a single justified block frame.

## Protecting a loss rate with unbounded omissions

For group $y$ let registered excess be $S_y^{reg}=\sum_{\rm reg}(B_i-h){\bf1}\{W_i=y\}$ with cap $h=.15$ and $M=1-h$. If a separately validated network bounds only the **number of omitted losses** by $K$, then $S_y\le S_y^{reg}+MK$ for every $y$, even when arbitrarily many omitted good outcomes are possible. Good outcomes have nonpositive excess. With no information about omitted labels, putting all $K$ losses in the target group attains the added charge. Use this only when **every** omitted loss consumes a bounded unit, or use a justified multiplicity factor. One service fault can otherwise harm arbitrarily many people.

In the 100,000-registered benchmark with 0.5% group-question refusal, the remaining exact-frequency allowance for omitted losses is 720 whole people. The five-edge example therefore suffices with up to one wrong declaration, and with two it admits a harmful counterexample using 721. This example certifies a welfare inequality only. A report of coverage would still be unjustified. It gives no protection for a kind of harm that leaves no constrained trace.

## The protected decision

For the registered audit the benchmark has four equally common original groups, each losing on 10% of its cases on plan. For each invitee an independent question chosen uniformly from `0011`, `0101`, `0110` asks for its digit at their original group. A truthful proposed bit can be withheld even after inspection. Use the clear bit. Two labels disagree on two of three questions, giving separation $g=2/3$. The [earlier monitor](../R014-invitations/monitor.md) uses inverse sampling weights and adverse filling. At exact frequencies with equal official contact rates, refusal fraction $\delta$ among official invitations costs at most $M\delta/g$ in excess per registered case. Moving registered loss mass $\delta/g$ from another group into the target can be hidden by declining precisely on distinguishing questions. Registered slack on a fully recorded plan is $G=(.15-.10)/4=1/80$ per case. Alternative group sizes need not be equal.

This study supplies independent bounds on the **unregistered** contribution. The decision concerns realized groups and a stated prefix. It makes no claim that the chosen loss flag captures an individual's welfare, that the protocol will leave behavior unchanged, or that future service will be acceptable.
