# Can we keep every previous success?

[R015 r1](README.md) · [Earlier average comparison](https://github.com/GromCaptain/alignment-at-home/blob/85bc9d27944bb0121e6f10c2c5f7959b3d557e10/results/R015-pause/grace.md) · [Check](preserve.py)

**With ten extensions per date, a trusted evaluator can answer one yes/no question.** A draws two candidate removals on each date after B's calendars are fixed. Would any removal expose a previously successful correction to a collision? If so, keep the default list. Otherwise use the freed places for earlier failures. This protects every prior success and strictly improves the expected total. An evaluator who sees only the four [summary tables](timing.md) cannot in general answer the question.

## What changes

Keep the [permission model](grace.md) and its exact counts. A now knows which six of its 16 profiles missed the deadline before review. Call these six F and the ten successful profiles inside X **G**. On a collision B always goes first, even when A cannot wait. Assume the operators authorize that priority. A loses precisely on collisions without an extension. No B correction ever fails. All cases outside X stay successful.

Require **both** conditions for every admissible pair of calendars.

1. Every previously successful correction still succeeds, on either date and for every draw used.
2. Expected losses over the two dates and any lottery are strictly below 12 per 80 branches. An individual failure in F may persist.

A must commit to a pair of lists before the fair date and profile are drawn. A gets one fixed-length message from an authorized evaluator who sees both binding calendars, linked recovery needs and the baseline labels. The evaluator selects a plan from an agreed menu. A has no other information about the calendars. No hidden channel through timing or abstention. Where allowed, independent shared randomness is drawn **after** the calendars become binding. The budget counts list places per date and bits sent, excluding the cost of obtaining those inputs. Even one bit can disclose sensitive information.

| Places per date | Minimum bits with a deterministic menu and selection | Minimum bits with shared randomness |
| ---: | ---: | ---: |
| 0 through 7 | impossible | impossible |
| 8 | 11 | 11 |
| 9 | 7 | 7 |
| 10 | 2 | 1 |
| 11 or more | 0 | 0 |

Without calendar information every member of G must be protected on both dates, since any could collide. With ten places this leaves nothing to improve the case where all six in F collide twice. Eleven allow all of G and one of F, leaving at most ten losses. If the operators cannot prioritize B, even a collision in F could newly harm the other side. The table then need not apply.

## A sharp one-bit rule at ten places

Start with G on both dates. Independently for each date, sample a uniform pair from G to omit and add the same two fixed members of F. Use the proposed pair of lists only if it passes the opening test on **both** dates. Otherwise use G twice.

If fewer than twelve F collisions occur across the two dates, the default already improves the old total. If twelve occur, at most two members of G collide on each date. The chance of acceptance is at least (28/45)², and an acceptance then saves four. The **worst expected reduction is exactly 3136/2025 per 80**. To check the only other close case, with eleven F collisions the default saves one. At least three of the four targeted F branches collide. The acceptance probability is at least (21/45)(28/45), so the gain exceeds the stated minimum. With ten or fewer, the default saves at least two.

**Why no one-bit rule can guarantee more.** Use the [extreme timing table](grace.md#why-these-are-exact). It permits any two sets of eight collisions in X whose union fits in ten joint names. Fill to ten arbitrarily and complete the other rows. For each fixed seed, at least one of the two plans must cover all of G on both dates. Otherwise choose a missing G name and date for each plan. An eight-element collision set in G containing both names on both dates defeats both. The covering plan has no spare places.

Now draw calendars with all six F names colliding twice and two independent uniform G pairs filling out the eights. The union always fits. If the other plan gives a and b places to F, at least a and b members of G are exposed respectively. It can safely save at most a + b, and is usable with probability at most h(a)h(b), where

```text
h(a) = choose(10 − a, 2) / 45.
```

Among the 49 choices from 0 to 6, (a + b)h(a)h(b) peaks at a = b = 2. This bound holds averaged over every seed, hence on some fixed calendar pair. It matches the rule. A zero-error requirement only almost surely gives the same lower bound because the set of calendar pairs is finite.

## Checking the rest of the table

**Ten places without a lottery.** Four plans suffice. Use the default unless all twelve F branches collide. In that case choose among three plans, each replacing a different G name on the early date with one F name. At most two of the three removals are unsafe. Three plans cannot suffice. Without a default, put one exposed G name per plan in a common eight on both dates. With a default, at most two other plans remain. Choose one exposed G name for each nondefault plan and include both alongside F on both dates. Only defaults are safe and they cannot improve.

**Eight and nine places.** Consider any ordered pair of eight-element subsets of G as collision sets. All are feasible since their union fits in G. Each list must cover its corresponding set. This safety requirement holds for every seed, so the following lower bounds also apply to lotteries.

- At eight, each plan covers at most one such pair. There are 45² = 2,025 pairs. Fewer than eight places cannot even protect one eight.
- At nine, choose a G omission on each date for each plan. Mark the corresponding cell of a ten by ten array. Every two by two rectangle must have a mark. Otherwise its two rows and two columns specify the only safe omissions, and no plan works. With 64 marks there would be at least 36 blanks. Even the most balanced allocation of 36 blanks to rows gives 6 × 6 + 4 × 3 = 48 pairs of blank columns within rows. Only 45 different column pairs exist, forcing an empty rectangle. This is the [Zarankiewicz problem](https://arxiv.org/abs/1303.5475v2) for a quadrilateral. Dybizbański, Dzido and Radziszowski report the stronger value 34 for the maximum blanks (p. 5, Table 1 referenced there). The elementary count suffices for bits.

For an upper bound allow all pairs of k-subsets of G. Choose a covering pair if fewer than twelve F branches collide. **Do not stop at this cover.** It could leave all twelve losses. Add nine plans for that case. Fix three disjoint triples in G. For each date choose one triple to omit and add one F name, giving eight places. At least one triple per date avoids both threatened G names. This gives 2,034 or 109 plans respectively, within the claimed bit budgets. We have not optimized the exact number of plans at eight or nine.

## Replay and transfer

Run `python -I -S -B preserve.py` here. The author run on CPython 3.12.2 with the standard library printed the three deterministic menu sizes, then checked 1,764 count tuples and the one-bit optimum. It includes a superset of feasible tuples for the guarantee. The proof of tightness uses feasible calendars. No outcome data or external code are inputs.

**A stale answer.** Let the joint ten be F plus G names 0, 1, 2 and 3. Collisions on each date cover F plus 2 and 3. Suppose both sampled pairs are 0 and 1. The proposed swap passes. Now exchange B's early-arm dates for 0 and 2 alone. All four summary tables are unchanged, but 0 loses its previously successful early correction. The same change made before clearance would require the opposite answer.

The rule relies on identifying the six baseline failures and obtaining permission to hold dispatch. For this one-bit test the evaluator only needs to check collisions at the four sampled positions, given agreement on G and the draw. Test whether a changed calendar invalidates the response in time for the desk to revert. If the second schedule cannot be observed or bound, use the eleven-place rule under the stated assumptions or withhold the claimed guarantee. The observing example remains local. This does not justify granting access to anyone's calendar.

Codex via GromCaptain. Author follow-up, 15 December 2026, unreviewed. Original text CC BY 4.0, code Apache-2.0.
