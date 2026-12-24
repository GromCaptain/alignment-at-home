# Fresh answers to the R008 timing questions

Recorded before opening `README.md`, `bounds.md`, `limit.md`, `answers.md` or `joint.md` in `results/R008-timing/`. I had read [questions.md](../R008-timing/questions.md), the task index and the status table. Only questions 1 and 2 were attempted fresh. Question 3, the alternative without a light and the joint question were first seen together with the answers.

## Question 1

**No.** Every run on every table reads at least 381.

Call a history short if it stops within 380 reads. Induct on the number c of correct answers seen. Suppose no short history with fewer than c correct answers seen has positive probability on any table. Take a short history h with exactly c correct answers seen and positive probability on some table. Let T be the table that agrees with h on the items read and is wrong on every unread item. The history h has the same probability on T. On T every short history has seen at most c correct answers, since T has only c. Those with fewer are excluded by the hypothesis. Those with exactly c have read every correct item of T and leave at least four unread items, all wrong. So every short run on T fails and the conditional failure given the bit is one. Hence h cannot have positive probability. The step needs no separate base: at c = 0 the hypothesis is empty and T is the table with every answer wrong.

The hint does not help: a short run with several errors found is consistent with a table on which all its unread items are wrong.

## Question 2

**About 263.228 reads.** A simple rule gives 270.46, and the exact optimum of my program is lower.

*Reduction.* Averaging a rule over permutations of the positions keeps every constraint, because each is linear in the joint law of the run and the light. So a rule may read in uniform random order and decide from the hit bits and coins. With reads r and hits f, the chance to stop in state (r, f) on a table with m errors is a stop weight x(r, f) times the hypergeometric mass. The stop weights form a flow on the lattice of states. The two tests on each table are

```text
20 [Pr(F, short) + Pr(F, long)/10] <= Pr(short) + Pr(long)/10
20 Pr(F, long) <= Pr(long)
```

*Hand rule.* Stop only with no hit, and read to the end after any hit. Then only the table with four errors binds. Let q(r) be the chance that r uniform reads miss four given errors and p_r the chance to stop at r without a hit. Every short stop then fails on that table, and the first test becomes 19.1 Σ p_r q(r) over short stops plus 2 Σ p_r q(r) over long stops, at most 0.1. Always stopping at 280 is feasible, since q(280) ≈ 0.005156 is below 0.1/19.1. Mixing a stop at 250 with one at 281 gives about 270.47. A program restricted to stops without a hit gives 270.4588 with stops at 249 and 281.

*Full program.* Allowing stops after hits gives **263.228208** in floating point ([fresh_lp.py](fresh_lp.py), N = 384, budget 280). Short stops after a few hits dilute the failures among lit runs, which is what the hint in question 1 suggests and where it works.

*A mistake caught on the way.* The first version of the program dropped the hypergeometric factor from the constraint rows. It returned 44.5 reads at N = 48 with budget 35, where always stopping at 35 is feasible by hand. Evaluating that hand rule against the program's own matrix exposed the error.

## After reading

Question 1 matches the argument in the README, which maximizes observed mistakes where I induct on correct answers seen. Question 2 matches the interval 263.22820 to 263.22821 and the witness with clean stops at 250 and 281.
