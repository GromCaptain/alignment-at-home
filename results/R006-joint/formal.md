# Exact backward safety checks when actions need several inputs

[R006 r1](../../research/tasks/R006.md) · [Report](README.md) · [Lean source](../../formal/AlignmentAtHome/R006Joint.lean) · [Backward solver](backward.py)

**Decision.** For a fixed integer allowance K, ask whether any finite execution can reach cumulative late weight $K+1$ or more. In a finite ordinary Petri net, every safe starting state has a finite certificate excluding it from a backward-closed set containing all violations. With positive execution witnesses one can also certify **all minimal unsafe starts**. No bound on token multiplicities or trace lengths is required.

The [independent branching result](../R006-branching/formal.md) allowed one source token per rule. Here a rule can consume several tokens together. For example, two different credentials can each be harmless alone while their combination suffices to finalize a request. Adding the two singleton maxima would miss this case.

## What executions count

The Lean namespace is `AlignmentAtHome.R006.Joint`. A marking x assigns a natural count to every place. A rule r takes vector a and gives vector b in one atomic step. It is enabled when $x\ge a$ coordinatewise and leaves $x-a+b$. Any enabled rule can fire, repeatedly if enabled again. Split a non-atomic operation into separate transitions if closure or another action can intervene. Include every still effective copy and every route to a counted final event.

For a finite list G of target markings, $\uparrow G$ contains every marking covering at least one target. `Hits rules goal x trace` means the listed transitions are allowed, are enabled in sequence from x, and end in $\uparrow G$. The empty trace is allowed. `Bad` asserts existence of such a finite trace. This is coverability. Exact final counts, absence of tokens and compulsory priorities need a different argument.

### One common phase switch

`phase_iff` proves that the following compilation preserves and reflects threshold reachability. Start with an open control token, no closed token and score zero. Augment each stock vector with these three coordinates.

| Action | Additional input | Additional output |
| --- | --- | --- |
| Open rewrite | $(1,0,0)$ | $(1,0,0)$ |
| Closure, stock unchanged | $(1,0,0)$ | $(0,1,0)$ |
| Closed rewrite scoring w | $(0,1,0)$ | $(0,1,w)$ |

Include closure in the action list. It can occur at any step while open, at most once. Stock may include partial decisions made before closure. Query the single target with score $K+1$ and zeros elsewhere. Since the initial score is zero and only closed rules add weight, a violating trace must include closure. Conversely every violation appears in a finite prefix. The proof compares enabledness and the complete next state, then inducts over finite executions in each direction.

The backward search can also produce generators with both control tokens or positive initial score. Interpret its answer by testing coverage **at the actual encoded start**. Dropping control or score coordinates before this test can introduce false alarms. The proof assumes a real common ordering point. A distributed freeze with stale approvals needs a justified mapping to these transitions.

## Exact generations of predecessors

For one target y, Lean proves

$$
x\ge a+\max(0,y-b)
\quad\Longleftrightarrow\quad
x\ge a\ \text{ and }\ x-a+b\ge y.
$$

Arithmetic is coordinatewise. `predecessor` uses truncated natural subtraction in `need r y`. The placement of truncation matters. If one place takes two and gives five, covering three after this firing still requires two to enable it. Truncating $a+y-b$ at zero would incorrectly allow none.

Start with G. In each round keep the old generators and add `need r y` for every rule and old generator (`expand_iff`). Any reduction preserving upward closure is admissible. For instance one can drop duplicates and any vector above a retained one. Keeping everything also works if termination tests semantic closure.

* `stage_iff` says round n covers precisely the starts with a hit in **at most n** transitions.
* `union_iff` says the union over all rounds is exactly the unsafe set.
* `fixed_exact` says a round satisfying the closure test below already gives the full answer.

These are statements about mathematical rounds. The Python search retains a frontier and predecessor explanations. The certificate argument below lets a reviewer check its answer separately.

## What a certificate proves

Given a candidate list A, check two finite conditions defining `Closed rules goal A`.

1. Each target in G belongs to $\uparrow A$.
2. For each y in A and each rule r, `need r y` belongs to $\uparrow A$.

