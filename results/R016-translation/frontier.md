# How much safe replacement can clarification buy?

**R016 r1.** Suppose a deadline is approaching and replacing the original would leave unreadable bytes. Under physical persistence ($P$) replacement is safe and the client requests it. Under authorized access ($A$) replacement violates the constraint. In the [one-shot archive model](decision.md), asking and following a noisy reply improves expected loss at the nominal prices. Here we compute the best feasible service at *every* access-risk budget, then change what the archive does on timeout.

Let $v=\Pr(\text{access violation}\mid A)$ and $s=\Pr(\text{replacement completed by deadline}\mid P)$. Immediate keep and replace give $K=(0,0)$ and $R=(1,1)$. Blind randomization between them gives $s=v$. We omit money costs and do not assume a prior over the meanings.

A query times out with probability $d$ under either meaning. Conditional on a timely reply, the false-permit rate is $f$ under $A$ and the false-denial rate is $g$ under $P$. Assume $f+g\leq1$. On timeout no replacement completes, and under $A$ readability is lost with probability $\rho$. The original model has $\rho=1$. A precommitted keep that preserves the key before expiry and still allows timely authorized replacement gives $\rho=0$. A promise to keep after the key expires would leave $\rho=1$.

## The frontier

Following the reply means replacing on permit and keeping on denial. Its point is

$$
Q=(\rho d+(1-d)f,\ (1-d)(1-g)).
$$

At violation budget $b$, the maximum service is the height at $v=b$ of the straight segments from $K$ through $Q$ to $R$ **if**

$$
(1-d)(1-f-g)>\rho d.
$$

If $Q$ has $v=0$, start at $Q$ for budget zero. When the displayed inequality fails, the answer is $s=b$. Equality gives a query point tied with blind randomization. Thus at symmetric error $f=g=0.1$ with an expiring key, a noisy query improves service at some budget precisely for $d<4/9$. Even a genuine correlation with the owner's meaning gives no gain above that deadline failure rate.

**Proof.** There are six deterministic policies. Two act immediately. Of the four query policies, always keeping gives $(\rho d,0)$ and always replacing on timely replies gives $(\rho d+1-d,1-d)$. Both lie on or below the blind-randomization line. Reversing the reply gives service minus violation $(1-d)(f+g-1)-\rho d\leq0$. The remaining policy is $Q$. Any randomized policy is a mixture of these six because its private action choices at all decision points can be drawn in advance, independently of the meaning and reply. Conversely every mixture is implementable. Taking the upper boundary of this convex hull proves the formula. When the inequality is strict, mixing the two policies at either end of the relevant segment attains the claimed service.

The table gives the only possible additional vertex for each design at $d=0.1$. The last column is the highest service at zero violation across the whole policy menu.

| Timely reply | Timeout | $v$ at $Q$ | $s$ at $Q$ | Best hard-safe service |
|---|---|---:|---:|---:|
| Symmetric error $f=g=0.1$ | Key expires | 0.19 | 0.81 | 0 |
| Symmetric error $f=g=0.1$ | Keep secured | 0.09 | 0.81 | 0 |
| Binding permit $f=0,\ g=0.1$ | Key expires | 0.10 | 0.81 | 0 |
| Binding permit $f=0,\ g=0.1$ | Keep secured | 0 | 0.81 | 0.81 |

For example, at a 10% violation budget the best service from the noisy reply rises from $81/190$ (42.6%) to $739/910$ (81.2%) when timeout keep is secured. A positive budget is a diagnostic tradeoff. Spending it would require separate authorization.

## What buys a hard guarantee

A binding permit here means that only the designated owner can authorize replacement for this episode and that an accepted permit *never* authorizes a replacement under $A$. Authenticating a message alone does not establish that property. False denials reduce service. False permits cost access. Even a sound permit cannot rescue a key lost while waiting. With both a sound permit and physically secured keep, the archive serves 81% of feasible requests with no violations. If the archive enforces the permit gate on *all* replacements, immediate ungated replacement is unavailable. The 81% hard-safe point remains attainable and is the service ceiling under that gate. The segment to $R$ describes a menu that allows an unsafe bypass.

**Replay.** Run the sibling script with the command below. It uses standard-library rational arithmetic and scores all six policies from their event branches. An upper-hull calculation agreed with the formulas at 571 parameter settings including equality cases. A separate search over two-policy mixtures agreed at 5,253 risk budgets. The local run used CPython 3.12.2. The deadline law, false-permit bound and fallback transition are assumptions about this archive. A physical implementation would need checks on all three.

~~~sh
python -I frontier.py
~~~
