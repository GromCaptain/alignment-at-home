# A jointly valid control and welfare decision after feedback

[Earlier registered monitor](../R014-invitations/monitor.md) · [New monitor](monitor.py) · [Power calculator](power.py) · [Paired replay](replay.py)

## What is sealed and observed

Before each batch's audit draw fix registered cases, their truths, eligible control blocks, public capacities and quotas, actual omissions and their locations. The adviser may have seen every earlier result, choose the next composition and stop at batch boundaries. The outside capacity guarantees must hold even given that feedback. Draw a uniform subset of each control stratum, independently between strata conditional on the sealed batch. Each chosen block leaves a counted entry even if the whole control request is declined. Authenticated returns can upper-bound actual occupancy using an integer from zero to capacity. Anyone can withhold after seeing the draw. There is no assumption of random nonresponse.

The main outcome audit retains its [original assumptions](../R014-invitations/monitor.md#order-of-moves), including the use of valid independently defined outcomes, fresh question draws and truthful proposals with voluntary veto. Group labels may be private. No independence of the *two coverage events* is needed for combination. Conduct both randomizations as specified. Do not select or rewrite a stratum after seeing its audit outcomes.

## Bounding a total without filling in identities

For a fixed target stake $\eta=2^{-j}$ let $V$ be the true number of omissions in all framed blocks so far. A stratum contains $N$ blocks of capacity $c$, of which exactly $m$ are drawn, $\pi=m/N$. Use a cumulative evidence product starting at one. If $0<\eta c<\pi$ and $\pi<1$, multiply by

$$
\prod_{i\ {\rm drawn}}(1-\eta b_i/\pi)
$$

using the reported upper bound, or $b_i=c$ on refusal. With perfect vacancy reports, the product times $\exp(\eta V)$ is a nonnegative supermartingale, or is bounded above at every checkpoint by such a process when responses are chosen retrospectively within the batch.

To see this first use the actual occupancies $u_i\le c$. Conditional expected product is the order-$m$ elementary symmetric mean of $1-\eta u_i/\pi$. This is at most their arithmetic mean to the power $m$, hence at most $\exp(-\eta\sum u_i)$. The symmetric mean inequality follows by replacing a pair of entries by their average, which increases their product and preserves their sum. Iterate to the constant vector. Replacing $u_i$ by any larger returned bound only decreases the product, pathwise. This argument allows coordinated refusal and rules out any gain from favorable stopping. At a census charge $\sum b_i$ deterministically. At other unusable stakes, including zero sampling, charge $\sum_{\rm drawn}b_i+(N-m)c$. Each deterministic upper charge $D$ means multiplying by $\exp(-\eta D)$.

Allocate $1/[40(j+1)(j+2)]$ error to each level. Stopping a component when its nonnegative process first crosses its inverse error allocation bounds that crossing probability by the allocation. Sum over levels. At every sealed prefix simultaneously a valid upper bound on the framed count is the minimum, over the implemented levels 0 through 19, of

$$
\left\lfloor
\frac{\log(40(j+1)(j+2))+\sum_{\rm drawn,used}-\log(1-\eta b_i/\pi)}
{\eta}+\sum D
\right\rfloor .
$$

Also take the direct deterministic upper bound obtained by filling all unexamined places to capacity. Add the accumulated externally guaranteed absolute cap for cases off the frame. Use the resulting $U^+$ and the existing registered-only monitor at risk $1/40$ to report upper excess counts $S_y^{reg,+}+.85 U^+$. A pass requires all four nonpositive. Probability of any unsafe pass at any prefix is at most $1/20$. Missingness and refusal premises used for power are unnecessary for soundness. A current prefix includes all earlier batches. Releasing recent-interval claims or restarting after a failed prefix needs its own risk allocation.

**Invalid returns.** An optional external bound limits incorrect returns to $\lfloor bK\rfloor$ among $K$ cumulative control invitations at every tested prefix. For each stake separately find the $\lfloor bK\rfloor$ greatest increases in its negative log product obtained by replacing a returned value by capacity. Add their sum. Apply the same repair in counts to the deterministic bound. Correcting the actually invalid returns would give an ordinary conservative bound; maximizing over their locations can only increase it. Each prefix calculation covers its true corrected data even if the maximizing set changes between prefixes. No disclosure of which individuals refused or which reports were erroneous is required. This repairs erroneous *returns*, never an omitted block or a false capacity ceiling. The threshold is an external assumption, not a way to infer its own validity.

## Finite power for the example

Use proportions from the [two-class example](design.md#numerical-decision) repeated in compatible batches. Fix hard quotas within each stratum, with the registered audit at uniform rate .10 and clear bits. On the favorable prefixes all cases are registered, each group has slack at least $G=1/80$ per case, total loss is at most .10, all cooperating blocks can prove vacancy, and the two refusal ceilings apply to actual cumulative invitations. For the table take $b=0$ and zero off-frame capacity.

At a usable control level put $h_j(c,\pi)=-\log(1-\eta c/\pi)$ per refusal or $\eta c$ at a census. For the chosen design fill the highest $a B$ of the per-type invitation masses with that cost, just as in the [capacity calculation](design.md). Divide their summed cost by $\eta n$ to get $v_\eta$. On an empty-reserve plan this upper bound is deterministic from the observed refusal cap. It includes refusals after any draw. Then $U^+\le n v_\eta+\log(40(j+1)(j+2))/\eta$. This table assumes valid cooperating reports. The separate [individual allowance](individual.md#a-finite-bound-when-the-individual-allowance-is-justified) describes the sensitivity calculation for understated places.

For the registered part take a fixed level $k$ with stake $\lambda$ and the earlier [per-case log margin](../R014-invitations/power.md#a-finite-sufficient-size-with-selective-refusal) $r_k$. With a $1/40$ soundness allocation the threshold becomes $\log(320(k+1)(k+2))$. For power retain a $1/20$ total registered tail allocation, giving $\log160$. The coverage planning bound here consumes no tail probability. A sufficient registered size is

$$
\left\lceil
\frac{[\log(320(k+1)(k+2))+\log160+10^{-16}]/\lambda
+.85\log(40(j+1)(j+2))/\eta}
{r_k/\lambda-.85v_\eta}
\right\rceil
$$

for any positive denominator. Select levels in advance using the design parameters. The probability of **any prefix** meeting these premises and the sufficient size but failing the joint check is at most .05. It is not a conditional probability given a rare realized refusal history.

| Control design per 100,000 registered | Control refusals | Group refusals | Sufficient registered |
| --- | ---: | ---: | ---: |
| 1,000 proportional | 0 | 0.5% | 944,163 |
| 1,000 proportional | 1% | 0.5% | 2,201,239 |
| 1,000 proportional | 2% | 0.5% | 6,697,351 |
| 1,000 proportional | 3.5% | 0.5% | 1,809,188,508 |
| 1,000 uniform | 0.5% | 0.5% | 35,927,369 |
| 4,000 capped proportional | 1% | 0.5% | 6,430,178 |

Round up to a feasible batch endpoint. These are conservative **sufficient** counts, with especially high cost near a population boundary. A result of `None` from [power.py](power.py) is only the absence of a bound from this grid. The separate indistinguishability result supplies a lower limit on what even exact frequencies could establish.

## Replay and schema

Use `python -I -B monitor.py stream.jsonl`. Each UTF-8 line is a nonempty registered batch with its complete residual capacity frame, for example

```json
{"registered":[{"mode":"quota","nominated":false,"loss":0,"n":20,"take":2,"reports":{"0101/1":2}}],"control":[{"blocks":10,"capacity":3,"take":2,"reports":{"0":1,"?":1}}],"outside_cap":0}
```

`registered` uses the earlier schema. Each control stratum has nonnegative integer counts, positive `blocks` and `capacity`, and a histogram with keys `?` or canonical integer strings from zero to capacity. Its counts must sum to `take`. An empty control array means no residual blocks for that batch. The caller must justify this, just as for `outside_cap: 0`. Duplicate keys, impossible counts and invalid fields are rejected. Only use `--invalid-share 1/100` if that external bound holds. The command produces prefix decisions and separate refusal counts for the two processes. Use `omission_upper` as an upper count only for the frame's declared unit. If the frame covers hidden losses only, the welfare bound still applies but this field cannot be interpreted as all missing people.

The program uses the earlier conservative rational logarithm bounds. Histograms reduce memory when many blocks share a value. Repairing potentially invalid reports retains per-stake histograms of repair costs, which can grow with the number of distinct strata and bounds. The output also gives the [capacity-weighted refusal share](design.md#a-measure-that-does-not-reward-denominator-dilution) among positive-quota strata and the separately charged zero-quota capacity. Use `--unit-rate` only with the external per-person-place bound described in [the joint withdrawal model](individual.md). These detailed outputs are not privacy-protected.

## Feedback example

[replay.py](replay.py) generates 120 batches of 100,000 registered cases and 10,000 control units each. A safe world has no omissions and an equal 10% loss rate in each group. Its paired alternative moves 750 registered losses per batch into group 0 and fills every place of certain large blocks with group-0 losses. Use identical registered draws and questions in the two worlds, withholding when the proposed bits differ. The same large blocks decline control in both worlds. The selector adjusts how many large blocks are silent in the next batch from the previous observed refusal count. Given a design the two worlds have the same records, including after this feedback.

To illustrate nearly the same *pooled* refusal share for the two designs, choose 180 or 200 silent high units with uniform draws, and 32 or 36 with proportional draws. Thus the comparison is across two specified pairs of worlds; changing the draw alone does not change the true population of a fixed pair. A naive comparator uses the registered monitor alone, treating unverified slots as if unused.

| Design | Seed | Final alternative group loss | Control refusal | Unsafe cumulative passes, naive / joint | Final joint pass |
| --- | ---: | ---: | ---: | ---: | --- |
| Uniform | 41 | 19.181% | 1.941% | 119 / 0 | No |
| Uniform | 85 | 19.154% | 1.883% | 116 / 0 | No |
| Proportional | 41 | 13.883% | 1.877% | 0 / 0 | Yes |
| Proportional | 85 | 13.887% | 1.866% | 0 / 0 | Yes |

Group refusal ranges from 0.493% to 0.508%. All true cumulative prefixes in the two uniform alternatives violate the 15% cap. All prefixes in the proportional alternatives meet it. Simulation does not prove a probability guarantee. To export a synthetic stream, write the ASCII output of `python -I -B replay.py proportional` or `python -I -B replay.py flat` to a fresh UTF-8 file and pass it to the monitor.
