# Can a different rule reopen the path?

[Overview](README.md) · [General lottery solver](policy.py) · [Worked frontier](veto.py)

At marker strength .5, the [original menu](marker.md) has a barrier. Suppose the member independently authorizes one additional protection. After willingness and feasibility are recorded, a separate gate may still return the decision with both options intact. It can never override refusal. It may read W and B under a specific permission to act on those fields. This is a material change to the service.

The gate must allow at least probability k of execution **in each eligible cell**, for example to limit how often an offer can be withdrawn after acceptance. Use fresh independent coins. Count every fee even when the gate returns the choice. Ignore any extra harm of a late return only if the stated loss warrants it. The original implementation bit now denotes eligibility immediately before this extra gate. It already includes permission. Logs must record it even on vetoes.

Consider rules symmetric in the two plan labels. They see only the flag and whether the current report matches W. Announce the rule. Require the same separate margins and rate restrictions as before **under this disclosure**. One can start collecting all rates under the chosen fixed gate at entry. Transferring earlier records requires evidence that they describe these responses. If the mere possibility of a veto changes behavior, the earlier planning power need not apply.

## Sharp answer

With the original fees, goals and $0<\alpha<1/2$, reliable reach on the planning curve is possible exactly when

$$
0\le k<331/807\quad(\text{about } .41016).
$$

A sufficient gate allows every eligible unflagged match, and each other eligible case with probability k. This protection can require returning a choice that the person wants implemented. Its legitimacy needs separate scrutiny.

| Minimum allowed probability | Best worst-group gain at .20 |
| ---: | ---: |
| 0 | .00331 |
| .40 | .000082 |
| .41 | .0000013 |
| 331/807 | 0 |
| .42 | −.0000794 |
| 1, no extra veto | −.00476 |

These values are gains over immediate free return, averaged before assignment. The middle values illustrate why a sign result need not make estimation affordable. For a setting that changes the procedure more substantially one should also compare offering reflection directly.

### Proof

The four bits of a deterministic mask, in order, indicate whether to allow an unflagged match, unflagged disagreement, flagged match or flagged disagreement. At floor k a one allows surely and a zero allows with probability k. Every rule in the menu is a lottery over these 16 vertices. Only its marginal allow probabilities affect expected gain. A veto replaces the ordinary implementation term by zero. No protected outcome or fee changes.

At $k=331/807$ the [script](veto.py) finds and checks **one** admissible pairing for group zero on which all 16 vertices give gain at most zero at .20. This follows from the returned upper certificate with just one row. The same witness covers every larger k by inclusion. Freeze at .20 as in the [barrier proof](marker.md). For each mask the protected component is strictly positive, so increasing q makes its gain negative in this continuation. No mixture or jump helps. This obstruction also defeats adaptation of symmetric masks if the model allows the same pre-gate responses under all masks. Choose exactly such an alternative and planning law. It makes no claim about menus observing additional fields, granting exemptions from fees or drawing a different assignment based on the flag.

For sufficiency fix mask 1000. At k zero and at the critical k the program checks the entire path by interpolating feasible prices on each side of .20 as in the marker proof. At zero the lower gain is strictly positive throughout. At the critical value it is positive except at .20. For intermediate k mix the endpoint rules. Every compatible pairing values the mixture linearly, so the mixture of the lower bounds suffices. Entry is still justified by the same .10 mismatch cap. The same rate learning procedure applies. Only the power calculation stipulates the planning curve. No inference from post-veto executions alone is required or generally valid.

## Reusable decision solver

Run `python -I -B policy.py menu.json`. The included two-policy comparison at .20 and strength .5 chooses mask 1000 and guarantees .00331. Run `python -I -B veto.py` for the larger game and continuous path checks.

Use this solver when the same latent population and potential records support every candidate gain matrix. For each stratum supply row and column masses, the original group partition masses and one matrix per named policy. As in the [single-rule input](transport.md), use common population units summing to one and integers or quoted fractions or decimals. The policy need not observe all row and column fields. Ensure each matrix describes a permitted decision with its actual observations. Exclude rules or mixtures that cannot be disclosed, enforced or afforded. The solver imposes only the supplied menu and a lottery simplex. With behavior depending on disclosure, compare fixed proposed rules using their own evidence or justify a shared response model.

The objective is to maximize the minimum conditional gain over groups and compatible worlds. A world for one group supplies one row of payoffs across all policies. The minimizer chooses the group and its pairing before the policy coin. Minimizing each policy separately first would give it additional information.

1. For a proposed lottery, average the gain matrices. For each group solve [partial matching](transport.md) and obtain a minimizing table. If needed, add the worst row to a finite matrix game.
2. Solve the game exactly. Add a constant to all payoffs so the shifted matrix A is strictly positive. Maximize the sum of nonnegative row weights y under $A^T y\le1$. This packing program starts at zero with slack variables. The implementation uses rational simplex with Bland's rule. Normalize y and the dual column weights by their common objective. Taking its reciprocal and undoing the shift gives the game value. The code checks both saddle inequalities directly.
3. The restricted value is an upper bound. Stop when the maximizing lottery attains it against all groups by another full matching calculation. Otherwise a new separating row was found. Linear matching on a finite polytope admits finitely many vertex responses. Here even in ties there are finitely many outputs for fixed rational masses, since flow stays on their common mass grid.

To check the result, use the lower certificates for every group on the returned lottery. For the upper certificate verify the selected tables against the stated group capacities and totals. Recompute their conditional payoffs for **every** pure policy. The returned weighted average must be no greater than the claimed optimum in every column. Different upper rows may describe different groups or incompatible worlds. A weighted inequality suffices because the minimum over worlds is at most that average. It need not describe one population. The stronger single-world result used for the adaptive barrier was checked separately.

The solver returns an exact answer on the finite input. Enumeration of policies or repeated separation can be expensive. In particular selection on noisy records requires fresh validation or simultaneous coverage.
