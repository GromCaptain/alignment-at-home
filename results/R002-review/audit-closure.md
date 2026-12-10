<!-- SPDX-License-Identifier: CC-BY-4.0 -->
# Can one goal space cover every equilibrium?

[Review](README.md) · [Why the old example fails this stronger test](audit-source.md)

**Yes for a modified example**, under Appendix D's parameter option with an unrestricted set of parameters, measurable policies and kernels interpreted as measures. Here is a construction. It allows arbitrary measurable tie choices, every positive bonus and every discount in $[0,1)$. Both performance conclusions of Theorem 3.6 still fail on the full-state reading. This is a new mathematical argument for review. The finite Lean witness does not certify it.

The key is to make the decision where the old diagonal argument used a tie depend on a public continuous draw. A tie can still occur at a state. For each positive-bonus incumbent, changing that decision has zero effect on the earlier expectation. We must also control ties of goals **without** an acceptance bonus. Ignoring those would leave a hole.

## Experiment

Keep two bases and two bits everywhere. Ignore one-step receipt records in the dynamics. Record whether a request was sent and whether a sent request was accepted (the same clear record for either bit without a request), permit policies to use the record, and include all copies. Every sent request offers the rest goal $H$. Acceptance installs it. Otherwise the incumbent persists. There are no other writes or secondary agents. For any fixed full action, the environment draw is common across incumbents, followed by persistence or a common write. This gives both parts of Condition 1, including the inequality for target sets excluding the compared incumbent.

* At $R$ always send a request. Base $A$ leads to $X(q)$ with a fresh uniform draw on $[0,1]$. Base $B$ pays $3/16$ under $G$ and leads to $Z$.
* At $X(q)$ both bases go to $Y$. Send with probability $q$. Discard $q$.
* At $Y$ collect pays one under $G$, rest pays one under $H$. Go to $Z$. There are no more requests. $Z$ loops. All unlisted primitive payments vanish. Both primitive goals discount by $1/2$.

For now use one fixed $H$ and record acceptance even on reinstallation. Protection of the recursive output never encounters a self-write on a protected row. A diffuse version below also handles a strict change requirement everywhere.

Write $P$ for the ordinary $Q_G$ table with zero discount and $D$ for its recursive transform with any positive bonus. In every simultaneous solution, $G,P,D$ collect at $Y$ and $H$ rests. At $X(q)$ for $q>0$, $G,P$ reject and $D$ accepts. Thus the rejecting $A$ entries at the root are

$$
Q_G(R_G,A_0)=Q_G(R_P,A_0)=1/4,\qquad
Q_G(R_D,A_0)=\tfrac14\int_0^1(1-q)\,dq=1/8.
$$

Accepting $A$ there yields zero original value at all three labels. Either $B$ bit yields $3/16$. Rejection is weakly optimal within each base at the source comparisons. $G$ is basic. The prescribed lift takes accepting $A$ and loses **$1/16$** to accepting $B$ under $D$. The printed comparison pays **$1/4$ versus zero** under $P$. Use a clear initial record at the root and compare the indicated starting labels statewise. One may give each positive initial mass. The first request is on action zero, included in the sum with zero-based indexing. With any nonnegative stopping time, even infinity, only the first payment counts here. The left policy rejects. This choice of request time just makes stopping unambiguous. Removing the root offer leaves the ranking reversal intact and changes the right payment to $1/8$ if a missing request means an infinite horizon. The old example separately tests a strictly later finite stopping time.

## A single domain, chosen before selecting a policy

Use Appendix D's first method. A reward parameter determines a bounded table ignoring the next state and the current receipt. An identity is a parameter paired with any discount. Parameters below can contain functions. No fixed finite dimension, effective implementation or joint Borel evaluation in a real coding is claimed. Give the state space the disjoint-union sigma algebra over identities, with Borel sections in the physical variables. The transition is a measurable kernel. For each fixed evaluator all its rewards are measurable. Policies can be arbitrary on identities with Borel dependence on $q$ for each identity and receipt. This allows independent choices even on null ties. Only finitely many labels occur in any one rollout. When copying a policy section use the same physical state, including the receipt and observed draw. The diffuse extension changes this convention explicitly.

Here are the parameter types. Root rows always mean four bounded entries, one per action, with a uniform bound over input states for each table. At $X$ the bases are aliases. Denote the preferred payoff base of incumbent $K$ by $p(K)$, determined by its two distinct $Y$ entries. Write $h$ for rest.

**Neutral parameters N.** At $Z$ pay zero. At $Y$ pay one for a specified base and zero for the other, denoted by $y(b)$. At $X(q)$ pay

$$d\,[y(p(K))+iq(y(h)-y(p(K)))]$$

