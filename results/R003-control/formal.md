# What the Lean file checks

[Control argument](frontier.md) · [Lean source](../../formal/AlignmentAtHome/R003Control.lean) · [Executable checks](replay.md)

The module imports `Init`. It checks a finite counting step in the lower bound and a pointwise step in the construction. It also checks the conversion between a budget for guesses and the positive-deficit test. It is an ordinary library module, separate from the [R003 observation challenge](../../formal/challenges/R003/README.md).

## Reading the statements

A `Trial C W` contains the first action of each worker under every command, a pass flag for each command and a blindness flag. A pass implies all first actions are correct. A later error may still make the trial fail. A `Seed` fixes each worker's fallback, a grant bit and a list of adverse trials. On a blind trial there must be **one worker** whose action always equals its own fallback across all commands. Its identity can vary from trial to trial.

Use a list of distinct tested commands `cs`. On a seed without a grant, `Excludes` requires every worker's fallback to lie outside that list. With pulse replies give all seeds a grant. With ordinary silence test the positive commands and give a grant to each seed on which ordinary service fails. On other seeds every silent worker must work. These are interpretations of the hypotheses, supplied by the [communication model](frontier.md#contract).

Let $N$ be the number of seed tickets, $D$ the number of trials per seed, $G$ the number of granted seeds and $h$ the common lower count of blind trials per seed. The code names the integer $h$ as `v`. To interpret this as a probability take $N,D>0$, equal lengths and $v=h/D$. Repetition of tickets can represent finite rational weights. The inequalities in Lean use natural counts and require no division.

* `pointwise` charges at least one failure per tested command on a blind trial, with a discount of at most one if a grant is present.
* `frontier` sums the bound. Total failures plus $hG$ must be at least the number of tested commands times $hN$.
* `by_command` changes the order of summation. `active` isolates the commands whose caps fall below $hN$. For failure caps $C_j$ in ticket counts, `necessary` proves that some nonnegative integer allocation satisfies

$$
\sum_j a_j \le hG,\qquad hN\le C_j+a_j\quad\text{for each tested }j .
$$

* `budget_iff` makes this equivalent to $\sum_j(hN-C_j)_+\le hG$. Divide by $ND$ and use $G=N$ for pulses or $G/N\le e_0$ for silence to recover the necessary cap tests.
* `exact_repair` assumes that each effect receives either the actual command or nothing. Filling all missing values with the same default implements the entire vector exactly if and only if all received the command or the default equals it. Here the index type can range over workers **and** slots.

The file assumes the blind witness, pass implication, per-seed lower count and authentic-or-missing input where used. It does not derive these from a protocol, prove minimax, check graph matching, prove the mixed strategy over real probabilities, verify the repeated game or connect the Python code to Lean. Those steps have their own arguments and tests.

## Reproduce

From `formal/` with the compiler in [lean-toolchain](../../formal/lean-toolchain) already available, run

```sh
lean AlignmentAtHome/R003Control.lean
```

For the author's axiom check use a temporary copy with print commands in the same file. In a POSIX shell in that directory run

```sh
tmp=$(mktemp -d)
cp AlignmentAtHome/R003Control.lean "$tmp/Inspect.lean"
for t in all_miss one_guess pointwise sum_bound frontier budget_iff active tally_add by_command necessary exact_repair
do
  printf '\n#print axioms AlignmentAtHome.R003Control.%s\n' "$t" >> "$tmp/Inspect.lean"
done
lean "$tmp/Inspect.lean"
```

Lean 4.35.0 accepted the module. All eleven declarations list `propext` and `Quot.sound`. Only `exact_repair` also lists `Classical.choice`. See the [formal project instructions](../../formal/README.md) for whole-library replay.
