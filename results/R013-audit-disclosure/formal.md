# Verification record and limits

[Report](README.md) · [Lean source](../../formal/AlignmentAtHome/R013.lean) · [Repository verification policy](../../formal/README.md)

The result combines paper proofs, a Lean check of specific steps and exact finite computations. All checks reported here were performed by the contributor. They share modeling assumptions. No independent review or real deployment measurement is included.

## Lean

The module `AlignmentAtHome.R013` uses Lean 4.35.0, the repository [manifest](../../formal/lake-manifest.json) and implicit core imports only. In the reviewed environment from `formal/` run

```sh
lake env lean AlignmentAtHome/R013.lean
lake check
```

The first command elaborates the file and prints transitive axioms. The local file check succeeded without warnings. The second is the library kernel replay. For its outcome on a particular revision inspect the full **Lean verification** job on the proposed merge, including its scope and source list. Use the base verifier on an isolated host for untrusted code as described in the linked policy.

In the table, P means `propext`, C means `Classical.choice` and Q means `Quot.sound`. These were the local `#print axioms` outputs. None used `sorryAx`, native decision axioms or a user axiom.

| Declaration | Axioms | Exact role |
| --- | --- | --- |
| `attainable` | P Q | A deterministic plan attains the recursively computed tree value. |
| `lower` | P Q | Every attainable score is at least that value. |
| `outside_test` | P C Q | Value is at most the outside score. Equality is equivalent to coverage at all nodes. |
| `all_policies` | P C Q | Every plan protects the outside floor iff every node meets its conditional quota. |
| `early_release` | P C Q | Pointwise integer score inequality for the strict two-block obstruction. |
| `wrap_step` | P C Q | Positive posterior, admissible threshold and exact conditional product at an internal wrap. |
| `book_value` | P C Q | Total path weight and minimum score for the recursive immediate-feedback design. |

### Reading the statements

**Finite game.** Scale a rational schedule law to integer weights. Unfold the valid path by public observations. `see` splits alternatives distinguishable to the proposer (binarize a larger observation). `move` offers a choice before any following split. Put the checked mass for this history on that node. `done` holds the total remaining weight if the block is skipped. Different nodes may be acted on separately because the proposer remembers its observations. Merging distinguishable histories or splitting indistinguishable histories changes the game.

With outside safety $k/n$, divide `value n k t` by $n$ times the root mass for a probability. `Possible` describes deterministic policy scores, summing over observed branches. `covered` says $n$ times checked mass is at least $k$ times total mass at each decision. For example, with outside $1/2$ and a uniform single check over two positions, use two unit leaves. The root checked mass is 1. After continuing, the first check is revealed and the second checked masses are 0 and 1 on separate branches. The zero violates coverage. The minimum scaled score is 1 out of 4. Suppressing that split gives one second node of checked mass 1 and a leaf of mass 2. Now the score is 2 out of 4.

The integer implications hold even on syntactic trees with inconsistent labels. The application requires an actual probability tree with nonzero root, $0\le k\le n$, $n>0$, and labels computed from the same schedules. Randomization, real probabilities and conversion of histories to trees are justified in prose.