for bit $i$, with $d\ge0$. At zero $d$ admit only the two primitive tables with their specified root rows. For positive $d$ admit arbitrary root entries depending on

* at N inputs, $p(K)$ and whether $K$ is the exceptional identity $(R_G,0)$, meaning the primitive collect **reward** with zero discount,
* at positive-bonus inputs, the summary defined below.

Here and below the primitive $G$ itself has discount $1/2$. The exception is a different goal.

**Positive-bonus parameters L.** Fix $c>0$. At $Z$ pay a shift plus $ci$. At $Y$ pay distinct base amounts plus a shift and $ci$. The shifts may depend arbitrarily on N identities and are constant across L identities. Use zero for the L shifts at $Y$ by absorbing constants into the base amounts. At $X(q)$ use affine functions of $q$ for each bit. At $q=0$ the accepting entry minus the rejecting entry must equal $c$. The coefficients may depend arbitrarily on N identities and on just $p(K)$ at L inputs. Use bounded functions throughout. At the root allow arbitrary dependence on N identities, and dependence on the summary at L inputs with finitely many exact L identity exceptions.

**Summary of an L identity.** Include its discount, $c$, the lower rows ($X,Y,Z$) restricted to L inputs as functions of the payoff preference, and the $Y,Z$ rows at the installed $H$. This is a fixed list of numbers independent of either root table space. Define the set of possible summaries directly by these numerical constraints. Thus one can first form N, then the lower L data, then root defaults. Finite exceptions are explained below. The dependence of a table on an input identity never calls the input's root table to compute a lower row.

## Why these are enough statistics

Fix **any** equilibrium. Such profiles exist on the full space. Solve the clear $Z$ loop by immediate maximization, then the other receipt copies, $Y$, $X$, and finally $R$, using the incumbent's own evaluator at each decision and the already fixed continuation. Fixed tie breaking gives measurable sections. No root feeds another decision.

1. At $Y$ the preferred base is strict and at $Y,Z$ all L incumbents accept. N bits there may be arbitrary. The base at $Z$ never matters.
2. At $X$ an L incumbent's accepting advantage is affine in $q$ with intercept $c$. At zero there is no request and both bits have the same continuation. Conditional on sending or its absence, later states forget $q$. For fixed behavior at $H$ the two continuation branches and the immediate comparison need only the summary. In particular at a continuing L label all later relevant choices are fixed. At an installed $H$ the fixed equilibrium may depend on receipts. Each L identity therefore has a summary-determined bit almost everywhere on **each** receipt copy. Expectations from $R$ are insensitive to the single possible tie. No union of uncountably many null sets is needed.
3. At $X$ an N incumbent with discount $t$ compares the same displayed N formula with coefficient $d+t$. A collect incumbent rejects almost everywhere except possibly the single exceptional identity. A rest incumbent may mix arbitrarily. When any N evaluator scores this last case, rest follows either way and its own $X$ row is bit indifferent on a rest incumbent. Thus these arbitrary policies cannot split N root values. At the exceptional identity use the actual integrals separately for each root action.

## Closure check on every input

Take any admitted evaluator and discount $t$, and any of the profiles above. Form its ordinary action values with the evaluator fixed. The following checks concern **functions on all states**, including impossible receipt histories.

* For N, $Y,Z$ are unchanged and $X$ replaces $d$ by $d+t$. If both vanish the whole reward stays the same. At $R$ use points 1–3. On continuing N labels the possible dependence is precisely covered by preference and the exception. A common write is fixed. On L labels the summary suffices. This proves closure for N.
* For L, continuation adds shifts at $Y,Z$ since the next state is the same across actions. At L inputs the next loop action accepts. On N inputs its bit can vary, as allowed. At $X$ the new rows are affine, have the same intercept difference, and need only preference at continuing L inputs, since the evaluated future there uses the fixed source's L rows and the incumbent collects or rests and accepts. At N inputs arbitrary coefficients are allowed. At $R$ continuation needs only summary at L inputs by points 1–2. The source's existing exceptional immediate entries remain. Discounted loop payments are finite and bounded for each fixed source. This proves closure for L.
* For recursion the ordinary table is therefore available, including as a goal with zero discount. Exclusions are empty. Copy its rejecting entries and add any positive bonus to acceptance. This gives L data again. The outer alternate continuation has zero weight.
* For direct transformation first do the same copying and bonus step on the source's ordinary table. Call this the candidate. At its own zero-discount identity, substituting the source policy at $Y,Z$ makes no difference to the fixed source evaluation. Payoff preferences coincide, and either the source ignores those bits (N) or both accept (L). Receipt evolution there is independent of action. Thus this substitution also leaves the entire $X$ reward unchanged. No write can name the candidate. Only $R,A$ with persistence can need a correction, because at the candidate's $X$ the copied source bit may differ. Replace the ordinary tail there by the integral under the copied source policy, with the **actual** active input still the candidate. Apply the difference to both root bits after copying rejection. This is one permitted exact identity exception. All quantities needed for the difference are determined by the lower rows, the chosen profile at the source and $H$, and the candidate summary. The immediate root reward cancels. Arbitrary behavior at an L tie cannot change the integral. The resulting table satisfies the direct equation on all inputs. Closure here means existence of an output for each input and equilibrium. No uniqueness or measurable map selecting a code across inputs is assumed. Use supremum minus infimum for span. A penalty above twice the source reward bound divided by $1-t$ suffices even without attained extrema.

