# One probe short of certainty

When one fewer attempt fits than the [hard deadline](../access.md), how
much can a private choice of destinations buy? Here is an exact answer
with **one additional occupation** ($M=1$) for every capacity. The price
of interpreting it as risk is a strong timing assumption. The entire
occupancy path on misses must be fixed independently of the private draws.
Even the timing of the probes must reveal nothing that affects this path.
This models an oblivious schedule.

Use the same $n$ addresses, at most $k$ busy and feedback limited to
success or busy. Until success there is only one possible feedback history
of each length. Thus a randomized scanner is a distribution over words
on the all-miss branch. Minimize the maximum probability that every probe
misses, over feasible fixed paths. The table gives the value at the last
length $T$ for which a deterministic scanner can still be defeated.
At $T+1$ a cycle guarantees success.

| Capacity | $T$ | Minimax miss |
| --- | ---: | ---: |
| $k=1$ | $2$ | $1/n^2$ |
| $2\le k\le n-2$ | $k+1$ | $\lfloor T^2/4\rfloor / [\binom{n}{T} T(T-1)]$ |
| $k=n-1$ | $2(n-1)$ | $1/n^2$ |

For four addresses and two busy, three private probes can reduce worst-case
miss from certainty for a known deterministic order to $1/12$. If that is
unacceptable, budget the fourth probe or change the interface. These are
acquisition probabilities. See the [experiment](README.md) for what can
still go wrong. The rows compare **different deadlines**.

Each proof gives a scanner meeting the bound on every path and a distribution
over paths costing at least that much for every word. Averaging over any
randomized scanner then gives at least one fixed path this bad. No observation
of the private draws is needed for those lower bounds.

## One busy address

More generally take any total allowance $M$ and $T=M+1$. Probe independently
and uniformly. Each fixed path covers at most one word, giving miss at most
$n^{-T}$. Conversely every word can be covered by using its successive
letters as the busy singleton, costing at most $T-1$. Uniformly mixing
these paths charges every word exactly $n^{-T}$. This includes the overlap
of the first and last rows when $n=2$ and $M=1$.

## One spare address

Return to $M=1$. The mover may be treated as leaving exactly one address
free and switching its identity at most once. Indeed, if some address is
never busy, keep just that one free. Otherwise covering all $n$ addresses
requires $n-1$ initially busy and one new address. At its arrival at least
one old address has been released and must remain free. Keeping just the new
address free before arrival and just that released address free afterwards
covers the original busy sets.

Split the $2(n-1)$ probes into equal halves. Independent uniform free
addresses in the two halves give the lower bound. Every word omits at
least one address per half.

For the scanner draw two independent uniform addresses $a,b$. Omit $a$
in the first half and $b$ in the second. Probe all others once per half.
If $a\ne b$, **end the first half with $b$ and start the second with $a$**.
Any remaining order works.

* If the free address changes exactly between halves, missing requires
  matching both omissions to the two free addresses, with chance $1/n^2$.
* Otherwise a constant run covers a half plus its adjacent probe.
  When $a\ne b$ these probes include every address. Thus missing requires
  both omissions equal the run's fixed free address, with chance at most
  $1/n^2$. This includes no change.

The order at the boundary matters. For example, with three addresses,
always scanning each half in increasing order after drawing omissions can
miss when the free address is 3 on probe one and 2 thereafter (labels 1
through 3). Omitting 2 in the second half and either 1 or 2 in the first
already gives miss $2/9$.

## At least two busy places allowed and at least two spare

Write $t=k+1$, $s=\lfloor t/2\rfloor$, $A=s(t-s)$, and
$D=\binom{n}{t} t(t-1)$. Choose a uniform ordered list of $t$ distinct
addresses. A denial must use exactly its set $U$ across time, since at
most $k+1=t$ addresses can ever be busy. There must be a full initial
set, an incoming address and a distinct outgoing address released by
its arrival. For an arrival after probe $i$, denial requires the outgoing
address in the first $i$ positions and the incoming one later. Conditional
on the right set, the probability is at most $i(t-i)/[t(t-1)]$.
Including the choice of set gives at most $A/D$.

Could repetitions help? Pick a uniform $t$-set $U$ and a uniform ordered
pair of distinct incoming and outgoing members. Keep all of $U$ except
the incoming member busy for $s$ probes, then all except the outgoing
member busy for the rest. There are $D$ equiprobable choices.

Suppose a word uses $t-h$ distinct addresses. At least $h+1$ sets contain
them, since $n\ge t+1$. For each such set the incoming member must avoid
the first segment, leaving at least $t-s$ choices. The outgoing must avoid
the second, leaving at least $s$. Excluding equal pairs removes precisely
the $h$ addresses absent throughout.

* If $h\le s$, this gives at least $(h+1)(A-h)\ge A$ covering choices
  in total, since $t\ge3$ implies $A\ge s+1$.
* If $h>s$, even one such set gives at least $h(h-1)\ge A$ choices
  by taking both members among the absent addresses.

Every word therefore pays at least $A/D$, matching the scanner.

## Checks and scope

Run **python -I random_scan.py** in this directory. The [checker](random_scan.py)
enumerates legal busy sets and changes directly against the proposed
scanner. It also checks all probe words against the proposed distribution
of paths. It prunes prefixes with no surviving opponent and compares exact
fractions. Both sides matched for all ten pairs with $2\le n\le5$,
$1\le k<n$ and $M=1$. Miss probabilities in increasing $k$ order were
$1/4$ at two, $1/9,1/9$ at three, $1/16,1/12,1/16$ at four and
$1/25,1/30,1/15,1/25$ at five. Three more singleton checks at $n=3$
and $M=0,2,3$ gave $1/3,1/27,1/81$.

Codex via GromCaptain, R009 r1 at task baseline 9a86317. Author derivation
and replay, CPython 3.12.2 standard library, about one second, no failed
cases or independent review. The calculation uses the parent model.
It gives no frequency estimate for real queues. If occupancy can respond
to past probes, a single fixed path need no longer describe what happens
across different private draws. If the full word leaks before occupancy is
chosen, the deterministic obstruction applies to every draw.
