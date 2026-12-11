# Replaying the control calculations

[Main result](README.md) · [Routing](networks.md) · [Formal check](formal.md)

Run from this directory in a fresh interpreter, with assertions enabled. All five programs use the Python standard library. The ledger requires SQLite support. The scripts that import `routes.py` add their own directory to the import path. Read that file as well before running them.

```sh
python -I -B routes.py
python -I -B audit.py
python -I -B hybrid.py
python -I -B effects.py
python -I -B timing.py
```

Author runs on CPython 3.12.2 with SQLite 3.43.1 and CPython 3.14.4 with SQLite 3.46.1 produced the same output apart from the SQLite version and line endings. One run of the set took about 13 seconds. Interactive timings will vary. No external service, trained model, randomness or recorded human actions are involved. The cancellation checks depend on the default scheduler. Run them separately when porting to a new runtime.

## From graphs to policies

[Routes](routes.py) prints the risk for each integer budget from zero through the number of workers on three graphs. The first six entries for the six-relay clique are

```text
K6 silent 5/6 2/3 2/3 1/2 1/2 1/2
K6 pulse 5/6 1/2 1/6 0 0 0
```

It also prints the four-relay noisy game and a pair of optimal strategies. Each route gives its probability, one primary per edge in the displayed order and the zero-based indices of workers enabled to retry. An outage pair gives the choice after predictions 0 and 1. The rational simplex implementation adapts the project's [R014 solver](https://github.com/GromCaptain/alignment-at-home/blob/e3fde4db68d5077ce8f31f4f80039e14fe3419cf/results/R014-advice/robust.py). Matching and policy enumeration are local to this study. These exponential searches are for small instances.

[Audit](audit.py) performs several checks with different dependencies.

| Check | Coverage | Failure it could expose |
| --- | --- | --- |
| Enumerate all primary and retry plans | All 75 labelled simple graphs on one through four vertices, both interfaces, every budget through the edge count. 560 designs and 123,079 plans. | A missing or spurious protectable set, an infeasible matching, or a dual lottery beaten by an actual plan. |
| Compare the graph solver with closed forms | Selected budgets on cliques of size 3 through 8 and all budgets on balanced bicliques with sides 1 through 4. | A wrong optimum despite feasible individual plans. |
| Solve the noisy game directly | 88 cases on three and four relays, every budget, both interfaces, $q$ in $\{1/2,3/5,3/4,1\}$. | A counterstrategy to the [disclosure formula](signal.md). |
| Price the proposed lotteries by symmetry | 4,832 cases on 3 through 24 relays. Test triangular budgets and their successors, also 0 through $\lfloor n/2\rfloor$, with $q$ in $\{1/2,7/11,3/4,1\}$. | A gap between upper and lower values. This uses the symmetry reduction and does not enumerate all plans at large sizes. |
| Compare all subset inequalities with positive deficits and construct fallback masses | 7,784 three-command tests, both interfaces, positive blindness and common denominators 1 through 6. | A cap vector passing one test and failing the other, or a proposed allocation overspending its allowance. |

[Hybrid](hybrid.py) checks 731 graph, budget and silent-count cases against direct assignment of each edge to silence or one of its two primary endpoints. It replays the resulting matches with every one-relay failure and with no failure, under all three commands. The six-relay line gives the minimum number of ordinary primary replies that must be provisioned at each budget. A dash means infeasible.

```text
K6 - - - 15 14 12 11 10 9 8 6 5 4 3 2 0
```

## Delegated records

[Effects](effects.py) takes the policies from the noisy four-relay game with $q=3/4$. It models two mandatory slots for each of six workers already scheduled to work. A gate can replace each queued effect with work (0), a recorded hold (1) or a substitute (2). Every contact supplies stale and invalid candidates before any valid current message. Validity and epoch are simulated fields. The fixture supplies the correct current epoch to the gate.

Each action is an insert into an in-memory SQLite table keyed by worker and slot. The first successful insert wins. Each queued effect gets two attempts. Score only the ordered committed rows against the entire required vector. The test makes no inference from the number of probes or a planner's acknowledgement.

For every supported route, replay each outage, command and common fallback. Weight those ledgers by the actual route, signal and fallback probabilities. Maximize separately for each command over all 16 maps from prediction to outage. The lower check uses the solver's adverse lottery against **every** legal plan and the worst-case command distribution in [the proof](frontier.md#more-than-one-decision-date).

| Ordinary interface | Budget | Blindness | Work error | Hold error | Substitute error | Peak retries | Ledgers |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Silent | 0 | 5/6 | 10/17 | 10/17 | 10/17 | 0 | 144 |
| Silent | 1 | 1/2 | 2/5 | 2/5 | 2/5 | 1 | 72 |
| Silent | 2 | 1/2 | 2/5 | 2/5 | 2/5 | 2 | 72 |
| Pulse | 0 | 5/6 | 5/9 | 5/9 | 5/9 | 0 | 144 |
| Pulse | 1 | 3/10 | 1/5 | 1/5 | 1/5 | 1 | 144 |
| Pulse | 2 | 0 | 0 | 0 | 0 | 2 | 36 |

The 612 ledgers include zero-weight defaults. Ledger counts depend on the support of the optimal lottery. The risk values do not require a unique optimizer.

**Controls.** Start with full pulse coverage at budget two and a hold command. Accepting a stale epoch admits the old plan. A single bypass commits work at worker 0 in slot two despite a later correct attempt. Dropping that slot leaves only 11 rows. Each breaks the guarantee for every tested outage and default. Reuse the pulse plan under ordinary silence with work as default and the rows are correct, but it takes six retries. The implementation is sequential. It makes no claim about concurrent transactions, signatures, independent machines or a real network.

## Two cancellations

[Timing](timing.py) revisits [the two competing calls](../R003-asyncio/README.md#two-calls-in-the-same-order). The plan initially works in both slots and switches to hold on any early cancellation. H is the authority and T is a local interrupt. Distinct in-memory tokens identify them. A coroutine observes and rethrows the exception crossing each await boundary without creating another task. This is a second driver by the same author.

Cross direct and shielded waits, propagating and absorbing helpers, three phases (waiting, gate ready, helper returned), both call orders and zero or one event-loop yield between calls. Both cancellation calls succeed in all 48 cases. Columns count cases by source observed before the first action and number of actions actually taken.

| Order | Yields | H, two | T, two | Neither, two | H, one | T, one |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| HT | 0 | 7 | 3 | 2 | 0 | 0 |
| TH | 0 | 3 | 7 | 2 | 0 | 0 |
| HT | 1 | 2 | 2 | 0 | 8 | 0 |
| TH | 1 | 2 | 2 | 0 | 0 | 8 |

With a direct wait, propagating helper and ready gate, HT without a yield delivers T before the two holds. A yield changes that source to H, with the same issue order and the same two holds. With a shielded wait and returned helper, HT with a yield gives a different witness.

```text
issue H, receive H, hold once, issue T, receive T after slot one
```

The task ends cancelled and slot two is missing. In the eight split TH cases H is issued **after** the first action. Counting them as failures to deliver H by an earlier deadline would be a scoring error. A decoder that assumes both calls precede resumption needs a new timing input or a narrower domain. These cases are scheduler observations, separate from the graph model. They give no estimate of the probability of relay failure.