Then every bad start belongs to $\uparrow A$ by induction backward along a witness (`closed_sound`). Thus **a start outside is safe**. Membership alone may be inconclusive. For example a list containing only the zero vector passes both tests and excludes nothing.

To establish exactness, additionally supply a hit from each listed generator. The same trace works from any larger marking, since adding stock preserves enabledness and leaves at least as much after each step. This proves equality with the unsafe set (`certificate`). If comparable generators must be equal, membership in A itself is equivalent to being a minimal unsafe start (`minimal_iff`). Duplicate list entries do not affect that logical conclusion. A checker may reject them to keep the representation unique up to ordering.

As a hand control, let the only stock rule in the closed phase consume one each of two credentials and score one. With K=0, an open initial stock of $(1,1)$ can close and fire. Removing either credential makes violation impossible. With K=1 the minimal unsafe stock at that same initial phase and score becomes $(2,2)$. No token type alone can demonstrate either violation.

## Why the search must close

For termination, supply a finite list containing every place. Lean proves Dickson's lemma (`dickson`) for these markings. In one natural coordinate choose a minimum of the remaining infinite tail, advance beyond its index and repeat. The chosen values are nondecreasing. Repeat subsequence selection for each coordinate, preserving earlier inequalities. In particular every infinite sequence contains some earlier vector below a later one.

If no round were closed, each round n would have a point newly covered at round $n+1$. Choose one such point per round. An earlier chosen point cannot be below a later one, since upward closure and growth would already cover the later point. This contradicts Dickson. Hence a closed round exists (`termination`). Raw lists may keep growing through repetitions. Stop on closure. This proof supplies no practical complexity guarantee.

Combining termination with exactness gives the checked characterization

```lean
safe_iff (places : List P) (all : ∀ p, p ∈ places) (x : Mark P) :
    ¬ Bad rules goal x ↔ ∃ a, Closed rules goal a ∧ ¬ Up a x
```

Here rules and goal are finite lists. Each choice of K poses a separate fixed threshold query. Termination for every such query alone supplies no stopping rule for an unbounded sequence of increasing thresholds.

## Verification

Codex via GromCaptain wrote the proof and performed the local author checks. The module uses only implicit core imports. Lean 4.35.0 (commit `eb6cafb7290e8bd5f2937522d8d804f58f02bafc`) compiled it and checked the following signatures through a separate import. Both commands exited 0 without warnings. SHA-256 with LF endings is `571379229f1d3efbdf4131addf61a53b12a3dfef4575b69007e0de6df862aa49`.

From `formal/`, with that toolchain selected also outside the project, repeat the standalone checks.

```sh
d=$(mktemp -d)
cp AlignmentAtHome/R006Joint.lean "$d/"
(
  set -e
  cd "$d"
  export LEAN_PATH=.
  lean -DwarningAsError=true -o R006Joint.olean R006Joint.lean
  echo 'import R006Joint' > Check.lean
  for name in predecessor expand_iff stage_iff union_iff closed_sound fixed_exact \
      dickson termination safe_iff certificate minimal_iff phase_iff
  do
    echo "#check AlignmentAtHome.R006.Joint.$name" >> Check.lean
  done
  lean -DwarningAsError=true Check.lean
)
```

The module printed these transitive axiom dependencies.

| Declaration | Local result |
| --- | --- |
| `predecessor`, `expand_iff`, `stage_iff`, `union_iff`, `closed_sound`, `fixed_exact`, `certificate`, `minimal_iff`, `phase_iff` | `propext`, `Quot.sound` |
| `dickson`, `termination`, `safe_iff` | `propext`, `Classical.choice`, `Quot.sound` |

For whole-library replay see the [verification guide](../../formal/README.md) and the PR job. There is no separate reference statement for R006. These proofs cover the stated abstract transitions, full backward rounds and certificate implications. Parsing, frontier management, pruning code, forward acceleration and transfer to real recipients require separate checks. In particular, a rule testing that a place is empty can invalidate replay from a larger marking.

Original text CC BY 4.0, Lean code Apache-2.0 under the [project terms](../../LICENSE.md).