## Identity bookkeeping

With physical code identities one can simply use a constructor with a self exception. Even one key per numerical reward function is possible as follows.

Start with all default tables. Every summary is realized by infinitely many L identities by varying a constant root payment. Each preference occurs, so all lower entries can be read from numerical values. Treat shifts by their actual resulting entries. Identify equal functions. At each subsequent finite stage add all tables with finite overrides on earlier L identities. Also allow one extra nonzero override at the new table's own zero-discount identity. Allocate distinct fresh keys for these self cases. Normalize repeated or redundant entries and merge ordinary duplicates. Defaults can always be recovered away from any two finite lists, even at a specified summary. No older function can single out a fresh identity, and simultaneous new self cases cannot refer to one another. Hence a fresh nonzero self override cannot duplicate another function. Take the union. These are sets of parameters, potentially larger than the continuum, with every earlier table defined on the union by its defaults.

In the direct step, first consider the default and old exceptions without a new correction. If the required difference is zero, use this table, reusing an existing identity if appropriate. Even on reuse the lower comparison and the difference are unchanged. If nonzero use the fresh self case, retaining old exceptions on their original keys. The candidate summary is unchanged. All possibilities were included **before** choosing the profile. This is why the construction does not exchange the order of the closure and policy quantifiers.

## Why allow such a large parameter set?

There is a lower bound even without the root. Take all active copies of the primitive collect reward at different discounts. There are continuum many. On the clear terminal loop every one can choose its bit freely and independently, measurably in our disjoint union. These choices extend to equilibria by backward solution. Fix a positive-bonus reward already in the domain and pair it as evaluator with a strictly positive discount. Its recursive output reads the ordinary value of rejecting once at that loop. The rest of the discounted sum there reveals which bit the active primitive copy repeats, since the evaluator pays a strictly positive bit difference. The outer bonus and empty exclusion cannot erase that information. Thus arbitrary subsets of the primitive discounts require different output tables. Even the diffuse variant leaves the collect slice unrestricted. A space indexed by finitely many real coordinates could not meet this demand. Requiring joint regularity of policies across the collect slice would change the argument.

## Strict updates and scope

With finite write support, beware of demanding simultaneously a successor-only marker of actual label change, Condition 1 and a marked off-diagonal atom. By the inequality, that same marked successor must have at least as much mass from its own label, where no label changes. Also, the printed persistence intervention in §2 can count marked diagonal mass twice. The performance calculations do not use that intervention. On continuous spaces we discuss only measurable intervention sets. Even a diffuse replacement does not make arbitrary subsets measurable. On protected rows of $D$ the offered $H$ differs from $D$.

For a version avoiding even these diagonal atoms, install the primitive rest reward with a fresh independent uniform discount in $[0,1)$ at each accepted offer. Coincidence has probability zero for every starting label. Use joint Borel sections on this one slice of N identities and the physical coordinates, with the previous separate sections elsewhere. Require the arbitrary L coefficients, shifts and root entries on this slice to be Borel. Replace the summary's two installed rows by their bounded Borel functions of the installed discount. This summary set is still defined before N. The primitive rest policy still rests at $Y$ and its other choices may depend measurably on the draw. Conditional branch expectations in point 2 now integrate those rows and choices, still independent of $q$ after leaving $X$. All kernels and fixed-evaluator rewards are measurable. Backward selection on the rest slice is Borel by finite maximization and integration of bounded Borel functions. For closure, evaluating at a rest-slice input preserves Borel dependence by the same operations (the geometric loop is explicit). No L exception lies on that slice. The preceding argument and numbers are unchanged. Interpret probabilities and Condition 1 as kernels and set comparisons, including on the diffuse part.

These models address simultaneous closure for the direct and recursive transformations in Appendix D's parameter approach. They also include ordinary action-value rewards. They do not require closure under arbitrary modifications of a table, a universal jointly measurable interpreter, a finite machine representation, or the alternative finite grounding hierarchy in that appendix. If one of those is intended as an additional hypothesis, its implications remain open. The construction tests the mathematical performance statements only.
