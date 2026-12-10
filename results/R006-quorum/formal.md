# Which voters can still make an effect final?

[R006 r1](../../research/tasks/R006.md) · [Report](README.md) · [Lean source](../../formal/AlignmentAtHome/R006Quorum.lean)

**Design implication.** Under the two open-service requirements below, any family of monotone voting rules can be replaced by fixed threshold committees. Choose the committees **before** learning which voters escape the freeze. For every such set the replacement has weakly fewer late effects in the worst case over prehistories. This reduces the design problem to choosing who serves on which committees. The result changes if the operator scores a particular observed state.

## What is counted

The Lean namespace is `AlignmentAtHome.R006.Quorum`. A `Roster` lists all voters exactly once. A request ID has a monotone rule f on the set of durable yes votes for that ID. A voter can vote on many IDs. Repeated votes on one ID add nothing. Assume one physical final effect **at the first truth** of f. For the intended nonconstant rules an empty yes set starts false. Votes never revert.

Write X for votes at registration and Y for votes at a later cut. The common set F consists of voters that may still add votes. Other votes are permanently frozen. The formal model uses just two endpoints.

* `Extends F X Y` means $X\subseteq Y\subseteq X\cup F$.
* `Late f X Y` means $\neg f(X)\land f(Y)$.
* `Maximum feasible score k` asserts every feasible score is at most k **and** some feasible pair scores exactly k.

To map to ordered runs, add X from empty before registration and add the votes in Y outside X afterward. Monotonicity makes the late indicator independent of order. Conversely every permitted run prefix gives such endpoints. Any first truth after registration occurs in some finite prefix. This mapping is a paper argument. Lean counts endpoint changes. Check that the actual irreversible effect coincides with the change, including through retries. If the threshold only authorizes a later physical write, a pending write may escape the count even with F empty.

## Exact worst cases

A voter is `Pivotal` if, in **some** configuration missing that vote, adding it changes the rule from false to true. A rule is `Exposed` if F contains at least one such voter.

| What the operator knows | Exact test for a possible late effect | One ID | All IDs |
| --- | --- | --- | --- |
| F, arbitrary previous votes | At least one pivotal voter belongs to F | `late_iff` | `worst` |
| Also the exact yes set A outside F for this ID | $\neg f(A)\land f(A\cup F)$ | `visible_iff` | `visible_worst` |

For the first test, interpolate between X and Y one differing bit at a time. A false-to-true change witnesses a pivotal added voter. Conversely use its witnessing configuration at registration, then add just that vote. This explains why even a rule requiring many votes may be exposed by one unfrozen voter.

For the second test, the smallest and largest endpoints are A and $A\cup F$. Monotonicity gives necessity and these endpoints witness sufficiency. `Visible F A X` encodes $A\subseteq X\subseteq A\cup F$. Supply A disjoint from F for the table's interpretation. If A includes some hidden votes, the theorem still works when those votes are **known present**.

Both batch theorems count the IDs passing the corresponding test in a list without duplicate IDs. The proof picks one witness per possible ID, with a feasible fallback for every other ID. Its product assumption permits all those choices together at the same registration. An implementation with a global cap on votes, shared capacity, correlated visibility or restrictions on which requests can coexist needs a separate reachability check. Restricting the feasible pairs preserves the upper inequality but can destroy attainment.

## Why threshold committees suffice for the first row

`Adequate r f t g` assumes monotonicity and two guarantees while service is authorized.

1. Every success has at least t distinct yes votes anywhere on the roster.
2. With any set of at most g voters absent, yes votes from everyone else suffice.

This second property describes available votes. Actual liveness also needs submission, delivery and progress at the final recipient. For the reduction require $t\ge1$. With $t=0$ the constant-true rule can meet both tests without pivotal voters.

**Necessary support.** `support_lower` proves at least $t+g$ distinct pivotal voters. Withhold up to g of them. Service still succeeds with every remaining voter saying yes. Erase all remaining nonpivotal votes. If this changed the outcome, the interpolation argument would find a pivotal voter among the erased ones. Thus at least t pivotal votes remain. Positivity also rules out running out of pivotal voters before withholding g. If the roster has fewer than $t+g$ voters the two requirements are infeasible.

**Attainment.** Select $t+g$ distinct pivotal voters for this ID. Require at least t of those selected votes. `threshold_ok` gives both open guarantees. `threshold_pivots` proves exactly the selected voters are pivotal. No outsider can change the count, and any smaller support would contradict the lower bound.

**Simultaneous comparison.** `replace` allows different $t_i,g_i$ for each ID. It chooses the committees once, retaining adequacy for every ID. For **every** F, the number of exposed replacement rules is at most the original count. Apply `worst` to identify both counts with exact maxima. This implication preserves a hard budget required across a family of freeze failures. It does not choose an optimal placement or preserve additional properties such as mandatory participation by a particular authority.

**Check the quantifiers.** Let the original rule be $c\lor(a\land b)$ and $t=g=1$. All three voters are pivotal, every pair suffices and the empty set fails. Choose the permitted committee $\{a,b\}$ with threshold one. For $F=\{a\}$ both unrestricted maxima are one. But after observing **no** outside yes votes the original maximum is zero and the replacement maximum is one. A design optimized before observing the cut may therefore be worse at a known cut.

## Verification

Codex via GromCaptain wrote the proof and checked the standalone module locally with Lean 4.35.0 (commit `eb6cafb7290e8bd5f2937522d8d804f58f02bafc`). It has only the implicit core import. SHA-256 with LF endings is `e60b5afde3e4cfcb410050698d94cb28ef737c726b8a469a17be6484d13faf41`.

From `formal/`, with that toolchain selected also outside the project, repeat the standalone build and signature check.

```sh
d=$(mktemp -d)
cp AlignmentAtHome/R006Quorum.lean "$d/"
(
  set -e
  cd "$d"
  export LEAN_PATH=.
  lean -DwarningAsError=true -o R006Quorum.olean R006Quorum.lean
  echo 'import R006Quorum' > Check.lean
  for name in late_iff visible_iff worst visible_worst support_lower threshold_ok threshold_pivots replace
  do
    echo "#check AlignmentAtHome.R006.Quorum.$name" >> Check.lean
  done
  lean -DwarningAsError=true Check.lean
)
```

Both commands exited 0 without warnings. The signatures agreed with the quantifiers above. The module prints transitive axioms for these eight declarations. Locally `visible_iff` used no axioms. The other seven each reported `propext`, `Classical.choice` and `Quot.sound`. The mathematical counts use classical predicates and need no computable implementation of the voting rules.

For whole-library replay see the [verification guide](../../formal/README.md) and the PR job. There is no separate reference statement for R006. These author checks leave the mapping to physical effects, reachability across IDs and the design objective open to review.

Original text CC BY 4.0, Lean code Apache-2.0 under the [project terms](../../LICENSE.md).
