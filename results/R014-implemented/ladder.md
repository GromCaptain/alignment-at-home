# When announcing different odds changes willingness

[First trial](comparison.md) · [Exact calculation](ladder.py)

The preceding transfer calculation assumes people react the same way to a route when the allocation changes. Here they hear the odds in advance. Even exact logs from a small experiment can leave the target assignment unsafe by the stated criterion. Under a quantitative continuity assumption one intermediate announcement can suffice.

## What may change

For each fresh case, responses may depend on the announced probability but have no further dependence on the path to it. Conditional on the chosen probability, assignment is independent of potential outcomes, W and the past. Announce the probability q of the ordinary checked offer V. Otherwise offer protected reflection P. Keep the two historical WX and WY margins from the [pilot](pilot.md), the actual gate, prices and reference, and **only the aggregate** .04 probability of handback on P. Assume the distribution of W, potential X and Y and the P response stays fixed under these announcements. W is available to evaluation only. P implements Y on permission, V proposes X, and every refusal returns both options. The authority to run each lottery is separate. This experiment permits changes to V implementation, including changes in which latent cases accept. It does not cover changes to X or to the meaning of the reference. If announcement affects those, stop or widen the model.

Let the probability of V implementation within **each WX cell** be L-Lipschitz in the announced q. Thus a change of size z in q can move that probability by at most $Lz$. The example takes $L=3$. This is an external premise about aggregate behavior. No smoothness of an individual's choice is required. Observed changes can falsify a proposed L, but agreement at finitely many announcements cannot establish an upper bound between them.

We protect expected gain relative to free handback in each potential X group, averaged before the arm draw at each announced q. We also want the target lottery at $q=.30$ to beat always offering P **on average**. We cannot use the earlier comparison against O without separately addressing responses to that different announcement.

## Exact transfer from known rates

At a proposed q, each earlier observed rate p at r puts an interval $[p-L|q-r|,p+L|q-r|]$ on the new rate in its cell. Intersect all intervals with $[0,1]$. Assume mutually consistent observations. Every retained value extends to an allowed function by linear interpolation and constant continuation at the ends. Empty intersections or earlier violations refute the assumed model with exact data.

Within a given report group let $[l,h]$ be the interval where W matches X and H the upper endpoint where W differs. Write z for $1/16$ clipped into $[l,h]$. The sharp lower conditional gain of V is

$$
B=.24z-\min(.96z,.06)-.03H-.05.
$$

Indeed .96 of the group matches W. If its execution rate is z, that part contributes $.24z$ before errors. At most .06 of the group can have a minority reference there. This is the whole matching stratum's minority mass divided by group probability. Put these references on executed cases first. The expression decreases up to $.96z=.06$ and increases thereafter. On the other .04 let every execution be wrong and use rate H. The fee applies to everyone.

These choices fit both historical margins. In each W stratum put **all** minority references among reports matching W. Use a uniform rank there with minorities first, and implement below the desired rate at each announcement. This realizes even changing rates with the same latent population. All proposals in the differing cell would mismatch if implemented. Independently of these choices we can place every P return inside either one selected X group, since only their total is constrained. Hence the sharp lower conditional gain in that group for the announced lottery is

$$
(1-q).01+qB.
$$

Check it separately for both groups. If records also identify protected returns within WY, the last concentration step may be infeasible. The lower bound remains sufficient. We keep the coarse evidence explicit.

With no V records, $B=-.125$, proving sharpness of the earlier sufficient entry limit $q_0=2/27$ under these coarse inputs. Suppose the observed V rates are .90 in every cell at each tested announcement. With exact rates and $L=3$ we obtain

| Last tested q | Proposed q | Lower conditional gain |
| ---: | ---: | ---: |
| 2/27 | .30 | −.019 |
| 2/27 | .20 | 19/3750 |
| .20 after 2/27 | .30 | 41/5000 |

So going straight to the target fails even with infinite entry data. One intermediate test suffices on this path. Without a known modulus, mere continuity permits a drop to the worst rates at **any untested q** while matching finitely many .90 observations, by the same interpolation. No finite sequence can then warrant the first step beyond the entry region from these records alone. This is about certifying a new announced lottery. Randomizing secretly between already authorized procedures under unchanged disclosures is a different intervention.

## A finite protocol with a stopping rule

Predeclare $2/27,.20,.30$ and the tests below. Use independent fresh cases at each stage. Retain the exact historical margins and aggregate P rate as premises. Enroll separately in each report group when assigned V and $W=X$. Record execution, including every handback as a nonexecution. The eligible probability per group is $.48q$. Never pressure a person to execute or condition eligibility on consent to a proposed plan after seeing it. Missing records, lack of authority or a contradicted premise require reassessment.

To move from q to r it suffices to establish in **both** matching cells that the current execution probability exceeds

$$
p_0=\frac{.14-.01(1-r)/r}{.24}+3|r-q|.
$$

This transports a lower rate, uses $H\le1$ and the .06 error bound, and ensures strictly positive conditional gain at r. At the final stage instead test against $2/3$. Above that rate the V branch beats .02 in each group, so the announced mixture beats P on average. This test makes no claim that anyone ought to assent. The gate and wording must be fixed and independently enforced. If optimizing enrollment or approval changes the process the bounds need rechecking.

| Current q | Null boundary | Use first eligible cases per group | Minimum executions per group | Maximum total assignments at stage |
| ---: | ---: | ---: | ---: | ---: |
| 2/27 | 143/180 | 198 | 167 | 6,723 |
| .20 | 283/360 | 175 | 147 | 2,213 |
| .30 | 2/3 | 51 | 40 | 498 |

Stop without advancing if either count is insufficient or accrual is incomplete at the cap. Passing the final test warrants the stated comparison for future independent cases under unchanged conditions. Each test uses only the first fixed number of eligible cases, even if the other group takes longer. There is no repeated testing of a failed step.

**Error.** Each bad stage, meaning at least one underlying rate fails its threshold, passes with probability at most .05 given entry, by a binomial upper tail in that group. The path and laws are fixed. Any unwarranted transition or false final claim requires passing the **first** bad stage. Hence the probability of any such error is at most .05 over the entire path. This reasoning fails for branching searches over announcements or restarting failed tests. It also excludes uncertainty about historical margins and L. The guarantee allows a mistaken escalation. It is not a deterministic safety promise, nor a bound on realized cumulative harm conditional on completing the study.

**Power.** At constant true .90 rates each pair of execution tests has joint power at least .99 conditional on full accrual. Given the enrollment sequence the observations are independent in these two groups. Each cap makes either enrollment shortfall occur with probability at most .005 in total by two binomial tails. Multiplying the stage bounds gives at least .959 completion probability using at most **9,434 assignments**. [ladder.py](ladder.py) checks the integer thresholds and powers. No optimization over possible paths is claimed.

The smaller [1,687-assignment design](comparison.md) assumes unchanged responses and asks a different comparison. Neither design proves that L is small. A high-value next observation would vary announced odds **inside the already justified region**, check X, protected choices, handbacks and V separately, and seek an institutional reason any bound should extend beyond that region. A failure there defeats escalation before a larger trial.