**Deadline.** In [the two-block bound](rolling.md#a-strict-two-block-gap), use minority checks. In `early_release` set $m=nR$, $d=nD$, $u=S_t$, $v=S_h$. The denominator of the hypothetical mixed policy is $nZ=dt+n(n-h)$. Lean proves $n$ times its numerator plus $dm$ is at most $k$ times that denominator, assuming the displayed integer identities, ordered counts, $h\le n$ and $d\le n$. Positive gap, policy observability, complementary bits and the modular choice of $t$ are paper arguments.

In `wrap_step` use rational $p,a,r,q$ as in the [construction](rolling.md#an-attaining-sampler). Given $0<p\le1/2$, $a\le p$, $0<r<p$ and the posterior equation for either first bit, the threshold $r/q$ lies in $(0,p]$ and multiplying by $q$ returns $r$. The posterior interpretation, segment timing, full sampler induction and transfer to the stopping rule are proved in the text. Lean does not check the complete sharp-delay theorem.

**Immediate design.** In `book_value` outside safety is $a/b$ with positive integers $a\le b$. Here $u$ counts pending checks and $v$ pending skips. On an interior split the checked child has total mass $saW(u-1,v)$, with positive common multiplier $s$ and `weight` $W$. Every complete path has the stated quota by decrementing one of the two remaining counts at each step. The theorem proves mass $sW(u,v)$ and minimum score $s$ times `target`. Divide by $bsW(u,v)$ to interpret it. The positive weight recurrence, with $W(0,v)=a^v$ and $W(u,0)=b^u$, is exactly

$$
W(u,v)=a^{u+v} S(u+v,u)
$$

by the Pascal identity for [the polynomial](horizon.md#optimize-the-allocation-with-immediate-feedback) at penalty $(b-a)/a$. Thus the child probability matches the stated schedule. At an interior root the minimum safety equals that first check probability. All-checked and all-skipped boundaries are explicit. This verifies the value against every timing choice for this tree. Optimality over other trees uses the cited inspection result. The group reduction, implementation correspondence, large integer evaluations and disclosure noise calculation are outside Lean.

## Python replay

Run the [three commands](README.md#replay-and-credit) on the same revision. Tested with CPython 3.12.2 using the standard library. The suite took about six seconds locally. No randomness is used for reported probabilities. Seeded draws exercise the sampling interface only.

- [checks.py](checks.py) passed 13 tests. It enumerated 18,746 stopping plans across small information structures and checked the minimum against [backward induction](game.py). Totals count cases separately. It also checked 1,410 batch optimizations by expanding the selected laws and testing their values. The immediate special cases were compared to the binomial formula.
- For every length 1 through 16 and every budget (152 cases), the suite enumerated all 19,464 positive schedules **of the constructed laws**, checking exact masses, quotas and conditional identities at 17,222 public decision histories. At each positive proposed lag it also tested one slot earlier and found a violation. This last test alone would only exclude those same laws. The paper obstruction excludes all laws. The pointwise mixed bound was checked on 20,756 combinations of schedules and cut parameters through length 10.
- It expanded 181 positive sparse designs through length 12, including concatenation boundaries. Large draws checked length and quota only. The finite comparison was tested in 231 small cases, including shorter last groups. All early-disclosure coin histories of positive mass were included for three groups of two and two groups of three at probabilities 0, 0.1 and 1.
- For dependent timing the suite checks both extremal calendars at per-bit probabilities 0.1, 1/2 and 2/3 on four groups of two and three groups of three. It verifies all marginals and solves the decision trees with only arrivals so far visible. The closed form and the crossover brackets are checked with rational arithmetic.
- [frontier.py](frontier.py) checked 209 rational feasibility or infeasibility certificates across lengths 1 through 7, all budgets and lags 0 through $n-1$. Where the formula is below the ceiling it also rejected a target 0.0001 higher in the covered cases. Dense intermediate cases were tested for failure at the ceiling. Separately it bracketed the irrational three-position example by 24 bisections. This exhaustive schedule formulation shares the observation convention and uses a different optimization method.
- [horizon.py](horizon.py) encloses the ideal group comparison using the binomial expression. The suite recomputes the key bounds by the integer tree recurrence with a finer $10^{-18}$ grid and checks the reversal by rational comparison. Neither calculation enumerates 5,000-position schedules. The enclosure at 100 blocks is inside $(0.018380274167,0.018380274168)$.

The evidence would be weakened by a reachable history violating the sampler identity at the proposed lag, a cheaper deadline attaining the ceiling, a mismatch between the tree and observable moves, or an arithmetic discrepancy across implementations. A real protocol that leaks additional information or permits surviving a failed attempt needs a new model even if all these checks pass.
