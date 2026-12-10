# How long must a failed probe stay private?

[R009 r1](README.md) · [Fixed paths](probe/random.md) · [Exact game solver](leak.py)

Suppose there is one spare among $n\ge3$ addresses, at most one new
occupation after the first probe and only $2(n-1)$ probes. One more
would guarantee acquisition. A private scanner can hold worst-case miss
to $1/n^2$ against a path chosen in advance. Does this survive if ordinary
scheduling can react to failed probes, for instance through shared logs?

**All first-half labels must stay hidden at the midpoint** under the
following fixed lag convention. After $h$ misses, before choosing occupancy
for probe $h+1$, the scheduler sees the first $\max(0,h-L)$ failed addresses.
It knows the policy, count and its own decisions. There is no other
leakage or timing choice. Worst-case miss stays at $1/n^2$ exactly for
$L\ge n-1$. Even an occasional glimpse of just the first address at
midpoint raises the value. The exception $n=2$ has one busy address.
Independent uniform draws still give $1/4$ against adaptation.

## Proof and size of the penalty

It suffices to track a single free address. Pick any initially free
one and keep it until occupied, then pick any remaining free one.
This causal padding can switch at most once and covers every original
miss. Conversely every such path is feasible.

Use the [two-half scanner](probe/random.md#one-spare-address). Omit
independent uniform addresses $a,b$ in the two permutation halves.
When distinct, end the first half with $b$ and begin the second with $a$.
With lag at least $n-1$, decisions through selection of the first
occupancy of the second half see no labels. Condition on scheduler coins.
If it switches by then, its path is fixed and the fixed-path proof applies.
Otherwise the first half plus the adjacent probe see one fixed free
address. Missing all requires $a=b$ equal to that address. Even perfect
disclosure after this point cannot raise the bound. Independent uniform
free addresses per half force at least $1/n^2$ for every scanner since
each half omits at least one address.

Now allow just a chance $p>0$ of seeing the first label $z$ at midpoint,
independent of play, with erasure otherwise. This includes shorter lag
at $p=1$. Put $r=(n-2)/(n-1)$ and $c=(1-p)(n-1-r)/p$.
The following mixture forces miss at least

$$
\frac{2n+c}{n^2(2n-r+c)} > \frac1{n^2}.
$$

Use these **unnormalized** weights.

* Weight $n$. Choose independent uniform free addresses per half.
* Weight 1. Choose uniform distinct ordered free addresses and switch
  after probe one.
* Weight $(n-1-r)/p$. Start with uniform free address $x$. At midpoint
  choose uniformly on erasure. On disclosure after misses, $z\ne x$.
  Choose the second free address $y$ with weight
  $1-[y=z]-r[y=x]$ out of $n-1-r$.

Fix any all-miss word. The erasure part always contributes at least
$c/n^2$. If either half omits multiple addresses the first policy
alone adds at least $2/n$. Otherwise both halves are permutations
except for their unique omissions $a,b$. The first policy adds $1/n$.
The second adds at least $([b=z]+r[b=a])/n$. When $b=z$, only the
first probe uses $b$ and any distinct initial free address works.
When $b=a$, that address never occurs and the initial free address
must also avoid $z$. The disclosed part adds
$(1-[b=z]-r[b=a])/n$. Divide by total weight. This argument allows
any private coins and requires no knowledge of the word beyond the
single specified observation. The penalty tends to zero in this lower
bound as disclosure becomes rare.

## Exact small games

| Addresses | Probes | Lag 0 | Lag 1 | Lag 2 | Lag 3 or more |
|---|---:|---:|---:|---:|---:|
| 2 | 2 | 1/4 | 1/4 | 1/4 | 1/4 |
| 3 | 4 | 2/15 | 5/39 | 1/9 | 1/9 |
| 4 | 6 | 3/34 | 5/64 | 3/44 | 1/16 |

For example a hypothetical 7% ceiling at four addresses passes with
lag two, fails with lag one and becomes irrelevant with a seventh
probe under this movement limit. These probabilities are game values.
Real logs may leak other signals, and an effect after receipt still
needs its own bound. If choosing privacy is infeasible, consider
pinning an address or buying the extra attempt.

**How to check.** Run python -I leak.py here, CPython 3.12.2 standard
library. The author run solved all lags from zero to one less than the
probe count for the table above. Allow a few minutes on one CPU.
It prints addresses, lag, reduced miss fraction and constraint count.
The exploratory rational solver was slow on four addresses. The included
version uses integer tableau pivots and checks the final primal and dual
with exact fractions independently of the pivot rule.

Here is why the calculation certifies both directions.

1. Symmetrize scanner words by a uniform relabeling. Worst-case cost
   cannot increase because scheduler policies are closed under the
   same relabeling. Group words by first-appearance pattern. Column
   $j$ has size $s_j$ and nonnegative mass $x_j$ **per word**.
2. A row counts words denied by one scheduler in each column, possibly
   averaged over scheduler randomness. Start with independent free
   addresses per half. This row is positive everywhere. Maximize
   $s\cdot x$ subject to each row charging at most one. Dividing by
   this optimum gives the restricted miss value by scaling. The dual
   check gives nonnegative row weights covering $s$ at the same total
   cost. Against unsymmetrized scanners also uniformly relabel the
   resulting mixture.
3. For the normalized candidate it remains to bound *all* rows.
   By symmetry take initial free address zero. Among surviving words,
   partition by the visible prefix. In each class either choose the
   final free address now (count words avoiding it for the rest), or
   keep zero for the next probe and optimize recursively among words
   that still miss. Later visible prefixes refine earlier ones.
   Hence decisions in different classes are compatible, with no
   lookahead into private labels. A deterministic best response suffices
   by conditioning on coins. Starting with an unspent switch also
   covers never switching.
4. Add a maximizing row if it violates the unit bound. A violation
   must be new and there are finitely many pure policies. At termination
   the dual lower bound and feasible scanner agree. This checks exact
   optimization within the specified observation model. It supplies
   no robustness guarantee for another disclosure process.
