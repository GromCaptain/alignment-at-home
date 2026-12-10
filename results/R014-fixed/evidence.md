# Test the claim without estimating a joint table

[Matching bound](transport.md) · [Executable holdout test](validate.py)

Separate finite samples almost never agree exactly about stratum sizes. More importantly an apparent gain after searching many partitions or policies can be sampling noise. Prices let us test a fixed claim directly on new records. We need no conditional independence of reference, response and original group on the same case.

## Three observations per round

Choose the claim, gain matrix, stratum definitions and compatible fields **before** validation. Include all possible cells, even those with zero training counts. Fix feasible prices from training or design. Use one fresh representative entry record, one ordinary record and one protected record from independent cases. Each sample must have the intended population law for that potential record. Conditional assignment or sampling can require a different design or weighting. Do not select only people who implemented, responded or allowed linkage. Permission to use the information is separate. If the denominator or missing dispositions cannot be accounted for, abstain.

Compute three scores on their own records, with prices indexed by the record's stratum z,

$$
S_1=t_z\mathbf1_G,\qquad S_2=-u_{zi},\qquad S_3=-v_{zj}.
$$

Their **population means** sum to a lower bound on the group's total gain. If the true gain is nonpositive that sum is nonpositive for any feasible prices, including poor guesses. To test a required conditional gain other than zero, subtract that target from every cell gain before fitting prices. Require a nonempty group for a conditional interpretation.

Choose offsets $d_j$ summing to zero and stake $l\ge0$ so all factors $1+l(S_j-d_j)$ are nonnegative on the whole support. Under the null the expected product in a round is the product of the three expectations by independent sampling. It is at most one by the arithmetic-geometric mean inequality. Consequently multiplying across rounds gives a nonnegative supermartingale starting at one. Crossing $1/\alpha$ at any complete round has probability at most $\alpha$ under the null. This follows by stopping at crossing or a finite cap, bounding the resulting expectation by one and taking increasing caps.

Prices, offsets and stakes can even be chosen from **previous** rounds, provided price feasibility and the conditional sampling assumptions persist. The claim itself must stay fixed. For one conjunction such as both groups gaining, require both to pass. If the conjunction is false, one particular false component must pass. If reporting whichever claim passes, allocate error across claims. Neither stopping at arbitrary partial rounds nor choosing the most favorable policy on the validation data has this justification.

## Replay

Run `python -I -B validate.py` for a fixed-price example. It uses [the supplied case](case.json) at marker strength .8 and the middle announcement. This assumes separate permission to have the records. It cannot itself justify first exposure there.

For each source subtract its training mean less the grand average of the three training means. Search a small grid of stakes on the planning law. The script chooses 11/50. At that law **57,444 triples** suffice for at least 95% power for one group with 5% false passage. To check this, let $\rho$ bound the product of expectations of inverse square roots of the factors. By independence and Markov, failure to cross by round n has probability at most $\sqrt{20}\rho^n$. The script rounds square roots upward with integer arithmetic and takes $n(1-\rho)\ge4.5$. The diagnostic table with 50,000 triples at exactly the planned frequencies passes. This deterministic replay is separate from the power proof. A negative control fails as intended. It stress-tests the software by minimizing each source separately. These artificial records need not describe one coherent population. No real records were collected.

For a fixed rule and stake use `python -I -B validate.py training.json counts.json 11/50`. The first file has the [calculator format](transport.md). It can contain hypothetical training margins. It must describe the correct gain and possible cells. The counts file is a JSON array of three flat integer lists with equal totals. Concatenate strata in training order. Within each stratum the entry list has group then complement, the ordinary list follows row order and the protected list follows column order. Supply new data. The program returns passage at this endpoint by integer comparison and an approximate log product. This interface cannot check independence, provenance or earlier crossings.

### A failure mode

Suppose there is one stratum, everyone belongs to G, the column is constant and the row gain is a fair sign. For each of 100 independent candidate rules let its own sign be recorded in a vector on each ordinary case. All have true gain zero. In five validation rounds one predetermined rule has probability 1/32 of five positives. Searching all rules instead finds such a run with probability $1-(31/32)^{100}>.95$. For each rule take $t=1,u=1-\text{sign},v=0$, offsets $(1,-1,0)$ and stake .99. Five positives clear 20. The post-selection report would almost always certify a false claim. Preselecting on independent data, or simultaneous testing, matters even with correct matching algebra.

For related covariate-assisted inference using feasible dual functions see [Ji, Lei and Spector](https://arxiv.org/abs/2310.08115). The test here is a direct finite betting argument for three separately sampled potential records.
