# Which answer would pass without the expert?

The most consequential change in this replay was allowing a different default answer. Once GPT-4 (A) could replace the proposed ChatGPT choice (P), **agreements** became the better place to spend expert reads on all four adversarial splits in both orders. On Natural, disagreements still deserved priority. This is an exploratory result prompted by the pilot and archived counts. No model was granted authority in a live system.

## Isolate three decisions

Draw twelve distinct rows uniformly within a split. Expert reads implement the benchmark label on two rows. All other rows receive an answer immediately. Both candidates already exist and exactly one is deemed right. Group G means P and A agree. D means they differ. There are no missing A or P votes. Use a uniform lottery within priority tiers and fill spare slots.

1. With D first, change the unaudited answer from P to A. This holds expert selection fixed and can introduce errors as well as correct them.
2. With A as default, compare D first, uniform and G first. **A with uniform audits can omit P's judgment entirely**, given the same candidate pair. Keeping P just for routing must earn its cost against this baseline.
3. Learn both the answer and priority on other splits, as in the [transfer test](transfer.md). Given a pattern's smoothed probability p that P is wrong, choose the alternative if p>1/2. Then prioritize by **remaining** risk min(p,1−p). This minimizes fitted additive error because a perfect read removes the entire remaining risk and costs the same everywhere. Fit on A's objection alone or the ordered A,B pair. The two-bit policy can switch even on P–A agreement. Missing B is handled as an objection as in the basic replay. Neither rule sees test labels when deciding.

On **each** of the ten main split/order evaluations the one-bit fitted rule selected A as default and G first. Thus this simple rule also describes a transfer result, including where it failed. We devised this change of authority after seeing archive results. Its comparison with the fixed routing plan is exploratory.

## Errors left per batch and probability of no error

These are exact finite expectations rounded for display. Means give the five main splits equal weight. The last columns count a batch as clean only when all twelve final choices agree with their references.

| Default and audit rule | Errors, original | Errors, reversed | Clean, original | Clean, reversed |
|---|---:|---:|---:|---:|
| P, D first | 5.239 | 5.308 | 8.08% | 10.76% |
| A, same D first | 2.134 | 1.603 | 15.93% | 23.44% |
| A, uniform | 1.841 | 1.409 | 18.21% | 25.11% |
| A, G first | 1.537 | 1.108 | 23.73% | 33.44% |
| Fitted two-bit default and priority | 1.415 | 1.044 | 25.92% | 36.21% |

At fixed D-first routing, adopting A corrects 3.198 but introduces .094 unaudited errors on average in original order. The corresponding reversed counts are 3.825 and .120. The main gain mostly reflects switching to a better existing judge. A design comparison must include that cheap substitution. With A as default, keeping P to target G instead of uniform saves another .304 or .302 errors. Under this mixture and additive loss, twelve P judgments used solely for routing must together cost less than that gain. Actual source costs and response changes in an interactive workflow are unknown.

Even the best mean in the table gives a poor chance of a wholly clean batch. For original Neighbor, for example, the fitted two-bit policy needs eleven expert reads to reach a 95% clean probability under its frozen order. The script prints the minimum from one through twelve for each rule. These are model-based probabilities for new draws from the **same finite split**, not confidence bounds or universal minimum budgets.

## Why priority reverses

Let eG and eD be A's actual error fractions on G and D. With P as default the two risks are eG and 1−eD. With A they are eG and eD. The priority flips toward agreements exactly when eD < eG < 1−eD, assuming a strict initial preference for D. Switching defaults helps on any unaudited disagreement in expectation when eD < 1/2, but the priority condition is stronger.

For a uniform batch with both groups possible and a positive, non-exhaustive cap, G-first assigns strictly more expected reads to G than uniform. The expected reduction in misses is that extra number times eG−eD by exchangeability within each group. Thus **the sign holds for every such cap**, without assuming independent mistakes. The claim concerns additive expected counts. The probability of no errors needs its own calculation.

| Split | Original A errors G, D | Reversed A errors G, D | Reference changes to erase G/D risk ordering, original / reversed |
|---|---|---|---:|
| GPTInst | 14/39, 0/53 | 9/31, 2/61 | 14 / 8 |
| GPTOut | 11/27, 1/20 | 8/29, 1/18 | 8 / 4 |
| Manual | 10/27, 1/19 | 7/21, 0/25 | 7 / 7 |
| Neighbor | 28/56, 2/78 | 24/43, 3/91 | 27 / 23 |
| Natural | 4/83, 1/17 | 2/83, 2/17 | 1 / 2 |
| Base 9 | 24/27, 22/27 | 19/28, 20/26 | 2 / 3 |
| Base 10 | 11/34, 6/20 | 13/29, 9/25 | 1 / 3 |

The last column is exact. Enumerate possible new G and D error counts. Each movement of one count costs one binary reference change. Minimize the sum of absolute changes subject to erasing the original strict sign. This holds votes and group membership fixed, separately in each orientation. For the default alone the analogous cost is the ceiling of half the absolute difference between correct and incorrect D counts. No claim is made that any reference is actually wrong.

**Two checks against overgeneralization.** Original Natural gets .487 errors with D first versus .504 with G first, both using A as default. The other four training splits favored G first. On original Base 9 even switching to A with D priority raises misses from 6.073 to 8.593. There the arithmetic selection and strong position effects undermine both judges. A high error rate among agreements alone never establishes that substitution helps.

## Exact whole-batch calculation

For a fixed ranking and a read budget k, identify the tier containing the last audit. Sum over that tier and h<k higher-tier members present, all audited. If u members in the cutoff tier pass unaudited, the number of clean batch-and-audit configurations, weighted by their tie probability, is

    choose(H,h) × choose(Gt,u) × choose(T−u,k−h)
      × choose(Gl,12−k−u) / choose(u+k−h,k−h).

H counts all higher rows, T the cutoff tier size, Gt its correct defaults and Gl the correct defaults below it. Choose the u good rows first, then the other cutoff members to audit, then fill the batch below. Divide the sum by choose(N,12). This retains finite population dependence. Raising mean accuracy to the twelfth power would generally give a different answer.

Run `python -I authority.py`. The [script](authority.py) uses exact fractions, checks the learned one-bit actions and compares the tail calculation to 45 explicit small enumerations of named batches and tied audit sets. It reports fixes and harms **relative to retaining P under that row's own routing**. Only subtract those counts directly across rules with identical audits.

A real review process might lack a valid alternative, have both answers wrong, forbid overriding a claimant, or incur high costs for even one mistaken override. Before transferring this mechanism, establish those action rights, separately adjudicate agreements and disagreements, and compare the residual risks after the intended fallback. See the [finite calibration experiment](calibration.md).
