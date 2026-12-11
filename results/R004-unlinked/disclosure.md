# Which prediction may reach whom?

[Service and audit](README.md) · [One-bit audit program](bits.py) · [Service channel program](channel.py)

Authorization to study a prediction does not imply authorization to use it on an individual's booking. Keep the two decisions separate. All optima in this note assume exact population margins. The sampling bounds below concern one fixed policy.

## One fixed audit question versus one rotating question

Let W = (a,b) in order 00, 01, 10, 11. Consider the same deterministic binary partition on every record. A pattern such as 0101 reports b. Complementing the labels makes no difference. Compare two grants.

* **Audit only.** Pool the margins within each reported group. The service sees nothing. There is no other constraint on the hidden breakdown of those margins.
* **Service too, with full audit.** The auditor keeps the four separate margins. Service may use the reported group to pick a distribution over the nine plans. The constraints still apply to the entire population.

| Pattern | Minimum forms, coarse audit only | Minimum forms, full audit and group in service |
| --- | ---: | ---: |
| 0000 | 4/5 | 44892/81335 |
| 0001 | 207/307 | 616/1875 |
| 0010 | 714/1045 | 2623989/9235000 |
| 0011 | 207/307 | 541303/1438200 |
| 0100 | 1527/2090 | 814377/2499500 |
| 0101 | 19053/31928 | 10251/44885 |
| 0110 | 3127/4030 | 63/1045 |
| 0111 | 207/307 | 10373/60000 |

Every fixed nonconstant binary audit grouping misses the 57% budget. That result concerns the same question on all routes, with no side information. It does not exclude other channels or different questions by arm.

**Rotating one question restores the full margins.** On each study slot choose J uniformly and independently from the questions a, b and a XOR b. Obtain just that bit on the authorized local side. In the clear design report it. In the noisy design flip it independently with probability 1/4. The auditor receives J, the reported bit R and the permitted route record, possibly `?`. J is public randomness. Only R carries newly released information about W through this channel. A fresh booking supplies one report. Do not query again.

Write χⱼ(w) for (−1) raised to the answer to question j. Let κ = 1 for clear reports and 1/2 for noisy reports. Then E[(−1)ᴿ | W,J] = κ χⱼ(W), also conditional on the route record by the independent mechanism. For a route cell c and any function f(w,c) write

```text
f₀(c) = Σw f(w,c)/4,       fⱼ(c) = Σw χⱼ(w) f(w,c)/4.
```

The constant and three signs are mutually orthogonal on four points. Thus a score observable on a single record,

```text
f₀(c) + (3/κ) (−1)ᴿ fⱼ(c),
```

has conditional expectation f(W,c). Apply this to cell indicators to recover every population margin, or directly to the [five upper scores](validation.md#five-upper-scores). The argument permits arbitrary correlation of W with record withdrawal. It requires the randomized report even on a slot whose route record is withheld. If the person can also withhold the W report and no separate authorization covers it, this reconstruction can fail.

The noisy channel bounds the likelihood ratio of any particular (J,R) between any two W values by three. This only describes the added message. It does not hide information already in the route record, give a privacy guarantee for the entire study or authorize data collection.

### Evidence cost of releasing less per person

Use the [fixed validation design](validation.md#a-finite-test) with the transformed scores. They can be negative or greater than one. Compute the full support including unseen cells. For each claim take L to be the minimum of one and cᵢ divided by the largest positive score in each arm that has one. Search λ = Li/2ᵖ for i from 1 through 127 and p in {7,11,15}. The offsets are unchanged. This ensures positive factors. The unbiased identity gives the same expectation argument for false passage. Only the power calculation changes.

| Audit observation | Rounds needed by the sufficient bound | Slots | Limiting component |
| --- | ---: | ---: | --- |
| Both predictions | 34,550 | 310,950 | Mismatch |
| One random question | 518,789 | 4,669,101 | Holder |
| Same, with 1/4 flip probability | 2,590,094 | 23,310,846 | Holder |

These are upper bounds for specific tests. An initially coarser stake grid gave a much looser noisy bound. Improving the grid uses only the planning population. More records can impose a greater aggregate burden even when each one reveals less.

Run `python -I -B bits.py` to check every score identity for every cell, the fixed groupings, planned powers, synthetic passes and failures with P masked. To test a predetermined endpoint use `python -I -B bits.py noisy counts.json` or `clear` in place of `noisy`. Supply six blocks of N,P,Y count dictionaries, in order (a,0), (a,1), (b,0), (b,1), (XOR,0), (XOR,1), with the second coordinate the reported bit. Use the same cell names and overall 1:6:2 arm totals as before. Never substitute deterministic group labels for random questions.

## A message to the service

Now grant a full audit. Let a trusted mechanism use W once before the ordinary reply, with the same observation model as in the study. An authorized service sees a message and may use fresh coins and its ordinary reply. The mechanism has no other case information. The message itself cannot change the holder's behavior except through the implemented displays and offers. Assume a likelihood ratio cap Γ ≥ 1 for the message between every pair of W values. Equivalently for every message event its probability under one W is at most Γ times its probability under another W.

Let x(w,i) be the probability of choosing complete plan i conditional on W = w, including direct Y. **All such channels and services reduce exactly to**

```text
x(w,i) ≥ 0,     Σᵢ x(w,i) = 1,     x(w,i) ≤ Γ x(v,i) for all w,v,i.
```

Indeed draw the service's complete plan from the message before replies, including unused coins. Integrating a common probability kernel preserves the likelihood inequality. Conversely, send the plan itself as the message. There is no need to specify a message alphabet size. The cap concerns the plan channel only, excluding audit data, the actual answers, repeated interactions and later disclosures. See [Kairouz, Oh and Viswanath](https://proceedings.neurips.cc/paper_files/paper/2014/hash/c16cf23dd72c445d3050d0fcd3f28728-Abstract.html) for related work on extremal privacy mechanisms.

[The optimizer](decide.py) uses a separate row of probabilities per group, aggregates sharp risks and savings across groups, and adds violated ratio constraints including the residual direct-Y probability. [channel.py](channel.py) checks risks by the full-state method. Here are the optimal costs.

| Γ | Minimum form use |
| ---: | ---: |
| 1 | .551940 |
| 2 | .436278 |
| 3 | .333402 |
| 3.01 | .332597 |
| 5 | .210586 |
| Unrestricted | .022500 |

**A one-third budget.** At Γ = 3 the exact optimum 7984469/23948500 exceeds one third by 4907/71845500. At 3.01 it falls below. The following optimal tickets at three are out of 47,897 in each row. Omitted plans have zero mass.

| W | N- | P- | P0 | P1 |
| --- | ---: | ---: | ---: | ---: |
| 00 | 10893 | 2666 | 9067 | 25271 |
| 01 | 3631 | 7998 | 27201 | 9067 |
| 10 | 3631 | 7998 | 9067 | 27201 |
| 11 | 10893 | 2666 | 25271 | 9067 |

To check the lower bound without trusting which ratio constraints were generated, take the solver's nonnegative multipliers on attainable risk and savings rows. Verify every supporting block by constructing a joint table. Savings weights sum to one. Let V(w,i) be weighted savings minus weighted risks, all including group mass. For the four groups the program finds prices

```text
p = (1153069/47897000, −3700229/47897000, 2838361/23948500, 31361/239485).
```

For every plan i it checks

```text
Σw max(V(w,i) − p(w), Γ(V(w,i) − p(w))) ≤ 0.
```

Every nonzero column of x has positive minimum. Divide by that minimum and each entry lies in [1,Γ]. Thus the column sum of x(w,i)(V(w,i) − p(w)) is nonpositive. Sum the columns and use row sums one. Guaranteed savings are at most the sum of prices plus the risk multipliers times the caps. The program checks equality with the ticket calculation.

**Two simpler alternatives with different authority.** With only the agreement bit 0110 in service, use plain execution when predictions agree. When they disagree use P- with probability 188/209 and otherwise direct Y. This gives 63/1045 forms. With unrestricted W, use N- on 00 and 11, P- on 10 and a mix of 17/20 P- and 3/20 P0 on 01. This gives 9/400 forms. The agreement bit discloses a deterministic distinction and hence violates every finite ratio cap. It can be highly valuable to the service even though it is a poor fixed grouping for the auditor. These choices require an explicit decision about whether the assistant may tailor its presentation to predicted responses.
